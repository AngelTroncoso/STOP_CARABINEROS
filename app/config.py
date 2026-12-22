from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Configuración de la API pública STOP Carabineros."""

    app_name: str = "API Pública STOP Carabineros"
    app_description: str = (
        "API REST pública construida con FastAPI para consultar estadísticas delictuales, "
        "catálogos territoriales y capas geográficas del Sistema Táctico de Operación Policial "
        "(STOP) de Carabineros de Chile (https://stop.carabineros.cl/)."
    )
    app_version: str = "1.0.0"
    stop_base_url: str = "https://stop.carabineros.cl"
    http_timeout_seconds: float = 50.0
    cache_ttl_catalogs_seconds: int = 3600  # 1 hora
    cache_ttl_stats_seconds: int = 900      # 15 minutos
    cache_ttl_geo_seconds: int = 600        # 10 minutos
    cors_allow_origins: list[str] = ["*"]
    force_ipv4: bool = True

    # Protección de costos y abuso (rate limit en memoria por ventana de 60s)
    rate_limit_enabled: bool = True
    rate_limit_per_minute: int = 60
    rate_limit_global_per_minute: int = 300

    # Proxy HTTP/HTTPS/SOCKS5 opcional (ej. http://usuario:clave@host:puerto)
    # Variable de entorno: STOP_API_PROXY_URL
    proxy_url: str | None = None

    @field_validator("proxy_url", mode="before")
    @classmethod
    def empty_str_to_none(cls, v: object) -> object:
        """Normaliza strings vacíos o con solo espacios a None."""
        if isinstance(v, str):
            stripped = v.strip()
            return stripped if stripped else None
        return v

    model_config = SettingsConfigDict(env_prefix="STOP_API_", env_file=".env", extra="ignore")


settings = Settings()
