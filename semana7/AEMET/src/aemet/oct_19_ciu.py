import os
from pathlib import Path

import pandas as pd
import requests
from dotenv import load_dotenv
from pandas import DataFrame

# Carga las variables del archivo .env
load_dotenv()

# Obtiene la API key
api_key = os.getenv("AEMET_API_KEY")

SERVER = "https://opendata.aemet.es/opendata"

PARAMS = {"api_key": api_key}

ENDPOINT_CLIMATOLOGIAS_DIARIAS = (
    f"{SERVER}/api/valores/climatologicos/diarios/datos/"
    "fechaini/{fechaini}/fechafin/{fechafin}/estacion/{idema}"
)
# la api no recibe parámetros como query params, sino en la propia url

MAIN_DIR = Path(__file__).resolve().parent
# Raíz del proyecto: 'AEMET'
PROJECT_ROOT = MAIN_DIR.parent.parent
OUTPUT_PATH = PROJECT_ROOT / ".tmp" / "oct_19_ciu.csv"
# Crear '.tmp/' si no existe
OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)


def sacar_idema(inventario_estaciones: list) -> str:

    df_estaciones = pd.DataFrame(inventario_estaciones)
    fila_ciu = df_estaciones.loc[
        df_estaciones["nombre"] == "MADRID, CIUDAD UNIVERSITARIA"
    ]
    indicativo = list(fila_ciu["indicativo"])[0]
    idema = indicativo  # es lo mismo

    return idema


def obtener_idema():

    # como el request solo devuelve links, después hay que hacer otro request
    url_inventario = (
        requests.get(
            "https://opendata.aemet.es/opendata/api/valores/climatologicos/inventarioestaciones/todasestaciones",
            params=PARAMS,
        )
        .json()
        .get("datos")
    )

    # devuelve una lista de las estaciones
    inventario_estaciones = requests.get(
        url=url_inventario,
        # params=PARAMS
    ).json()

    idema = sacar_idema(inventario_estaciones=inventario_estaciones)

    return idema


def clima_ciu_octubre(path_params: dict) -> DataFrame:

    # creamos la clave "idema"
    path_params["idema"] = obtener_idema()

    url_ciu = ENDPOINT_CLIMATOLOGIAS_DIARIAS.format(**path_params)

    # no devuelve los datos como tal, sino un link.
    # al igual que en obtener_idema(), hay que realizar otro request
    link_datos = requests.get(url=url_ciu, params=PARAMS).json().get("datos")
    # este no necesita params
    datos_octubre_ciu = requests.get(url=link_datos).json()

    df_ciu_octubre = DataFrame(datos_octubre_ciu)

    return df_ciu_octubre


def main():

    path_params = {
        "fechaini": "2019-10-01T00:00:00UTC",
        "fechafin": "2019-10-31T23:59:59UTC",
    }

    df = clima_ciu_octubre(path_params=path_params)

    df.to_csv(OUTPUT_PATH, index=False)

    print(f"Datos en {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
