# Indicadores del dashboard

El dashboard compara dos periodos de una misma organización. Cada
periodo usa `submitted_on` e incluye las fechas de inicio y fin.

## Indicadores por periodo

- Total de comentarios, incluidos los pendientes y los sin clasificar.
- Puntuación promedio de los comentarios que tienen `rating`. Si ninguno
  tiene puntuación, el promedio queda vacío.
- Cantidad y proporción por tema. La proporción se calcula dividiendo
  la cantidad de la categoría por el total de comentarios del periodo.

## Categorías de tema

Para ambos periodos se consulta la misma versión del modelo. Cada
comentario se cuenta en una sola categoría.

- Con predicción `accepted`, se cuenta en `delivery`, `support` o `product`.
- Con predicción `pending_review`, se cuenta en «Pendiente de revisión».
- Si falta una predicción de tema para esa versión, se cuenta en
  «Sin clasificar».

## Comparación

El cambio se expresa en puntos porcentuales: porcentaje del segundo
periodo menos porcentaje del primero. Si un periodo tiene cero
comentarios, se muestra «Sin datos» y se omite el cambio.

Si delivery pasa de 2 de 5 comentarios (40 %) a 3 de 6 (50 %), el cambio es de +10 puntos porcentuales.
