# Estado del proyecto

## Completado

- Base de FastAPI y PostgreSQL con migraciones de Alembic.
- Importación CSV con validación, registro de lotes y control de duplicados.
- Ruta protegida con token y permiso de analista por organización.
- Última verificación del bloque de importación: 12 pruebas aprobadas.

## Próximo bloque

Preparar una demostración local reproducible con dos organizaciones
ficticias. Un analista debe poder importar el CSV en su organización
y recibir un rechazo al intentar importarlo en la otra.
