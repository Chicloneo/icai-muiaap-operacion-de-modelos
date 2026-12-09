from fastapi import APIRouter, Depends  # noqa: F401 - pista para S10.3d

from wine_api.dependencies import RequestIdDep, SettingsDep  # noqa: F401
from wine_api.rate_limit import RateLimiterDep  # noqa: F401 - pista para S10.3d
from wine_api.schemas import ClientUsage, ErrorResponse, UsageResponse  # noqa: F401
from wine_api.security import require_scope

# TODO S10.3d: protege este router con el scope `admin` (a nivel de
# `APIRouter`, como en predicciones) y crea `GET /v1/admin/usage`:
# - devuelve `UsageResponse` (tipo de retorno, no `dict`) con un `ClientUsage`
#   por cliente configurado, ordenados por nombre: nombre, peticiones en la
#   ventana actual (`limiter.usage(...)`) y límite por minuto;
# - nunca incluyas la clave: ¿qué campo de `ClientConfig` NO debe salir?
# - añade `summary`, `response_description` y un docstring para /docs (los
#   tests de S9.3 lo exigen a toda operación).
# Comprobación: uv run pytest -q tests/test_s10_3_authorization.py
# TODO S10.6a: documenta también aquí los 401 y 403 con `ErrorResponse`.
router = APIRouter(
    prefix="/v1/admin",
    tags=["admin"],
    # require scope devuelve una función en función del scope, en este caso "admin"
    dependencies=[Depends(require_scope("admin"))],
    responses={
        401: {
            "model": ErrorResponse,
            "description": "Error de autenticación (al identificarse).",
        },
        403: {"model": ErrorResponse, "description": "Permiso denegado"},
    },
)


@router.get(
    "/usage",
    summary="Obtener estadísticas del uso de la API de los clientes",
    response_description="La respuesta es de tipo UsageResponse",
)
def get_admin_usage(
    settings: SettingsDep, request_id: RequestIdDep, rate: RateLimiterDep
) -> UsageResponse:
    """Devuelve el uso actual y el límite por minuto de cada cliente.

    Los resultados se ordenan por nombre y no incluyen las API keys.
    """
    usages = []

    for name, config in sorted(settings.clients.items()):
        cliente = ClientUsage(
            client=name,
            requests_in_window=rate.usage(name),
            limit=config.rate_limit_per_minute,
        )
        usages.append(cliente)

    return UsageResponse(clients=usages, request_id=request_id)
