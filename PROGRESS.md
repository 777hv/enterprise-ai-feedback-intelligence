# Estado del proyecto

## Completado

- Base de FastAPI y PostgreSQL con migraciones de Alembic.
- Importación CSV con validación, registro de lotes y control de duplicados.
- Ruta protegida con token y permiso de analista por organización.
- Última verificación del bloque de importación: 12 pruebas aprobadas.
- Demo local de importación con dos organizaciones ficticias, verificación de permisos y control de duplicados.
- Primera evaluación local del clasificador de temas con 12 comentarios sintéticos y F1 macro de 0,33.
- Evaluación local de tema y sentimiento con 18 comentarios sintéticos y F1 macro de 0,45 y 0,29, respectivamente
- Persistencia de predicciones por organización, tipo y versión del modelo. Suite completa con PostgreSQL: 13 pruebas aprobadas.
- Demo local de clasificación con guardado de tema y sentimiento, versión del modelo y umbral de revisión de 0,60.
- API del dashboard con comparación de periodos, métricas por tema y acceso por organización. Suite con PostgreSQL: 17 pruebas aprobadas.
- Interfaz del dashboard conectada a FastAPI, con comparación por tema y verificación local de la consulta autenticada.
- Conjunto de clasificación ampliado a 72 comentarios (`synthetic-v2`): F1 macro de 0,67 para tema y 0,46 para sentimiento.
- Consulta con citas verificables por organización, apertura de la fuente y aviso de evidencia insuficiente. Suite con PostgreSQL: 18 pruebas aprobadas.

- Interfaz de consulta con citas, apertura de la fuente con el token y aviso de evidencia insuficiente, verificada contra la API local a través del proxy de Vite.

- Modelo `synthetic-v3` (n-gramas de caracteres, C=10): F1 macro de 0,76 en tema y 0,49 en sentimiento. Con el umbral de 0,60, tema acepta el 36 % con 94 % de precisión. Suite con PostgreSQL: 20 pruebas aprobadas.

## Próximo bloque

Ensayar la demo completa del objetivo de 30 días: importar, comparar periodos y consultar con citas.
