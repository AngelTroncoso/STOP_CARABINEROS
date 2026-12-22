import time
from collections import OrderedDict, deque
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import settings
from app.dependencies import get_stop_client
from app.routers import catalogos, estadisticas, mapa
from app.services.stop_client import StopAPIError, StopCarabinerosClient

_RATE_LIMIT_WINDOW_SECONDS = 60.0
_RATE_LIMIT_MAX_KEYS = 2048
_RATE_LIMIT_EXEMPT_PATHS = {"/", "/health", "/docs", "/redoc", "/openapi.json"}


class _SlidingWindowRateLimiter:
    """Rate limiter en memoria (por IP y global) acotado para evitar fugas de memoria."""

    def __init__(
        self,
        per_ip_limit: int,
        global_limit: int,
        window_seconds: float = _RATE_LIMIT_WINDOW_SECONDS,
        max_keys: int = _RATE_LIMIT_MAX_KEYS,
    ) -> None:
        self.per_ip_limit = per_ip_limit
        self.global_limit = global_limit
        self.window_seconds = window_seconds
        self.max_keys = max_keys
        self._ip_hits: OrderedDict[str, deque[float]] = OrderedDict()
        self._global_hits: deque[float] = deque()

    def _prune(self, bucket: deque[float], cutoff: float) -> None:
        while bucket and bucket[0] <= cutoff:
            bucket.popleft()

    def check(self, client_key: str) -> tuple[bool, int, int]:
        """Devuelve (permitido, restantes_ip, retry_after_segundos)."""
        now = time.monotonic()
        cutoff = now - self.window_seconds

        self._prune(self._global_hits, cutoff)
        if len(self._global_hits) >= self.global_limit:
            retry_after = max(1, int(self.window_seconds - (now - self._global_hits[0])))
            return False, 0, retry_after

        bucket = self._ip_hits.get(client_key)
        if bucket is None:
            if len(self._ip_hits) >= self.max_keys:
                self._ip_hits.popitem(last=False)
            bucket = deque()
            self._ip_hits[client_key] = bucket
        else:
            self._prune(bucket, cutoff)
            self._ip_hits.move_to_end(client_key)

        if len(bucket) >= self.per_ip_limit:
            retry_after = max(1, int(self.window_seconds - (now - bucket[0])))
            return False, 0, retry_after

        bucket.append(now)
        self._global_hits.append(now)
        remaining = max(0, self.per_ip_limit - len(bucket))
        return True, remaining, 0


def _get_client_ip(request: Request) -> str:
    """Obtiene la IP cliente real detrás de Cloudflare / Cloud Run."""
    cf_ip = request.headers.get("cf-connecting-ip")
    if cf_ip and cf_ip.strip():
        return cf_ip.strip()
    forwarded_for = request.headers.get("x-forwarded-for")
    if forwarded_for:
        parts = [p.strip() for p in forwarded_for.split(",") if p.strip()]
        if parts:
            # En Cloud Run el balanceador añade la IP real al final de X-Forwarded-For
            return parts[-1]
    return request.client.host if request.client else "unknown"


def _cache_control_for_path(path: str) -> str | None:
    """Define headers Cache-Control alineados con los TTL internos (ideal para Cloudflare CDN)."""
    if path in {"/health", "/diagnostico"}:
        return "no-store"
    if path == "/":
        return f"public, max-age={settings.cache_ttl_catalogs_seconds}, s-maxage={settings.cache_ttl_catalogs_seconds}"
    if path in {
        "/api/v1/semanas",
        "/api/v1/zonas",
        "/api/v1/prefecturas",
        "/api/v1/unidades",
    }:
        ttl = settings.cache_ttl_catalogs_seconds
        return f"public, max-age={ttl}, s-maxage={ttl}, stale-while-revalidate=600"
    if path.startswith("/api/v1/estadisticas"):
        ttl = settings.cache_ttl_stats_seconds
        return f"public, max-age={ttl}, s-maxage={ttl}, stale-while-revalidate=300"
    if path.startswith("/api/v1/mapa"):
        ttl = settings.cache_ttl_geo_seconds
        return f"public, max-age={ttl}, s-maxage={ttl}, stale-while-revalidate=120"
    return None


@asynccontextmanager
async def lifespan(app: FastAPI):
    client = getattr(app.state, "stop_client", None)
    if client is None:
        client = StopCarabinerosClient()
        app.state.stop_client = client
    try:
        yield
    finally:
        await client.close()


app = FastAPI(
    title=settings.app_name,
    description=settings.app_description,
    version=settings.app_version,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

app.state.rate_limiter = _SlidingWindowRateLimiter(
    per_ip_limit=settings.rate_limit_per_minute,
    global_limit=settings.rate_limit_global_per_minute,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_allow_origins,
    allow_credentials=False,
    allow_methods=["GET"],
    allow_headers=["*"],
)


@app.middleware("http")
async def cache_and_rate_limit_middleware(request: Request, call_next) -> Response:
    path = request.url.path
    remaining: int | None = None

    if (
        settings.rate_limit_enabled
        and request.method == "GET"
        and path not in _RATE_LIMIT_EXEMPT_PATHS
    ):
        limiter: _SlidingWindowRateLimiter = app.state.rate_limiter
        allowed, remaining, retry_after = limiter.check(_get_client_ip(request))
        if not allowed:
            return JSONResponse(
                status_code=429,
                content={
                    "error": "rate_limit_exceeded",
                    "detail": "Límite de solicitudes excedido. Intenta nuevamente en unos segundos.",
                },
                headers={
                    "Retry-After": str(retry_after),
                    "X-RateLimit-Limit": str(limiter.per_ip_limit),
                    "X-RateLimit-Remaining": "0",
                    "Cache-Control": "no-store",
                },
            )

    response: Response = await call_next(request)

    if remaining is not None:
        response.headers["X-RateLimit-Limit"] = str(app.state.rate_limiter.per_ip_limit)
        response.headers["X-RateLimit-Remaining"] = str(remaining)

    if response.status_code == 200:
        cache_header = _cache_control_for_path(path)
        if cache_header:
            response.headers["Cache-Control"] = cache_header
    elif path.startswith("/api/") or path == "/diagnostico":
        response.headers.setdefault("Cache-Control", "no-store")

    return response


@app.exception_handler(StopAPIError)
async def stop_api_error_handler(_request: Request, exc: StopAPIError) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": "stop_upstream_error", "detail": exc.message},
    )


@app.get("/", tags=["Sistema"], summary="Información general de la API")
async def root() -> dict[str, str]:
    return {
        "nombre": settings.app_name,
        "version": settings.app_version,
        "fuente": settings.stop_base_url,
        "documentacion_swagger": "/docs",
        "documentacion_redoc": "/redoc",
        "openapi": "/openapi.json",
        "health": "/health",
        "diagnostico": "/diagnostico",
    }


@app.get("/health", tags=["Sistema"], summary="Estado del servicio")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get(
    "/diagnostico",
    tags=["Sistema"],
    summary="Verifica conectividad con STOP desde el servidor",
)
async def diagnostico(
    client: StopCarabinerosClient = Depends(get_stop_client),
) -> dict[str, str | int | None]:
    """Comprueba conectividad real usando el mismo transporte configurado para la API."""
    return await client.check_connectivity()


app.include_router(catalogos.router)
app.include_router(estadisticas.router)
app.include_router(mapa.router)
