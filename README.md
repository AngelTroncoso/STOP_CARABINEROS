# API Pública STOP Carabineros de Chile

API REST pública construida con **Python** y **FastAPI** que expone de forma estructurada, tipada y documentada (OpenAPI / Swagger) los datos públicos del **Sistema Táctico de Operación Policial (STOP)** de Carabineros de Chile ([stop.carabineros.cl](https://stop.carabineros.cl/)).

## Características

- **Catálogos territoriales y temporales**: semanas disponibles, zonas policiales, prefecturas y unidades/comisarías.
- **Estadísticas delictuales**: eventos (casos policiales), detenidos, detenciones y umbrales históricos (5+ años), con resolución automática de nivel territorial (`nacional`, `zona_metropolitana`, `zona`, `prefectura`, `unidad`).
- **Capas geográficas (GeoJSON)**: hexágonos de concentración delictual y factores de riesgo (situacionales, sociales, viales e incendios forestales) por *bounding box* (`EPSG:4326`).
- **Sesión XSRF automática y caché TTL en memoria**: maneja automáticamente las cookies de sesión de Laravel (`XSRF-TOKEN`) y cachea respuestas para ofrecer baja latencia sin sobrecargar el portal de origen.
- **Diagnóstico de conectividad (`/diagnostico`)**: comprueba conectividad real desde el servidor usando el mismo transporte configurado (directo o vía proxy), sin exponer credenciales.
- **CORS habilitado** para consumo desde cualquier frontend o cliente público.

## URL pública en producción (Cloudflare Free + Cloud Run Santiago)

- **API pública recomendada (CDN + protección DDoS):** `https://stop-carabineros-api.angelgabrieltroncoso2019.workers.dev`
- **Swagger UI:** `https://stop-carabineros-api.angelgabrieltroncoso2019.workers.dev/docs`
- **ReDoc:** `https://stop-carabineros-api.angelgabrieltroncoso2019.workers.dev/redoc`
- **Diagnóstico:** `https://stop-carabineros-api.angelgabrieltroncoso2019.workers.dev/diagnostico`

El borde gratuito de Cloudflare ([cloudflare/worker.js](cloudflare/worker.js)) cachea las respuestas `GET` según los headers `Cache-Control` (`s-maxage`) de FastAPI, normaliza el orden de los query params y responde `OPTIONS`/`405` sin consumir Cloud Run.

*(Origen interno en Google Cloud Run `southamerica-west1`, Santiago de Chile: `https://stop-carabineros-api-253925950091.southamerica-west1.run.app`.)*

## Instalación y ejecución local

```bash
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Documentación interactiva disponible en:
- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

## Endpoints principales

| Método | Ruta | Descripción |
| :--- | :--- | :--- |
| `GET` | `/` | Información general de la API y enlaces útiles |
| `GET` | `/health` | Estado del servicio |
| `GET` | `/diagnostico` | Verifica conectividad real hacia `stop.carabineros.cl` |
| `GET` | `/api/v1/semanas` | Semanas estadísticas disponibles |
| `GET` | `/api/v1/zonas` | Zonas policiales |
| `GET` | `/api/v1/prefecturas?zona=...` | Prefecturas de una zona |
| `GET` | `/api/v1/unidades?prefectura=...` | Unidades/comisarías de una prefectura |
| `GET` | `/api/v1/estadisticas` | Consulta unificada (`tipo`: `eventos`, `detenidos`, `detenciones`, `umbrales`) |
| `GET` | `/api/v1/estadisticas/eventos` | Casos policiales / eventos delictuales |
| `GET` | `/api/v1/estadisticas/detenidos` | Detenidos |
| `GET` | `/api/v1/estadisticas/detenciones` | Detenciones |
| `GET` | `/api/v1/estadisticas/umbrales` | Umbrales históricos por año |
| `GET` | `/api/v1/mapa/delitos` | GeoJSON hexagonal de delitos (`EVE_LESIONES`, `EVE_ROB_FUVI`, `EVE_ROB_VI`, `EVE_ROB_FU`, `EVE_HURTO`) |
| `GET` | `/api/v1/mapa/factores-riesgo` | GeoJSON de factores de riesgo (`SITUACIONAL`, `SOCIAL`, `VIAL`, `INCENDIO FORESTAL`) |

## Ejemplos de uso

```bash
# Listar semanas
curl "http://localhost:8000/api/v1/semanas"

# Estadísticas nacionales de eventos para la semana 47 de 2026
curl "http://localhost:8000/api/v1/estadisticas/eventos?semana=SEMANA%2047&ano=2026"

# Estadísticas de una comisaría específica
curl "http://localhost:8000/api/v1/estadisticas/eventos?semana=SEMANA%2047&ano=2026&unidad=2DA.%20COM.%20SANTIAGO"

# Capa GeoJSON de hurtos en el centro de Santiago
curl "http://localhost:8000/api/v1/mapa/delitos?bbox=-70.68,-33.47,-70.62,-33.43&delito=EVE_HURTO&zoom=13"

# Capa GeoJSON de factores de riesgo
curl "http://localhost:8000/api/v1/mapa/factores-riesgo?bbox=-70.68,-33.47,-70.62,-33.43&valor=SITUACIONAL"
```

## Variables de entorno

Copia [.env.example](.env.example) a `.env` si necesitas personalizar la configuración:

| Variable | Descripción |
| :--- | :--- |
| `STOP_API_PROXY_URL` | Proxy HTTP/HTTPS/SOCKS5 opcional (ej. `http://usuario:clave@host:puerto`). Si se deja vacío o es inválido, `/`, `/health`, `/docs` y `/diagnostico` siguen funcionando sin tumbar la app. |
| `STOP_API_HTTP_TIMEOUT_SECONDS` | Timeout HTTP hacia STOP (por defecto `50`). |
| `STOP_API_FORCE_IPV4` | Fuerza salida IPv4 en conexión directa (por defecto `true`). |
| `STOP_API_RATE_LIMIT_ENABLED` | Habilita protección anti-abuso en memoria (por defecto `true`). |
| `STOP_API_RATE_LIMIT_PER_MINUTE` | Máximo de requests/minuto por IP (por defecto `60`). |
| `STOP_API_RATE_LIMIT_GLOBAL_PER_MINUTE` | Tope global de requests/minuto por instancia (por defecto `300`). |

> **Nota:** `stop.carabineros.cl` puede bloquear o ignorar conexiones provenientes de IPs de datacenters cloud (como Vercel `iad1`/`gru1`). Los tokens de *Web Scraping API* (como `IPROYAL_WS_TOKEN`) **no** son compatibles porque los endpoints internos de STOP requieren HTTP `POST` con cookie/header `XSRF-TOKEN`.

## Pruebas

```bash
pytest -v
```

## Despliegue

### Opción 1: Docker / Cloud Run / VPS (recomendado)

```bash
docker build -t stop-carabineros-api .
docker run -d -p 8000:8000 --name stop-api stop-carabineros-api
```

En Google Cloud Run (`southamerica-west1`, Santiago de Chile), la API se conecta directamente a `stop.carabineros.cl` sin proxy y con `--min-instances=0 --max-instances=1`. Los headers `Cache-Control` (`public, s-maxage=...`) permiten poner **Cloudflare** (plan Free) delante para caché CDN y protección DDoS, manteniendo el costo prácticamente en $0.

### Opción 2: Vercel (Python Runtime)

El proyecto utiliza el entrypoint automático [app/main.py](app/main.py) (zero-config para FastAPI en Vercel) y [vercel.json](vercel.json). Para consultar datos en vivo desde Vercel cuando `stop.carabineros.cl` bloquee la región cloud, configura `STOP_API_PROXY_URL` con un proxy HTTP/SOCKS5 real (por ejemplo residencial en Chile o un VPS propio con Squid).

```bash
vercel login
vercel dev
vercel --prod
```
