"""
Parte 3: Carga
================
Carga los CSV generados por transformacion.py hacia las tablas del
modelo estrella en Supabase (PostgreSQL), usando SQLAlchemy.

IMPORTANTE: antes de correr este script, ejecuta sql/01_crear_modelo.sql
en el SQL Editor de Supabase (o vía psql) para crear las tablas.

Configura la conexión con variables de entorno o un archivo .env en la
raíz del proyecto (recomendado, no hardcodees credenciales en el código):

    # PowerShell
    $env:SUPABASE_DB_URL="postgresql://usuario:password@host:5432/postgres"

    # Archivo .env
    SUPABASE_DB_URL=postgresql://usuario:password@host:5432/postgres
"""

import os
import logging
import pandas as pd
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse
from sqlalchemy import create_engine, text

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
log = logging.getLogger("carga")

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

# Orden importa: primero dimensiones (padres), luego hechos (hijo con FKs)
TABLAS_EN_ORDEN = [
    ("dim_tiempo.csv", "dim_tiempo"),
    ("dim_departamento.csv", "dim_departamento"),
    ("dim_municipio.csv", "dim_municipio"),
    ("dim_zona.csv", "dim_zona"),
    ("dim_sexo.csv", "dim_sexo"),
    ("hechos_delitos.csv", "hechos_delitos"),
]


def cargar_variables_entorno() -> None:
    env_path = Path(__file__).resolve().parent.parent / ".env"
    if not env_path.exists():
        return

    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue

        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def normalizar_db_url(db_url: str) -> str:
    if not db_url.startswith("postgresql://"):
        raise ValueError("SUPABASE_DB_URL debe empezar con postgresql://")

    parsed = urlparse(db_url)
    query = dict(parse_qsl(parsed.query, keep_blank_values=True))
    if "sslmode" not in query:
        query["sslmode"] = "require"

    if parsed.hostname and "supabase.com" in parsed.hostname and parsed.port in {5432, 6543}:
        if parsed.port == 5432 and "pooler" not in parsed.hostname:
            query.setdefault("sslmode", "require")

    return urlunparse(parsed._replace(query=urlencode(query)))


def obtener_engine():
    cargar_variables_entorno()
    db_url = os.environ.get("SUPABASE_DB_URL")
    if not db_url:
        raise EnvironmentError(
            "Define la variable de entorno SUPABASE_DB_URL o crea un archivo .env "
            "en la raíz del proyecto con SUPABASE_DB_URL=..."
        )

    log.info("Usando SUPABASE_DB_URL desde %s", "archivo .env" if Path(__file__).resolve().parent.parent.joinpath(".env").exists() else "variable de entorno")

    if "usuario:password@host" in db_url or "host:5432/postgres" in db_url:
        raise RuntimeError(
            "Todavía estás usando el valor de ejemplo de SUPABASE_DB_URL. Sustitúyelo por la cadena real de tu proyecto Supabase."
        )

    db_url = normalizar_db_url(db_url)

    try:
        parsed = urlparse(db_url)
        sanitized = parsed._replace(netloc="***:***@" + parsed.hostname + (f":{parsed.port}" if parsed.port else ""))
        log.info("Usando URL=%s", urlunparse(sanitized))
        log.info("Intentando conectar a host=%s usuario=%s", parsed.hostname, parsed.username)
        engine = create_engine(db_url)
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return engine
    except Exception as exc:
        raise RuntimeError(
            f"No se pudo autenticar con Supabase. Verifica el usuario, password y la cadena de conexión. Detalle: {exc}"
        ) from exc


def limpiar_tablas(engine):
    tablas = [
        "hechos_delitos",
        "dim_tiempo",
        "dim_departamento",
        "dim_municipio",
        "dim_zona",
        "dim_sexo",
    ]
    for tabla in tablas:
        with engine.begin() as conn:
            conn.execute(text(f"TRUNCATE TABLE {tabla} RESTART IDENTITY CASCADE"))


def cargar_tabla(engine, archivo_csv: str, nombre_tabla: str):
    ruta = DATA_DIR / archivo_csv
    if not ruta.exists():
        raise FileNotFoundError(f"No se encontró {ruta}. Corre primero transformacion.py")

    df = pd.read_csv(ruta)

    # hechos_delitos.id_hecho es SERIAL en la BD, no lo insertamos manualmente
    if nombre_tabla == "hechos_delitos" and "id_hecho" in df.columns:
        df = df.drop(columns=["id_hecho"])

    df.to_sql(nombre_tabla, engine, if_exists="append", index=False, method="multi", chunksize=5000)
    log.info(f"Cargados {len(df):,} registros en '{nombre_tabla}'")


def main():
    try:
        engine = obtener_engine()
        limpiar_tablas(engine)
        for archivo, tabla in TABLAS_EN_ORDEN:
            cargar_tabla(engine, archivo, tabla)
        log.info("Carga completa.")
    except Exception as exc:
        log.error("Error durante la carga: %s", exc)
        raise SystemExit(1) from exc


if __name__ == "__main__":
    main()