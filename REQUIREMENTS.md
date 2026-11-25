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
