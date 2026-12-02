from dataclasses import asdict

from fastapi import APIRouter

from wine_api.dependencies import PredictorDep, RequestIdDep
from wine_api.schemas import PredictionRequest, PredictionResponse, ErrorResponse

# TODO S9.3a: mueve aquí `prefix="/v1/predictions"` y `tags=["predictions"]`.
# TODO S9.3c: declara a nivel de router `responses=` para 400, 422 y 503 con
# `{"model": ErrorResponse, "description": ...}`. Así el 422 deja de
# documentarse como `HTTPValidationError`, que ya no es lo que devolvemos.
router = APIRouter(prefix="/v1/predictions", tags=["predictions"],
                   responses={400: {"model": ErrorResponse, "description": "Input inválido"},
                              422: {"model": ErrorResponse, "description": "Sintaxis válida, pero sin sentido"},
                              503: {"model": ErrorResponse, "description": "Servidor caído"}})


@router.post("", summary="Crea una predicción", response_description="Devuelve una predicción",
             )
def create_prediction(
    payload: PredictionRequest,
    predictor: PredictorDep,
    request_id: RequestIdDep,
) -> PredictionResponse:
    """La confianza se devuelve con dos decimales"""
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
        **{"prediction": asdict(output), "request_id": request_id}
    )
