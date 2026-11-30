# Ejercicio 01 — Microejercicios de la clase 1

Cuatro microejercicios de 5 minutos, uno al final de cada bloque de teoría. Se
hacen sobre las demos de [`examples/`](../../../examples/README.md) y no
requieren escribir una API nueva.

Prepara el entorno una vez, desde `semana9/modules/09-api-professional`:

```bash
uv sync --locked
```

## M1 — Serialización (bloque 1)

Arranca `uv run fastapi dev examples/serialization_demo.py` y compara
`/v1/scores/leaky` con `/v1/scores/public`.

1. Anota qué campos aparecen en la primera respuesta y no en la segunda.



|  | `/v1/scores/leaky` | `/v1/scores/public` |
| :--- | :--- | :--- |
| `confidence` | Precisión de 7 decimales | Precisión de 2 decimales |
| `raw_score` | Aparece| No Aparece |
| `threshold_config` | Aparece| No Aparece |


2. Explica en una frase por qué `/v1/scores/filtered` tampoco los devuelve,
   aunque la función devuelve un `dict` con todos ellos.

   Por que en la app, la clase `PublicScore(BaseModel)` está declarada con estos 4 campos: band, confidence, served_at, note.

   Además, `response_model=PublicScore` hace que FastAPI valide y serialice la respuesta según ese modelo, descartando los campos que no declara

3. En `/docs`, abre el esquema `PublicScore`: ¿aparece `is_reliable`?

   Sí, es un parámetro obligatorio True/False.

**Comprobación:** tu respuesta a la pregunta 2 menciona `response_model` y
qué hace con los campos que no declara.

## M2 — Errores (bloque 2)

Arranca `uv run fastapi dev examples/errors_demo.py` y envía, desde `/docs` o
con `curl`, tres peticiones a `POST /v1/scores`:

- `{"age": 30, "income": 1000}`
```bash
curl -X POST -d '{"age": 30, "income": 1000}' -H "Content-Type: application/json" http://127.0.0.1:8000/v1/scores

{"score":0.01}%                                                     
```
Ha devuelto un 200 (lo vemos en la terminal donde iniciamos `uv run fastapi dev examples/errors_demo.py`) y da el score correctamente.

- `{"age": "treinta", "income": 1000}`
```bash
curl -X POST -d '{"age": "treinta", "income": 1000}' -H "Content-Type: application/json" http://127.0.0.1:8000/v1/scores

{"error":{"code":"validation_error","message":"Invalid input","fields":[{"field":"age","message":"Input should be a valid integer, unable to parse string as an integer"}]}}%    
```
La API nos dice que `age` debe ser un entero.

- `{"age": 30}`
```bash
curl -X POST -d '{"age": 30}' -H "Content-Type: application/json" http://127.0.0.1:8000/v1/scores
{"error":{"code":"validation_error","message":"Invalid input","fields":[{"field":"income","message":"Field required"}]}}% 
```
La API dice que nos falta el campo `income`.

Después llama a `GET /v1/nada` y a `GET /v1/boom`.

1. Rellena una tabla con status, `error.code` y `error.fields` de cada caso.

| Caso | Status | `error.code` | `error.fields` |
| --- | ---: | --- | --- |
| POST válido | 200 | — | — |
| `age: "treinta"` | 422 | `validation_error` | `age`: debe ser un entero |
| Falta `income` | 422 | `validation_error` | `income`: campo obligatorio |
| `GET /v1/nada` | 404 | `not_found` | — |
| `GET /v1/boom` | 500 | `internal_error` | — |

`GET /v1/nada` devuelve un 404 porque no es un endpoint válido.

`GET /v1/boom` raisea un `RuntimeError`. 

2. ¿Qué devolvería FastAPI en el segundo caso si borraras `handle_validation`?
   Pruébalo comentando el decorador y restáuralo después.

   En ambos casos devuelve un error 422.
   No obstante, si no lo comentamos devuelve:
```
{"error":{"code":"validation_error","message":"Invalid input","fields":[{"field":"age","message":"Input should be a valid integer, unable to parse string as an integer"}]}}%   
```

   Mientras que si lo comentamos devuelve
```
{"detail":[{"type":"int_parsing","loc":["body","age"],"msg":"Input should be a valid integer, unable to parse string as an integer","input":"treinta"}]}%                       
```

   Es más limpia y clara la primera opción (sin comentarlo).

**Comprobación:** las cinco respuestas de error tienen la clave `error` en la
raíz y ninguna contiene el texto `TU_SECRETO`.

## M3 — OpenAPI (bloque 3)

Arranca `uv run fastapi dev examples/openapi_demo.py`.

1. Localiza en `/openapi.json` dónde terminan `summary`, el docstring y
   `responses` de `create_score`.
2. Ejecuta el ejemplo `minor` desde Swagger con «Try it out».
3. Añade un tercer ejemplo `no_income` sin el campo `income` y comprueba que
   aparece en el desplegable.

![](no_income.png)

![](no_income2.png)

**Comprobación:** `uv run pytest -q` sigue en verde y el desplegable muestra
tres ejemplos. Deshaz el cambio al terminar o adapta el test que cuenta los
ejemplos.

## M4 — Tests (bloque 4)

Abre [`tests/test_examples.py`](../../../tests/test_examples.py).

1. Ejecuta `uv run pytest -q` y localiza el test que usa `dependency_overrides`.

   Los tests son `test_validation_error_uses_the_envelope` y `test_unknown_route_uses_the_envelope`.
2. Elimina temporalmente `raise_server_exceptions=False` del fixture
   `errors_client` y vuelve a ejecutar. Explica qué cambia.

   Falla el test `test_unexpected_error_hides_secrets`.

3. Escribe un test nuevo que compruebe que `income: 0` devuelve `422` con
   `fields[0].field == "income"`.

```python
def test_zero_income_is_rejected(errors_client: TestClient) -> None:
    response = errors_client.post("/v1/scores", json={"age": 30, "income": 0})

    assert response.status_code == 422
    assert response.json()["error"]["fields"][0]["field"] == "income"
```

**Comprobación:** la suite vuelve a estar en verde con tu test incluido.

`10 passed in 0.16s`

La [solución comentada](../solution/README.md) se comparte al final de la clase.
