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
cruzada estratificada de cuatro rondas.

| Versión | Comentarios | F1 macro tema | F1 macro sentimiento |
| --- | --- | --- | --- |
| `synthetic-v1` | 18 | 0,45 | 0,29 |
| `synthetic-v2` | 72 | 0,67 | 0,46 |

`synthetic-v2` tiene 8 comentarios por cada combinación de tema y
sentimiento. Incluye casos difíciles a propósito: sarcasmo, opiniones
mixtas, faltas de ortografía y un intento de inyección de instrucciones.
El sentimiento sigue bajo porque TF-IDF cuenta palabras y no detecta
sarcasmo; esos casos servirán para comparar con un modelo de lenguaje.

## Umbral de revisión

Cada clasificador devuelve una etiqueta y una puntuación entre 0 y 1.
Usaremos 0,60 como umbral provisional para la demo local.

- Si la puntuación es mayor o igual a 0,60, guarda `accepted`.
- Si la puntuación es menor a 0,60, guarda `pending_review`.

Aplica la regla por separado a tema y sentimiento. Si el tema obtiene
0,72 y el sentimiento obtiene 0,48, el tema queda `accepted` y el
sentimiento queda `pending_review`.

El umbral se ajustará con un conjunto de evaluación más amplio.

## Demo de guardado local

Ejecuta desde la raíz del repositorio, con las dependencias de desarrollo
instaladas, PostgreSQL iniciado y las migraciones aplicadas. Ejecuta primero
la demo de importación del README para cargar comentarios en `Feedback Demo A`.

Obtén el ID de la organización y el de un comentario:

```powershell
docker compose exec -T db psql -U feedback_dev -d feedback_intelligence -c "SELECT f.organization_id, f.id AS feedback_id FROM feedback f JOIN organizations o ON o.id = f.organization_id WHERE o.name = 'Feedback Demo A' ORDER BY f.id LIMIT 1;"
```

Sustituye `ID_ORG` e `ID_COMENTARIO` por los números de la consulta:

```powershell
$env:PYTHONPATH = (Resolve-Path -LiteralPath src).Path
.\.venv\Scripts\python.exe scripts/demo_classification.py ID_ORG ID_COMENTARIO
Remove-Item Env:PYTHONPATH
```

Si el comentario aún no tiene predicciones de `synthetic-v2`, la primera
ejecución muestra `New predictions: 2`. Al repetir el comando con los
mismos IDs, muestra `New predictions: 0`.
