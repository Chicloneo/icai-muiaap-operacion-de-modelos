from dataclasses import asdict

from fastapi import APIRouter, Body
from datetime import UTC, datetime
from wine_api.dependencies import PredictorDep, RequestIdDep
from wine_api.schemas import (
    PredictionRequest,
    PredictionResponse,
    ErrorResponse,
    VALID_FEATURES_EXAMPLE,
    Prediction,
)
from typing import Annotated

OPENAPI_EXAMPLES = {
    "valid": {
        "summary": "Vino válido",
        "description": "Devuelve 200 con la predicción.",
        "value": {"features": VALID_FEATURES_EXAMPLE},
    },
    "wrong_type": {
        "summary": "Tipo incorrecto",
        "description": "alcohol debe ser numérico; devuelve 422.",
        "value": {"features": {**VALID_FEATURES_EXAMPLE, "alcohol": "mucho"}},
    },
    "out_of_range": {
        "summary": "Fuera de rango",
        "description": "El pH supera el máximo permitido; devuelve 422.",
        "value": {"features": {**VALID_FEATURES_EXAMPLE, "ph": 7.0}},
    },
}

# TODO S9.3a: mueve aquí `prefix="/v1/predictions"` y `tags=["predictions"]`.
# TODO S9.3c: declara a nivel de router `responses=` para 400, 422 y 503 con
# `{"model": ErrorResponse, "description": ...}`. Así el 422 deja de
# documentarse como `HTTPValidationError`, que ya no es lo que devolvemos.
router = APIRouter(
    prefix="/v1/predictions",
    tags=["predictions"],
    responses={
        400: {"model": ErrorResponse, "description": "Input inválido"},
        422: {
            "model": ErrorResponse,
            "description": "Sintaxis válida, pero sin sentido",
        },
        503: {"model": ErrorResponse, "description": "Servidor caído"},
    },
)


@router.post(
    "",
    summary="Crea una predicción",
    response_description="Devuelve una predicción",
    openapi_extra=VALID_FEATURES_EXAMPLE,
)
def create_prediction(
    payload: Annotated[PredictionRequest, Body(openapi_examples=OPENAPI_EXAMPLES)],
    predictor: PredictorDep,
    request_id: RequestIdDep,
) -> PredictionResponse:
    """Predice la calidad a partir de las variables del vino.

    El cuerpo requiere las once variables numéricas de `features`, dentro de
    los rangos descritos por el esquema. La respuesta incluye la predicción,
    la confianza redondeada a dos decimales, las versiones del modelo y
    `request_id` y `served_at`.
    """
    # TODO S9.3e: añade summary, response_description y un docstring útil para
    # quien consume la API (campos, rangos, decimales de confidence).
    # TODO S9.3f: ofrece en Swagger al menos tres ejemplos de cuerpo (uno válido
    # y dos inválidos). Investiga `Annotated[PredictionRequest, Body(...)]` con
    # `openapi_examples=`; usa VALID_FEATURES_EXAMPLE como base.
    output = predictor.predict(payload.features)
    # TODO S9.1e: este dict expone `raw_score` y la confianza sin redondear.
    # Declara `-> PredictionResponse` y construye el modelo; para pasar de la
    # dataclass ModelOutput a Prediction investiga `from_attributes=True`.
    return PredictionResponse(
        prediction=Prediction.model_validate(output, from_attributes=True),
        request_id=request_id,
        served_at=datetime.now(tz=UTC),
    )
