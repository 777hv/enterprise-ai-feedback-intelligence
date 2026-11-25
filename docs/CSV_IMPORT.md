# Contrato de importación CSV

El archivo usa UTF-8, coma como separador y la siguiente fila de encabezado:

```csv
external_id,submitted_on,channel,rating,comment
```

| Columna        | Regla                                                                   |
| -------------- | ----------------------------------------------------------------------- |
| `external_id` | Identificador obligatorio del sistema de origen, de hasta 200 caracteres. |
| `submitted_on` | Fecha válida y obligatoria en formato `YYYY-MM-DD`.                     |
| `channel`      | Canal obligatorio. Valores permitidos: `web`, `email`, `phone`.         |
| `rating`       | Entero de 1 a 5. Puede quedar vacío.                                    |
| `comment`      | Texto obligatorio. Si contiene comas, se escribe entre comillas dobles. |

La organización se obtiene del acceso autorizado del analista. El origen
se identifica al iniciar la importación. Una fila es duplicada si su
`external_id` ya se importó para esa organización y ese origen.

## Ejemplo de aceptación

Al importar `data/synthetic/feedback_sample.csv` por primera vez, se
esperan 2 filas importadas, 1 rechazada y 0 duplicadas. La fila 4
(contando el encabezado como fila 1) se rechaza porque `rating` es 6.

Al repetir la importación con la misma organización y el mismo origen,
se esperan 0 filas importadas, 1 rechazada y 2 duplicadas.
