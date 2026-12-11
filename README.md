# Enterprise AI Feedback Intelligence

[![CI](https://github.com/777hv/enterprise-ai-feedback-intelligence/actions/workflows/ci.yml/badge.svg)](https://github.com/777hv/enterprise-ai-feedback-intelligence/actions/workflows/ci.yml)

**Stack:** Python 3.14 · FastAPI · SQLAlchemy + Alembic · PostgreSQL 17 · JWT · React 19 + Vite + TypeScript · Docker Compose · GitHub Actions

Plataforma en desarrollo para que los equipos de experiencia del cliente
puedan importar comentarios, comparar periodos y verificar hallazgos con
las fuentes originales. El repositorio incluye un CSV de ejemplo con
datos ficticios.

## Estado actual

La API permite importar CSV con un token firmado y rol de analista en
la organización solicitada. PostgreSQL guarda los lotes y evita duplicados
por organización, origen e identificador externo. La respuesta informa
los conteos y las filas rechazadas. Los comentarios se clasifican por
tema y sentimiento, el dashboard compara dos periodos y la consulta
devuelve citas que abren el comentario original. Los pasos siguientes
están en la [hoja de ruta](ROADMAP.md).

## Arranque local en PowerShell

Requisitos: Python 3.14, Docker Desktop y Docker Compose.

```powershell
if (-not (Test-Path -LiteralPath .env)) {
    Copy-Item -LiteralPath .env.example -Destination .env
}
docker compose up -d --wait
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m uvicorn feedback_intelligence.main:app --app-dir src
```

Con la API en ejecución, abre `http://127.0.0.1:8000/docs` para ver el
contrato HTTP y `http://127.0.0.1:8000/health` para verificar el arranque.

La ruta `POST /organizations/{organization_id}/imports?source=demo`
recibe el archivo como cuerpo `text/csv`. Requiere una membresía de
analista, un token válido y la variable `AUTH_JWT_SECRET` en el proceso
de la API. La emisión de tokens y el alta de usuarios todavía requieren
preparación local. Las pruebas de integración preparan sus propios
usuarios, membresías y tokens ficticios.

## Demo de importación por organización

Con PostgreSQL iniciado, las migraciones aplicadas y las dependencias
de desarrollo instaladas, ejecuta desde la raíz:

```powershell
Get-Content -Raw -LiteralPath data/synthetic/demo_seed.sql |
    docker compose exec -T db psql -U feedback_dev -d feedback_intelligence -v ON_ERROR_STOP=1
$env:PYTHONPATH = (Resolve-Path -LiteralPath src).Path
.\.venv\Scripts\python.exe scripts/demo_import.py
Remove-Item Env:PYTHONPATH
```

La demo usa `TestClient` y un token temporal. La organización B devuelve
HTTP 403 porque el analista solo tiene acceso a A. En A, la API devuelve
HTTP 201 y la segunda importación informa 0 filas aceptadas, 1 rechazada
y 2 duplicadas. Cada solicitud aceptada registra un lote local.

## Importación desde la web (scraping)

`scripts/scrape_reviews.py` descarga reseñas públicas de
[web-scraping.dev](https://web-scraping.dev), un sitio hecho para
practicar scraping. Lee el JSON-LD (`schema.org/Review`) de cada producto,
espera 2 segundos entre páginas como pide su `robots.txt` y guarda un CSV
con el mismo formato que acepta el importador:

```powershell
$env:PYTHONPATH = (Resolve-Path -LiteralPath src).Path
.\.venv\Scripts\python.exe scripts/scrape_reviews.py --first 1 --last 5
Remove-Item Env:PYTHONPATH
```

El archivo queda en `data/scraped/reviews.csv` (ignorado por Git) y se
importa con `POST /organizations/{organization_id}/imports?source=web-scraping-dev`.
Cada reseña recibe un `external_id` estable, así que repetir el scraping
no duplica comentarios. Las reseñas están en inglés y el clasificador se
entrenó con ejemplos en español.

## Pruebas

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

Para incluir las pruebas de integración, inicia PostgreSQL, aplica las
migraciones y ejecuta:

```powershell
$env:RUN_POSTGRES_TESTS = "1"
.\.venv\Scripts\python.exe -m pytest -q
Remove-Item Env:RUN_POSTGRES_TESTS
```

## Estructura

| Ruta | Contenido |
| --- | --- |
| `src/feedback_intelligence/` | API, autenticación, permisos, lectura de CSV y almacenamiento. |
| `migrations/` | Esquema de PostgreSQL versionado con Alembic. |
| `tests/` | Pruebas de la API, validación e integración con PostgreSQL. |
| `data/synthetic/` | Datos ficticios de demostración. |

[Arquitectura](ARCHITECTURE.md) · [Requisitos](REQUIREMENTS.md) ·
[Contrato CSV](docs/CSV_IMPORT.md) · [Consulta con citas](docs/QUERY.md) ·
[Hoja de ruta](ROADMAP.md)
