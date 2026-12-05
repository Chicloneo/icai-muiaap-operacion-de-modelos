"""S9.4 — Tests de contrato y comportamiento escritos por el alumnado."""

import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from wine_api.dependencies import get_predictor
from wine_api.export_openapi import render_openapi
from wine_api.predictor import UnavailablePredictor

CONTRACT_PATH = Path(__file__).parents[1] / "contracts" / "openapi.json"


def test_prediction_returns_503_when_model_is_unavailable(
    client: TestClient, valid_payload: dict
) -> None:
    # TODO S9.4a: sin tocar el código de la API, haz que `get_predictor`
    # devuelva un UnavailablePredictor con `app.dependency_overrides` (llega
    # desde `client.app`). Comprueba status 503 y `error.code`. Limpia el
    # override al terminar para no contaminar otros tests.

    """Simula un modelo no disponible y exige 503 con `model_unavailable`.

    El override se limita a esta dependencia: no hace falta cambiar la app ni
    recurrir a variables de entorno para probar el caso.
    """
    app = client.app
    app.dependency_overrides[get_predictor] = UnavailablePredictor
    try:
        response = client.post("/v1/predictions", json=valid_payload)
    finally:
        # Si queda instalado, este override puede falsear cualquier prueba
        # posterior que reutilice la aplicación.
        app.dependency_overrides.pop(get_predictor, None)

    assert response.status_code == 503
    assert response.json()["error"]["code"] == "model_unavailable"


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("alcohol", 4.99),
        ("alcohol", 20.01),
        ("ph", 2.49),
        ("ph", 4.51),
        ("alcohol", None),
        ("alcohol", "mucho"),
    ],
)
def test_out_of_contract_values_are_rejected(
    client: TestClient, valid_payload: dict, field: str, value: object
) -> None:
    # TODO S9.4b: convierte este test en `@pytest.mark.parametrize` con al
    # menos cinco casos (justo por debajo y por encima de un rango, None, un
    # texto...). Para cada uno comprueba 422 y que `fields` señala exactamente
    # `features.<campo>`.

    """Rechaza al menos cinco valores inválidos y señala el campo exacto.

    Se prueban valores por debajo y por encima de los rangos, además de `None`
    y texto. El error debe señalar `features.<campo>` en cada caso.
    """
    valid_payload["features"][field] = value

    response = client.post("/v1/predictions", json=valid_payload)

    assert response.status_code == 422
    fields = [error["field"] for error in response.json()["error"]["fields"]]
    assert fields == [f"features.{field}"]


@pytest.mark.parametrize("alcohol", [5, 20])
def test_range_limits_are_inclusive(
    client: TestClient, valid_payload: dict, alcohol: int
) -> None:
    # TODO S9.4c: los límites del contrato son inclusivos. Demuéstralo con los
    # dos extremos de `alcohol` (5 y 20): ambos deben devolver 200.

    """Comprueba que alcohol=5 y alcohol=20 se aceptan con respuesta 200."""
    valid_payload["features"]["alcohol"] = alcohol

    response = client.post("/v1/predictions", json=valid_payload)

    assert response.status_code == 200


def test_openapi_matches_versioned_contract() -> None:
    # TODO S9.4d: genera `contracts/openapi.json` con
    # `uv run python -m wine_api.export_openapi` y versiónalo en Git. Después
    # compara el JSON de `render_openapi()` con el archivo: si alguien cambia el
    # contrato sin querer, este test lo detecta en la revisión.
    
    """Detecta cambios de OpenAPI que no se hayan reflejado en el contrato.

    El archivo `contracts/openapi.json` se genera desde el directorio del
    proyecto con `uv run python -m wine_api.export_openapi`. Si cambia, revisa
    el diff y conserva la nueva versión solo si el cambio de contrato es
    intencional.
    """
    committed_contract = json.loads(CONTRACT_PATH.read_text(encoding="utf-8"))

    # Comparar JSON parseado evita que un cambio de espacios marque una
    # diferencia como si hubiera cambiado el contrato.
    assert json.loads(render_openapi()) == committed_contract
