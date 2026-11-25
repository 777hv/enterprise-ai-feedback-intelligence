# Clasificación de comentarios

## Tema principal

- `delivery` — Entregas, envíos y seguimiento de pedidos.
- `support` — Atención al cliente y seguimiento de solicitudes.
- `product` — Calidad, características y funcionamiento del producto.

Asigna el tema según el problema principal del comentario. Si el cliente
elogia el producto pero se queja de la demora, asigna `delivery`.

| Comentario                                                         | Etiqueta esperada |
| ------------------------------------------------------------------ | ----------------- |
| El pedido llegó tres días después de lo prometido.                 | `delivery`        |
| La guía indica que el paquete fue entregado, pero nunca lo recibí. | `delivery`        |
| Abrí una solicitud y aún no me responden.                          | `support`         |
| Tuve que llamar dos veces para que resolvieran mi consulta.        | `support`         |
| El botón de encendido dejó de funcionar al segundo día.            | `product`         |
| La cremallera se rompió durante el primer uso.                     | `product`         |

## Evaluación inicial

- Dividiremos los 12 ejemplos en cuatro grupos de tres, con un
  comentario de cada tema en cada grupo.
- En cada ronda usaremos nueve ejemplos para entrenar y tres
  para evaluar. Cada comentario se evaluará una vez.
- Calcularemos el F1 de cada tema y el promedio de los tres
  valores (F1 macro).
- El resultado se usará como referencia local con datos sintéticos.

## Resultado inicial

Desde la raíz del repositorio, con las dependencias de desarrollo instaladas:

```powershell
.\.venv\Scripts\python.exe scripts/evaluate_topics.py
```

Con 12 comentarios sintéticos, el F1 macro fue 0,33.
El F1 por tema fue 0,25 para `delivery`, 0,25 para `product`
y 0,50 para `support`.

## Sentimiento

El sentimiento refleja la valoración que expresa el cliente.
Asigna una etiqueta según la valoración que predomina en el comentario.

| Etiqueta | Cuándo usarla | Ejemplo |
| --- | --- | --- |
| `positive` | Expresa satisfacción o un elogio. | El pedido llegó antes de lo previsto y en perfecto estado. |
| `neutral` | Describe un hecho o hace una pregunta sin valorar la experiencia. | ¿Dónde puedo consultar el estado del envío? |
| `negative` | Expresa una queja o insatisfacción. | Me molestó que el pedido llegara cuatro días tarde. |

Si el comentario combina elogios y quejas sin que predomine una valoración,
déjalo para revisión humana.

## Evaluación de tema y sentimiento

Desde la raíz del repositorio, ejecuta:

```powershell
.\.venv\Scripts\python.exe scripts/evaluate_topics.py --combined
```

El script evalúa dos clasificadores por separado mediante validación
cruzada estratificada de cuatro rondas. Con 18 comentarios sintéticos,
el F1 macro fue 0,45 para tema y 0,29 para sentimiento.
