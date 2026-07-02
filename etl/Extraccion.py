"""
Parte 1 - Actividad 1: Extracción
==================================
Consume el dataset "DELITOS SEXUALES" del portal Datos Abiertos Colombia
(Socrata) usando Pandas/Requests.

Dataset: https://www.datos.gov.co/Seguridad-y-Defensa/DELITOS-SEXUALES/bz43-8ahq
API (Socrata resource): https://www.datos.gov.co/resource/bz43-8ahq.json

La API de Socrata pagina los resultados (por defecto máx. 1000 filas por
llamada), así que descargamos en bloques con $limit/$offset hasta agotar
el dataset.
"""

import requests
import pandas as pd
import time
import logging
from pathlib import Path

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)
log = logging.getLogger("extraccion")

DATASET_ID = "bz43-8ahq"
BASE_URL = f"https://www.datos.gov.co/resource/{DATASET_ID}.json"
PAGE_SIZE = 50000  # Socrata permite subir el límite bastante alto
OUTPUT_DIR = Path(__file__).resolve().parent.parent / "data"
OUTPUT_RAW = OUTPUT_DIR / "delitos_sexuales_raw.csv"


def descargar_dataset(base_url: str = BASE_URL, page_size: int = PAGE_SIZE,
                       app_token: str | None = None) -> pd.DataFrame:
    """
    Descarga el dataset completo paginando con $limit/$offset.

    Parameters
    ----------
    app_token : str, opcional
        Token de la API de Socrata (recomendado para evitar throttling).
        Se puede solicitar gratis en https://www.datos.gov.co -> API Docs.

    Returns
    -------
    pd.DataFrame con todos los registros descargados.
    """
    headers = {"X-App-Token": app_token} if app_token else {}
    frames = []
    offset = 0

    while True:
        params = {
            "$limit": page_size,
            "$offset": offset,
            "$order": ":id",  # orden estable entre páginas
        }
        log.info(f"Descargando registros {offset} a {offset + page_size}...")
        resp = requests.get(base_url, params=params, headers=headers, timeout=60)
        resp.raise_for_status()
        batch = resp.json()

        if not batch:
            break  # ya no hay más páginas

        frames.append(pd.DataFrame(batch))
        offset += page_size

        if len(batch) < page_size:
            break  # última página parcial

        time.sleep(0.2)  # cortesía con la API pública

    if not frames:
        raise RuntimeError("No se descargó ningún registro. Revisa el dataset ID o la conexión.")

    df = pd.concat(frames, ignore_index=True)
    return df


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    df = descargar_dataset()

    log.info(f"Registros descargados: {len(df):,}")
    log.info(f"Columnas encontradas: {list(df.columns)}")

    df.to_csv(OUTPUT_RAW, index=False)
    log.info(f"Guardado en: {OUTPUT_RAW}")

    print("\n=== RESUMEN DE EXTRACCIÓN ===")
    print(f"Total de registros: {len(df):,}")
    print(f"Total de columnas : {df.shape[1]}")
    print(f"Archivo generado  : {OUTPUT_RAW}")

    return df


if __name__ == "__main__":
    main()