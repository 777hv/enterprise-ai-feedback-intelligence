# Requisitos del MVP

## RF-01 · Importar comentarios desde un CSV

Como analista de experiencia del cliente, quiero importar un archivo CSV
con datos ficticios para usar los comentarios en el análisis.

### Criterios de aceptación

- Al finalizar, la aplicación muestra cuántas filas se importaron,
  cuántas se rechazaron y cuántas eran duplicadas.
- Para cada fila rechazada, la aplicación indica su número y el motivo.
- Si se vuelve a importar el mismo archivo, no se crean comentarios adicionales.

## RF-02 · Comparar dos periodos en el dashboard

Como analista de experiencia del cliente, quiero comparar dos periodos
para identificar qué problemas se volvieron más frecuentes.

### Criterios de aceptación

- El analista puede elegir dos rangos de fechas.
- Para cada periodo, el dashboard muestra el total de comentarios,
  la puntuación promedio de los que tienen puntuación y la cantidad
  de comentarios por tema.
- Para cada tema, el dashboard muestra su proporción del total de
  comentarios y el cambio entre periodos en puntos porcentuales.
- Si un periodo no tiene comentarios, el dashboard indica que no hay
  datos y omite el cálculo del cambio.


## RF-03 · Clasificar comentarios por sentimiento y tema

Como analista de experiencia del cliente, quiero agrupar los comentarios
por tema y sentimiento para identificar problemas recurrentes.

### Criterios de aceptación

- Cada comentario recibe un tema principal y un sentimiento
  (positivo, neutro o negativo).
- Si el modelo no alcanza el umbral de confianza para una etiqueta,
  la aplicación marca esa etiqueta como «pendiente de revisión».
- Cada clasificación conserva la versión del modelo que la produjo.
- El dashboard incluye los comentarios con tema pendiente en el total
  del periodo y los muestra en una categoría aparte.

## RF-04 · Consultar el feedback con citas

Como analista, quiero hacer preguntas sobre los comentarios y consultar
las fuentes que respaldan la respuesta.

### Criterios de aceptación

- Cada conclusión sobre los comentarios cita al menos una fuente que
  la respalda. La cita permite abrir el comentario original.
- Los conteos y porcentajes provienen de consultas a la base de datos.
- Si la evidencia no permite responder, la aplicación lo indica.

## RF-05 · Controlar el acceso por organización

- El analista puede importar y consultar datos de su organización.
- El responsable de operaciones puede consultar resultados y fuentes.
  Si intenta importar, la API rechaza la solicitud.
- Con dos organizaciones de prueba, la API rechaza accesos a lotes,
  resultados y comentarios de la otra organización, incluso si el
  usuario conoce el identificador.

## Requisitos no funcionales

- El entorno local debe poder iniciarse con Docker Compose.
- La aplicación debe validar el formato y el tamaño del CSV antes de
  importarlo y explicar el error si el archivo se rechaza.
- Los registros técnicos incluyen duración, estado e identificador de
  la operación. Se excluye el texto de los comentarios.
- La integración continua ejecuta pruebas de importación, métricas
  del dashboard y permisos.

## Alcance del MVP

La demo local cubre importación de CSV ficticios, comparación de periodos,
clasificación básica, respuestas con citas y acceso por organización.

PDF, búsqueda híbrida, reranking, MCP, aprobación humana y despliegue
en Azure quedan para fases posteriores.
