# Estado del proyecto

## Completado

- Base de FastAPI y PostgreSQL con migraciones de Alembic.
- Importación CSV con validación, registro de lotes y control de duplicados.
- Ruta protegida con token y permiso de analista por organización.
- Última verificación del bloque de importación: 12 pruebas aprobadas.
- Demo local de importación con dos organizaciones ficticias, verificación de permisos y control de duplicados.
- Primera evaluación local del clasificador de temas con 12 comentarios sintéticos y F1 macro de 0,33.
- Evaluación local de tema y sentimiento con 18 comentarios sintéticos y F1 macro de 0,45 y 0,29, respectivamente

## Próximo bloque

Definir cómo guardar las predicciones, la versión del modelo y el estado de revisión de cada etiqueta.
