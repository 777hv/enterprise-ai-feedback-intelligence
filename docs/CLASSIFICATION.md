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
$env:PYTHONPATH = (Resolve-Path -LiteralPath src).Path
.\.venv\Scripts\python.exe scripts/evaluate_topics.py
```

Con 12 comentarios sintéticos y el modelo original (TF-IDF de palabras),
el F1 macro fue 0,33.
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
$env:PYTHONPATH = (Resolve-Path -LiteralPath src).Path
.\.venv\Scripts\python.exe scripts/evaluate_topics.py --combined
.\.venv\Scripts\python.exe scripts/calibrate_threshold.py
Remove-Item Env:PYTHONPATH
```

El script evalúa dos clasificadores por separado mediante validación
cruzada estratificada de cuatro rondas. El modelo está definido en
`build_model()` de `src/feedback_intelligence/classification_model.py`.

| Versión | Comentarios | Modelo | F1 macro tema | F1 macro sentimiento |
| --- | --- | --- | --- | --- |
| `synthetic-v1` | 18 | TF-IDF de palabras, C=1 | 0,45 | 0,29 |
| `synthetic-v2` | 72 | TF-IDF de palabras, C=1 | 0,67 | 0,46 |
| `synthetic-v3` | 72 | TF-IDF de caracteres 2–5, C=10 | 0,76 | 0,49 |

`synthetic-v2` y `v3` tienen 8 comentarios por cada combinación de tema y
sentimiento. Incluyen casos difíciles a propósito: sarcasmo, opiniones
mixtas, faltas de ortografía y un intento de inyección de instrucciones.

### Por qué cambió el modelo en `synthetic-v3`

Comparamos 12 configuraciones con cinco particiones distintas de la
validación cruzada, para que una partición favorable no decidiera.
Promedio de F1 macro:

| Configuración | Tema | Sentimiento |
| --- | --- | --- |
| Palabras, C=1 (anterior) | 0,65 | 0,45 |
| Caracteres 2–5, C=10 (elegida) | 0,72 | 0,53 |
| Caracteres 2–5, C=100 | 0,73 | 0,52 |

- **N-gramas de caracteres:** comparan fragmentos de palabras, así que
  «envio» se parece a «envío» y «pesimo» a «pésimo».
- **C=10:** con C=1 la regularización aplastaba las puntuaciones hacia
  1/3 y ninguna superaba el umbral de 0,60.

La configuración se eligió con los mismos 72 comentarios con los que se
evalúa, así que las cifras son optimistas. Un conjunto de prueba separado
dará la medida real.

## Umbral de revisión

Cada clasificador devuelve una etiqueta y una puntuación entre 0 y 1.
Usamos 0,60 como umbral para la demo local.

- Si la puntuación es mayor o igual a 0,60, guarda `accepted`.
- Si la puntuación es menor a 0,60, guarda `pending_review`.

Aplica la regla por separado a tema y sentimiento. Si el tema obtiene
0,72 y el sentimiento obtiene 0,48, el tema queda `accepted` y el
sentimiento queda `pending_review`.

### Calibración del umbral

`scripts/calibrate_threshold.py` puntúa cada comentario con un modelo que
no lo vio al entrenar y mide, para cada umbral, la **cobertura** (qué parte
se acepta sola) y la **precisión** (qué parte de lo aceptado es correcto).

| Umbral 0,60 | Cobertura | Precisión |
| --- | --- | --- |
| Tema, `synthetic-v2` | 0 % | — |
| Tema, `synthetic-v3` | 36 % | 94 % |
| Sentimiento, `synthetic-v3` | 20 % | 61 % |

En tema, 0,60 acepta un tercio de los comentarios y acierta en 94 de cada
100; el resto pasa a revisión humana. En sentimiento ningún umbral supera
el 67 % de precisión, porque el modelo no reconoce el sarcasmo ni las
opiniones mixtas. Se mantiene en revisión hasta comparar con un modelo
de lenguaje.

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

Si el comentario aún no tiene predicciones de `synthetic-v3`, la primera
ejecución muestra `New predictions: 2`. Al repetir el comando con los
mismos IDs, muestra `New predictions: 0`.
