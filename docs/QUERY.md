# Consulta con citas

El analista hace una pregunta en lenguaje natural y recibe los comentarios
de su organización que la respaldan. Cada cita es el texto exacto del
comentario y enlaza a su fuente, para poder verificarla.

## Rutas

| Ruta | Respuesta |
| --- | --- |
| `GET /organizations/{id}/query?question=...` | Hasta 5 citas ordenadas por relevancia. |
| `GET /organizations/{id}/feedback/{feedback_id}` | El comentario original de una cita. |

Ambas exigen un token válido y pertenecer a la organización. Un comentario
de otra organización responde 404, aunque su ID exista.

## Cómo se busca

Usa la búsqueda de texto completo de PostgreSQL en español: descarta las
palabras vacías («qué», «del») y reduce cada palabra a su raíz («soporte»
→ «soport»). Basta con que el comentario contenga una de las palabras
relevantes de la pregunta; la puntuación `ts_rank` ordena los resultados.

## Falta de evidencia

Si ningún comentario coincide, la respuesta trae `insufficient_evidence:
true` y la lista de citas vacía. El sistema no redacta una respuesta sin
fuentes.

```json
{
  "question": "¿Qué opinan de la factura?",
  "insufficient_evidence": true,
  "citations": []
}
```

## Límites actuales

- Busca por palabras, no por significado: «demora» no encuentra «tardó».
  La búsqueda semántica está prevista para las semanas 5–6.
- No hay índice de texto completo; cada consulta recorre los comentarios
  de la organización.
