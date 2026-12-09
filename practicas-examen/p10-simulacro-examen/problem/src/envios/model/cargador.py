"""Carga del modelo: un joblib con el payload {"modelo", "variables", "version"} (B3)."""

from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any

import joblib

from envios.config import RUTA_MODELO
from envios.data.features import VARIABLES

CLAVES_PAYLOAD = {"modelo", "variables", "version"}


class ModeloIncompatible(ValueError):
    """El fichero existe pero no corresponde con el codigo actual (HECHO)."""


@dataclass(frozen=True)
class ModeloCargado:
    """Modelo listo para predecir (HECHO)."""

    modelo: Any
    version: str


@lru_cache(maxsize=1)  # Para que el modelo solo se cargue una vez. Se guarda en caché.
# Maxsize=1 par que el array de caché tenga tamaño 1.
# Si quieres cargar dos modelos, se debería hacer dentro de una misma función con maxsize=2
# y hacer un return de dos modelos
# Esta caché se define para esta función en concreto
def cargar_modelo(ruta: Path = RUTA_MODELO) -> ModeloCargado:
    """Carga el payload una sola vez y comprueba que es compatible."""
    # TODO B3:
    #   - el modelo se carga una sola vez y se reutiliza;
    #   - si el fichero no existe: FileNotFoundError que diga como generarlo
    #     ("uv run entrenar");
    #   - si el payload no es un dict con CLAVES_PAYLOAD, o sus variables no son
    #     exactamente VARIABLES: ModeloIncompatible;
    #   - devuelve ModeloCargado(modelo=..., version=...).

    # También vale hacer esto con un try/except

    if not ruta.exists():
        raise FileNotFoundError(
            "El modelo aún no existe."
            + "Para generarlo, ejecutar en terminal"
            + "\n uv run entrenar"
        )

    modelo = joblib.load(ruta)

    if not isinstance(modelo, dict):
        raise ModeloIncompatible("Modelo incompatible")

    if CLAVES_PAYLOAD != set(modelo.keys()):
        raise ModeloIncompatible("Modelo incompatible")

    # print("/"*300, modelo)

    if modelo["variables"] != VARIABLES:
        raise ModeloIncompatible("Modelo incompatible")

    # print(modelo["variables"])
    # print(VARIABLES)

    # print(list(modelo))
    # print(list(CLAVES_PAYLOAD))

    return ModeloCargado(modelo=modelo["modelo"], version=modelo["version"])
