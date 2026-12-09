# S10.7 — Informe de carga

> **TODO S10.7c:** ejecuta Locust con `--csv reports/s10`, versiona los CSV
> generados y completa las tablas y el análisis de este archivo.

Plantilla del informe. Rellénala con **tus** resultados: dependen de la máquina,
del número de workers y de la configuración de `.env`. No copies cifras de otra
persona ni de la solución, que no incluye resultados.

## Cómo se ha medido

| Dato | Valor |
| --- | --- |
| Comando de la API | `uv run fastapi dev` |
| Comando de Locust | `LOCUST_API_KEY='clave-de-ejemplo' uv run --group load locust -f locustfile.py --headless -u 20 -r 5 -t 1m --host http://127.0.0.1:8000 --csv reports/s10` |
| Cliente usado | `front` (scope `predict`) |
| `rate_limit_per_minute` del cliente | 60 |
| Máquina | macOS |

Archivos generados por Locust que se deben versionar junto a este informe:
`s10_stats.csv`, `s10_failures.csv`, `s10_stats_history.csv` y
`s10_exceptions.csv`.

Sustituye `clave-de-ejemplo` por la misma API key configurada para la API en
tu entorno local; no uses ni publiques una clave real en este informe.

## Resultados

Copia los valores de la fila `POST /v1/predictions` y de `Aggregated` de
`s10_stats.csv`.

| Endpoint | Peticiones | RPS | p50 (ms) | p95 (ms) | Fallos | % 429 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `POST /v1/predictions` | 750 | 12.68 | 5 | 10 | 697 | 92.9 % |
| `peticion_invalida` (POST con payload inválido) | 98 | 1.66 | 5 | 11 | 91 | 92.9 % |
| `GET /health` | 89 | 1.50 | 4 | 8 | 0 | — |
| Aggregated | 937 | 15.84 | 5 | 10 | 788 | 84.1 % |

`% 429` = fallos `429` de `s10_failures.csv` / peticiones de
`POST /v1/predictions` × 100.

## Análisis (5–10 líneas)

- ¿Cuántas predicciones por minuto deja pasar el límite y cuántas ha pedido Locust? ¿Cuadra el `% 429` con esa cuenta?

  Locust envió 750 peticiones válidas y 98 inválidas. De las peticiones que pasaron el límite, 53 acabaron en predicción y 7 devolvieron `422`; las otras 788 recibieron `429`. En la fila válida, eso supone 697 de 750, es decir, un 92,9 %.

- ¿Qué latencia (p50, p95) tiene `GET /health`, que no pasa por autenticación ni rate limit, frente a `POST /v1/predictions`?

  `/health` registró 4 ms de p50 y 8 ms de p95; predicciones, 5 y 10 ms.

- ¿Qué cambiaría con dos workers (`fastapi run --workers 2`) y un contador en memoria por proceso?

  Cada worker llevaría su propio contador, así que las peticiones podrían repartirse entre cuotas independientes. Para aplicar una cuota común haría falta compartir el contador entre procesos.

- Si quisieras medir la capacidad del servicio y no la política de cuotas, ¿qué cliente y qué límite usarías?

  Usaría un cliente de pruebas con scope `predict` y subiría su límite lo suficiente para que el rate limit no interfiera con la medición.
