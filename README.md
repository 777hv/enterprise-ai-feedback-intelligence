# Enterprise AI Feedback Intelligence

Plataforma en desarrollo para que los equipos de experiencia del cliente
puedan importar comentarios, comparar periodos y verificar hallazgos con
las fuentes originales. El repositorio incluye un CSV de ejemplo con
datos ficticios.

## Estado actual

La API permite importar CSV con un token firmado y rol de analista en
la organización solicitada. PostgreSQL guarda los lotes y evita duplicados
por organización, origen e identificador externo. La respuesta informa
los conteos y las filas rechazadas. El dashboard, la clasificación y
las respuestas con citas están en la [hoja de ruta](ROADMAP.md).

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
[Contrato CSV](docs/CSV_IMPORT.md) · [Hoja de ruta](ROADMAP.md)
