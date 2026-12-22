<p align="center">
  <img src="assets/stop-banner.svg" alt="API Pública STOP Carabineros de Chile" width="100%" />
</p>

<p align="center">
  <a href="https://stop-carabineros-api.angelgabrieltroncoso2019.workers.dev/health">
    <img src="https://img.shields.io/badge/Estado-Online_200_OK-0B5D3B?style=for-the-badge&logo=statuspage&logoColor=F6DC78" alt="Estado Online" />
  </a>
  <a href="https://stop-carabineros-api.angelgabrieltroncoso2019.workers.dev/docs">
    <img src="https://img.shields.io/badge/Swagger_UI-Explorar_API-D4AF37?style=for-the-badge&logo=swagger&logoColor=05291A" alt="Swagger UI" />
  </a>
  <a href="https://stop-carabineros-api.angelgabrieltroncoso2019.workers.dev/redoc">
    <img src="https://img.shields.io/badge/ReDoc-Documentación-0039A6?style=for-the-badge&logo=readthedocs&logoColor=white" alt="ReDoc" />
  </a>
  <img src="https://img.shields.io/badge/Python-3.12-148052?style=for-the-badge&logo=python&logoColor=F6DC78" alt="Python 3.12" />
  <img src="https://img.shields.io/badge/FastAPI-REST_JSON-009688?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI" />
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Edge_CDN-Cloudflare_Workers_Free-F38020?style=flat-square&logo=cloudflare&logoColor=white" alt="Cloudflare Workers Free" />
  <img src="https://img.shields.io/badge/Backend-Cloud_Run_Santiago_(CL)-4285F4?style=flat-square&logo=googlecloud&logoColor=white" alt="Cloud Run Santiago" />
  <img src="https://img.shields.io/badge/GeoJSON-EPSG%3A4326-0B5D3B?style=flat-square&logo=leaflet&logoColor=white" alt="GeoJSON EPSG:4326" />
  <img src="https://img.shields.io/badge/Rate_Limit-60_req%2Fmin%2FIP-D52B1E?style=flat-square&logo=shield&logoColor=white" alt="Rate Limit" />
  <img src="https://img.shields.io/badge/Tope_MVP-1.000_CLP_auto--bloqueo-D4AF37?style=flat-square&logo=googlecloud&logoColor=05291A" alt="Tope presupuesto" />
  <img src="https://img.shields.io/badge/Tests-11%2F11_passed-0E6F46?style=flat-square&logo=pytest&logoColor=white" alt="Pytest 11/11" />
</p>

<p align="center">
  API REST pública construida con <strong>Python</strong> y <strong>FastAPI</strong> que expone de forma estructurada, tipada y documentada los datos públicos del <strong>Sistema Táctico de Operación Policial (STOP)</strong> de Carabineros de Chile (<a href="https://stop.carabineros.cl/">stop.carabineros.cl</a>).
</p>

