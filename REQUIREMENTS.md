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
