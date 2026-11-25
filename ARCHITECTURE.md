# Arquitectura inicial

El MVP se ejecuta localmente con Docker Compose. React y TypeScript
presentan el dashboard. FastAPI recibe las solicitudes y ejecuta la
lógica en Python. PostgreSQL guarda los comentarios, los resultados de
clasificación y las membresías por organización.

## Módulos del backend

- **Acceso:** verifica la identidad, la organización y el rol del usuario.
- **Ingesta:** valida el CSV, registra los rechazos y guarda las filas
  válidas sin duplicados.
- **Análisis:** clasifica comentarios y calcula en SQL los indicadores
  que compara el dashboard.
- **Recuperación:** busca comentarios autorizados y prepara la evidencia
  para responder con citas. Si la evidencia es insuficiente, lo indica.

## Flujo de importación

1. El analista carga un CSV desde la interfaz.
2. La API verifica que el usuario tenga permiso de importación en la
   organización seleccionada.
3. El módulo de ingesta valida las filas y guarda las aceptadas junto
   con la referencia al lote de origen.
4. La API devuelve los totales y el motivo de cada rechazo.

## Decisión inicial

El backend será un monolito modular: los módulos tienen responsabilidades
propias y se ejecutan en una sola aplicación. Esto simplifica el arranque
local, las pruebas y el despliegue del MVP.

## Modelo de datos

### Usuarios y organizaciones

- `Organization` representa a una empresa.
- `User` representa a una persona que usa la aplicación.
- `Membership` vincula a un usuario con una organización y define su rol:
  analista o responsable de operaciones.

### Importación y comentarios

- `ImportBatch` registra la organización, el origen, la fecha y los totales
  de cada importación.
- `Feedback` guarda el comentario original, la fecha, el canal, la puntuación
  opcional, el identificador externo y el lote y fila de origen.

### Clasificación y evidencia

- `FeedbackClassification` registra el tema, el sentimiento, el estado de
  revisión y la versión del modelo para un comentario.
- `EvidenceChunk` vincula el texto usado en la búsqueda con el comentario
  original. En el MVP, cada fragmento contiene un comentario completo.
- `AnalysisRun` registra la consulta, el resultado y las fuentes citadas
  para poder revisar cómo se obtuvo la respuesta.

### Persistencia de predicciones

La tabla `feedback_classifications` guarda una fila por comentario,
tipo de clasificación y versión del modelo. Así, el tema y el
sentimiento pueden quedar pendientes de revisión de forma independiente.

| Campo | Propósito |
| --- | --- |
| `feedback_id` | Identifica el comentario mediante una clave foránea a `feedback.id`. |
| `classification_type` | Indica si la fila corresponde a `topic` o `sentiment`. |
| `predicted_label` | Guarda la etiqueta propuesta por el modelo. |
| `confidence` | Guarda la puntuación del modelo entre 0 y 1. |
| `review_status` | Indica `accepted` o `pending_review` según el umbral del clasificador. |
| `model_version` | Identifica la versión del modelo que produjo la predicción. |
| `created_at` | Registra cuándo se guardó la predicción. |

La combinación de `feedback_id`, `classification_type` y `model_version`
es única. Esto evita duplicados al repetir una clasificación con la misma
versión y permite conservar resultados de versiones anteriores.

La organización se obtiene a través de `feedback`. Las consultas se
filtran por `feedback.organization_id`.

### Reglas de integridad

- Una membresía es única por usuario y organización.
- Un comentario es único por organización, origen e identificador externo.
- Las referencias entre lotes, comentarios, clasificaciones y fuentes
  deben pertenecer a la misma organización.
