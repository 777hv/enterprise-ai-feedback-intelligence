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