> [!NOTE]
> **Aviso:** Este es un proyecto independiente y abierto de reutilización de datos públicos. **No** es un servicio oficial de Carabineros de Chile. Los datos provienen en vivo desde el portal público [stop.carabineros.cl](https://stop.carabineros.cl/).

<p align="center">
  <img src="assets/stop-divider.svg" alt="" width="100%" />
</p>

## 🚀 Acceso rápido a la API pública

**Base URL (recomendada — con caché CDN y protección DDoS de Cloudflare Free):**

```text
https://stop-carabineros-api.angelgabrieltroncoso2019.workers.dev
```

| Recurso | Enlace | Descripción |
| :--- | :--- | :--- |
| 🧭 **Raíz** | [`/`](https://stop-carabineros-api.angelgabrieltroncoso2019.workers.dev/) | Metadatos y mapa de enlaces |
| 📘 **Swagger UI** | [`/docs`](https://stop-carabineros-api.angelgabrieltroncoso2019.workers.dev/docs) | Prueba interactiva desde el navegador |
| 📕 **ReDoc** | [`/redoc`](https://stop-carabineros-api.angelgabrieltroncoso2019.workers.dev/redoc) | Documentación técnica de lectura |
| 🧾 **OpenAPI JSON** | [`/openapi.json`](https://stop-carabineros-api.angelgabrieltroncoso2019.workers.dev/openapi.json) | Especificación para generar SDKs |
| 💚 **Healthcheck** | [`/health`](https://stop-carabineros-api.angelgabrieltroncoso2019.workers.dev/health) | Estado del servicio (`{"status":"ok"}`) |
| 🩺 **Diagnóstico** | [`/diagnostico`](https://stop-carabineros-api.angelgabrieltroncoso2019.workers.dev/diagnostico) | Verifica conectividad y latencia real hacia STOP |

<p align="center">
  <img src="assets/stop-divider.svg" alt="" width="100%" />
</p>

## 🛡️ Arquitectura y protección de costos (MVP)

```mermaid
flowchart LR
    C["🌐 Cliente / App / Mapa"] --> CF["🟠 Cloudflare Workers Free\n(Caché CDN + CORS + DDoS)\n100k req/día gratis"]
    CF -- "Cache MISS" --> CR["🔵 Cloud Run · Santiago (CL)\nmin=0 · max=1 · 512 MiB\nRate limit: 60 req/min/IP"]
    CR -- "POST + XSRF-TOKEN\n(75–156 ms)" --> STOP["🟢 stop.carabineros.cl\nPortal público STOP"]
    CF -- "Cache HIT" --> C

    B["💰 Cloud Billing Budget\nTope: 1.000 CLP (~$1 USD)"] --> PS["📨 Pub/Sub Alert"]
    PS --> G["🔒 Budget Guard (privado)\nPausa allUsers solo en\nstop-carabineros-api"]
```

- **Por qué Cloudflare + Cloud Run Santiago:** los servidores cloud fuera de Chile (como Vercel `iad1`/`gru1` o Cloudflare Workers directo desde `EZE`) sufren *timeout* contra `stop.carabineros.cl`. Al ubicar Cloud Run en `southamerica-west1` (Santiago) la conexión directa responde en **~75–156 ms**, mientras Cloudflare absorbe gratuitamente las peticiones repetidas (`X-Edge-Cache: HIT`).
- **Tope de presupuesto automático:** si el gasto neto real de Cloud Run en el proyecto alcanza `1.000 CLP` (≈ `$0,99 USD`), el guard privado retira `allUsers` **solo** de `stop-carabineros-api` sin afectar otros servicios. *(Ten en cuenta que Cloud Billing puede tener un retraso de reporte de varias horas.)*

<p align="center">
  <img src="assets/stop-divider.svg" alt="" width="100%" />
</p>

## 🗺️ Endpoints disponibles

### 1. Sistema

| Método | Ruta | Caché CDN (`s-maxage`) | Descripción |
| :--- | :--- | :---: | :--- |
| `GET` | `/` | `1 h` | Información general y enlaces útiles |
| `GET` | `/health` | `no-store` | Estado operativo del servicio |
| `GET` | `/diagnostico` | `no-store` | Prueba en vivo de conectividad hacia `stop.carabineros.cl` |

### 2. Catálogos territoriales y temporales

| Método | Ruta | Parámetros | Caché CDN | Descripción |
| :--- | :--- | :--- | :---: | :--- |
| `GET` | `/api/v1/semanas` | — | `1 h` | Semanas estadísticas disponibles (`SEMANA 50@2026`, etc.) |
| `GET` | `/api/v1/zonas` | — | `1 h` | Zonas policiales (`NACIONAL`, `JEF. ZONA METROPOLITANA`, etc.) |
| `GET` | `/api/v1/prefecturas` | `zona` *(req.)* | `1 h` | Prefecturas pertenecientes a una zona |
| `GET` | `/api/v1/unidades` | `prefectura` *(req.)* | `1 h` | Comisarías / unidades pertenecientes a una prefectura |

### 3. Estadísticas delictuales

Todos los endpoints aceptan `semana` *(req.)*, `ano` *(req., 2015–2100)* y filtros opcionales `zona`, `prefectura` o `unidad`. Si no se indica ninguno, consulta a nivel **NACIONAL**; si se indica `unidad`, prevalece sobre `prefectura` y `zona`.

| Método | Ruta | Caché CDN | Descripción |
| :--- | :--- | :---: | :--- |
| `GET` | `/api/v1/estadisticas` | `15 min` | Consulta unificada (`tipo`: `eventos`, `detenidos`, `detenciones`, `umbrales`) |
| `GET` | `/api/v1/estadisticas/eventos` | `15 min` | Casos policiales / eventos delictuales |
| `GET` | `/api/v1/estadisticas/detenidos` | `15 min` | Estadísticas de personas detenidas |
| `GET` | `/api/v1/estadisticas/detenciones` | `15 min` | Estadísticas de detenciones |
| `GET` | `/api/v1/estadisticas/umbrales` | `15 min` | Umbrales históricos anuales (5+ años) |

### 4. Capas geográficas (GeoJSON `EPSG:4326`)

| Método | Ruta | Parámetros | Caché CDN | Descripción |
| :--- | :--- | :--- | :---: | :--- |
| `GET` | `/api/v1/mapa/delitos` | `bbox` *(req.)*, `delito`, `zoom` (`1–20`), `fecha_desde`, `fecha_hasta` | `10 min` | Hexágonos de concentración delictual (por defecto últimos 91 días) |
| `GET` | `/api/v1/mapa/factores-riesgo` | `bbox` *(req.)*, `campo` (`ctpi_tipo` o `ctpi_descripcion`), `valor` | `10 min` | Factores de riesgo dentro del bounding box |

#### Valores válidos para filtros de mapa

| `delito` (`/api/v1/mapa/delitos`) | Significado | `valor` (`/api/v1/mapa/factores-riesgo`) |
| :--- | :--- | :--- |
| `EVE_HURTO` | Hurtos *(por defecto)* | `SITUACIONAL` *(por defecto)* |
| `EVE_LESIONES` | Lesiones | `SOCIAL` |
| `EVE_ROB_FUVI` | Robos (fuerza/violencia) | `VIAL` |
| `EVE_ROB_VI` | Robos con violencia | `INCENDIO FORESTAL` |
| `EVE_ROB_FU` | Robos con fuerza | *(o descripción específica con `campo=ctpi_descripcion`)* |

<p align="center">
  <img src="assets/stop-divider.svg" alt="" width="100%" />
</p>

## 💻 Ejemplos de uso

### `curl`

```bash
BASE="https://stop-carabineros-api.angelgabrieltroncoso2019.workers.dev"

# 1. Listar semanas disponibles
curl "$BASE/api/v1/semanas"

# 2. Listar zonas policiales
curl "$BASE/api/v1/zonas"

# 3. Estadísticas nacionales de eventos (Semana 47 de 2026)
curl "$BASE/api/v1/estadisticas/eventos?semana=SEMANA%2047&ano=2026"

# 4. Estadísticas de una comisaría específica
curl "$BASE/api/v1/estadisticas/eventos?semana=SEMANA%2047&ano=2026&unidad=2DA.%20COM.%20SANTIAGO"

# 5. Umbrales históricos anuales
curl "$BASE/api/v1/estadisticas/umbrales?semana=SEMANA%2047&ano=2026"

# 6. Capa GeoJSON hexagonal de hurtos (Santiago Centro)
curl "$BASE/api/v1/mapa/delitos?bbox=-70.68,-33.47,-70.62,-33.43&delito=EVE_HURTO&zoom=13"

# 7. Capa GeoJSON de factores de riesgo situacionales
curl "$BASE/api/v1/mapa/factores-riesgo?bbox=-70.68,-33.47,-70.62,-33.43&valor=SITUACIONAL"
```

### Python (`httpx`)

```python
import httpx

BASE = "https://stop-carabineros-api.angelgabrieltroncoso2019.workers.dev"

with httpx.Client(base_url=BASE, timeout=30.0) as client:
    # Obtener la semana más reciente
    ultima_semana = client.get("/api/v1/semanas").json()[0]

    # Consultar eventos delictuales a nivel nacional
    res = client.get(
        "/api/v1/estadisticas/eventos",
        params={"semana": ultima_semana["semana"], "ano": ultima_semana["ano"]},
    )
    data = res.json()
    print(f"{data['semana']}/{data['ano']} ({data['entidad']}): {data['total_registros']} categorías")
    print(f"Caché CDN: {res.headers.get('x-edge-cache')}")
```

### JavaScript (`fetch`)

```javascript
const BASE = "https://stop-carabineros-api.angelgabrieltroncoso2019.workers.dev";

const url = `${BASE}/api/v1/mapa/delitos?bbox=-70.68,-33.47,-70.62,-33.43&delito=EVE_HURTO&zoom=13`;
const res = await fetch(url);
const geojson = await res.json();

console.log(`Hexágonos recibidos: ${geojson.features.length}`);
console.log("Caché CDN:", res.headers.get("x-edge-cache")); // MISS o HIT
```

### Ejemplo de respuesta (`/api/v1/estadisticas/eventos`)

```json
{
  "tipo": "eventos",
  "semana": "SEMANA 47",
  "ano": 2026,
  "nivel": "nacional",
  "entidad": "NACIONAL",
  "caso_stop": "11",
  "total_registros": 13,
  "datos": [
    {
      "delito": "Homicidios",
      "tipo": 1,
      "crime_id": 1,
      "ultima_semana_ano_anterior": 17,
      "ultima_semana_ano_actual": 11,
      "ultima_semana_variacion_pct": -35,
      "ultimo_mes_ano_anterior": 72,
      "ultimo_mes_ano_actual": 60,
      "ultimo_mes_variacion_pct": -17,
      "ano_en_curso_anterior": 689,
      "ano_en_curso_actual": 760,
      "ano_en_curso_variacion_pct": 10
    }
  ]
}
```

### Headers útiles en la respuesta

| Header | Ejemplo | Significado |
| :--- | :--- | :--- |
| `X-Edge-Cache` | `HIT` / `MISS` / `BYPASS` | Estado de caché en el borde de Cloudflare |
| `Cache-Control` | `public, max-age=900, s-maxage=900` | TTL de caché cliente y CDN |
| `X-RateLimit-Limit` | `60` | Límite de peticiones por minuto por IP |
| `X-RateLimit-Remaining` | `58` | Peticiones restantes en la ventana actual |
| `Retry-After` | `42` | Segundos de espera si recibes `429 Too Many Requests` |

<p align="center">
  <img src="assets/stop-divider.svg" alt="" width="100%" />
</p>

## ⚙️ Desarrollo local y pruebas

```bash
# Instalar dependencias
pip install -r requirements.txt

# Levantar servidor de desarrollo
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# Ejecutar suite de pruebas
pytest -v
```

### Variables de entorno

Copia [.env.example](.env.example) a `.env` para personalizar:

| Variable | Por defecto | Descripción |
| :--- | :---: | :--- |
| `STOP_API_PROXY_URL` | *(vacío)* | Proxy HTTP/HTTPS/SOCKS5 opcional (`http://usuario:clave@host:puerto`) |
| `STOP_API_HTTP_TIMEOUT_SECONDS` | `50` | Timeout HTTP hacia STOP |
| `STOP_API_FORCE_IPV4` | `true` | Fuerza salida IPv4 en conexión directa |
| `STOP_API_RATE_LIMIT_ENABLED` | `true` | Activa el limitador anti-abuso en memoria |
| `STOP_API_RATE_LIMIT_PER_MINUTE` | `60` | Máximo de requests/minuto por IP |
| `STOP_API_RATE_LIMIT_GLOBAL_PER_MINUTE` | `300` | Tope global de requests/minuto por instancia |

> **Nota sobre proxies:** los tokens de *Web Scraping API* (como `IPROYAL_WS_TOKEN`) **no** son compatibles porque los endpoints internos de STOP exigen HTTP `POST` con cookie y header `XSRF-TOKEN`. Si se configura una URL de proxy inválida, `/`, `/health`, `/docs` y `/diagnostico` siguen respondiendo sin filtrar credenciales.

<p align="center">
  <img src="assets/stop-divider.svg" alt="" width="100%" />
</p>

## 📦 Despliegue

### Opción 1: Docker / Google Cloud Run + Cloudflare Free *(producción actual)*

```bash
docker build -t stop-carabineros-api .
docker run -d -p 8000:8000 --name stop-api stop-carabineros-api
```

- **Backend:** Google Cloud Run en `southamerica-west1` (Santiago, Chile) con `--min-instances=0 --max-instances=1 --memory=512Mi`.
- **Edge CDN:** Cloudflare Worker ([cloudflare/worker.js](cloudflare/worker.js) + [cloudflare/wrangler.toml](cloudflare/wrangler.toml)) que normaliza el orden de los query params para maximizar *cache hits*, habilita CORS abierto y responde `OPTIONS`/`405` sin despertar Cloud Run.

### Opción 2: Vercel (Python Runtime)

El repositorio mantiene el entrypoint zero-config [app/main.py](app/main.py) y [vercel.json](vercel.json). Para consultar datos en vivo desde regiones cloud bloqueadas por `stop.carabineros.cl`, es necesario configurar `STOP_API_PROXY_URL` con un proxy HTTP/SOCKS5 válido.

```bash
vercel login
vercel dev
vercel --prod
```

<p align="center">
  <img src="assets/stop-divider.svg" alt="" width="100%" />
</p>

<p align="center">
  <sub>Hecho para facilitar el análisis cívico, académico y geoespacial con datos públicos de Chile 🇨🇱</sub>
</p>
