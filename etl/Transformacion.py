"""
Parte 2: Transformación
=========================
- Extrae año, mes, trimestre, semana, nombre del mes, día de la semana.
- Limpieza: elimina duplicados, fechas inválidas, municipios/departamentos vacíos.
- Normalización: crea DataFrames independientes por dimensión (Tiempo,
  Departamento, Municipio, Zona, Sexo), cada uno con registros únicos.
- Genera surrogate keys (enteros autoincrementales) para cada dimensión.

Detección de columnas
----------------------
Como los nombres exactos de columnas que devuelve la API de Socrata pueden
variar (mayúsculas, guiones bajos, prefijos), este script las detecta por
palabra clave en vez de asumir un nombre fijo. Si la detección falla para
alguna columna, revisa `COLUMNAS_DETECTADAS` que se imprime al inicio y
ajusta el diccionario `PISTAS` manualmente.
"""

import re
import unicodedata
import pandas as pd
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
INPUT_RAW = DATA_DIR / "delitos_sexuales_raw.csv"

MESES_ES = {
    1: "Enero", 2: "Febrero", 3: "Marzo", 4: "Abril", 5: "Mayo", 6: "Junio",
    7: "Julio", 8: "Agosto", 9: "Septiembre", 10: "Octubre", 11: "Noviembre", 12: "Diciembre",
}
DIAS_ES = {
    0: "Lunes", 1: "Martes", 2: "Miércoles", 3: "Jueves",
    4: "Viernes", 5: "Sábado", 6: "Domingo",
}

# Palabras clave para detectar cada columna relevante del dataset origen
PISTAS = {
    "fecha": ["fecha"],
    "cod_departamento": ["cod", "depart"],  # cod_departamento / codigo_departamento
    "departamento": ["departamento"],
    "cod_municipio": ["cod", "municipio"],
    "municipio": ["municipio"],
    "zona": ["zona"],
    "sexo": ["sexo", "genero"],
    "cantidad": ["cantidad"],
}


def _normalizar_texto(s: str) -> str:
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode()
    return s.strip().upper()


def detectar_columnas(df: pd.DataFrame) -> dict:
    """Empareja columnas reales del DataFrame con los campos que necesitamos."""
    cols_lower = {c: c.lower() for c in df.columns}
    detectadas = {}

    # fecha
    for real, low in cols_lower.items():
        if "fecha" in low:
            detectadas["fecha"] = real
            break

    # departamento (nombre) vs codigo departamento
    for real, low in cols_lower.items():
        if "departamento" in low and ("cod" in low or "id" in low):
            detectadas["cod_departamento"] = real
        elif "departamento" in low:
            detectadas.setdefault("departamento", real)

    # municipio (nombre) vs codigo municipio
    for real, low in cols_lower.items():
        if "municipio" in low and ("cod" in low or "id" in low or "dane" in low):
            detectadas["cod_municipio"] = real
        elif "municipio" in low:
            detectadas.setdefault("municipio", real)

    # zona
    for real, low in cols_lower.items():
        if "zona" in low:
            detectadas["zona"] = real
            break

    # sexo
    for real, low in cols_lower.items():
        if "sexo" in low or "genero" in low:
            detectadas["sexo"] = real
            break

    # cantidad
    for real, low in cols_lower.items():
        if "cantidad" in low:
            detectadas["cantidad"] = real
            break

    print("\n=== COLUMNAS DETECTADAS ===")
    for k, v in detectadas.items():
        print(f"  {k:20s} -> {v}")
    faltantes = {"fecha", "departamento", "municipio", "zona", "sexo", "cantidad"} - detectadas.keys()
    if faltantes:
        print(f"\n⚠️  No se detectaron automáticamente: {faltantes}")
        print("    Ajusta el diccionario PISTAS o mapea manualmente antes de continuar.")

    return detectadas


def limpiar(df: pd.DataFrame, cols: dict) -> pd.DataFrame:
    df = df.copy()
    n_inicial = len(df)

    # 1. Duplicados exactos
    df = df.drop_duplicates()

    # 2. Fechas inválidas
    df["_fecha_dt"] = pd.to_datetime(df[cols["fecha"]], errors="coerce")
    df = df[df["_fecha_dt"].notna()]

    # 3. Departamento / municipio vacíos
    for campo in ["departamento", "municipio"]:
        col = cols.get(campo)
        if col:
            df = df[df[col].notna()]
            df = df[df[col].astype(str).str.strip() != ""]

    n_final = len(df)
    print(f"\n=== LIMPIEZA ===")
    print(f"Registros iniciales : {n_inicial:,}")
    print(f"Registros eliminados: {n_inicial - n_final:,}")
    print(f"Registros finales   : {n_final:,}")

    return df


def enriquecer_fechas(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    f = df["_fecha_dt"]
    df["anio"] = f.dt.year
    df["mes"] = f.dt.month
    df["nombre_mes"] = df["mes"].map(MESES_ES)
    df["trimestre"] = f.dt.quarter
    df["semana"] = f.dt.isocalendar().week.astype(int)
    df["dia"] = f.dt.day
    df["dia_semana"] = f.dt.dayofweek.map(DIAS_ES)
    return df


def construir_dim_tiempo(df: pd.DataFrame) -> pd.DataFrame:
    cols = ["_fecha_dt", "anio", "trimestre", "mes", "nombre_mes", "semana", "dia", "dia_semana"]
    dim = df[cols].drop_duplicates().reset_index(drop=True)
    dim = dim.rename(columns={"_fecha_dt": "fecha"})
    dim.insert(0, "id_tiempo", range(1, len(dim) + 1))
    return dim


def construir_dim_departamento(df: pd.DataFrame, cols: dict) -> pd.DataFrame:
    col_nombre = cols["departamento"]
    col_codigo = cols.get("cod_departamento")
    if col_codigo:
        dim = df[[col_codigo, col_nombre]].drop_duplicates().reset_index(drop=True)
        dim.columns = ["codigo_departamento", "nombre_departamento"]
    else:
        dim = df[[col_nombre]].drop_duplicates().reset_index(drop=True)
        dim.columns = ["nombre_departamento"]
    dim.insert(0, "id_departamento", range(1, len(dim) + 1))
    return dim


def construir_dim_municipio(df: pd.DataFrame, cols: dict, dim_departamento: pd.DataFrame) -> pd.DataFrame:
    col_nombre = cols["municipio"]
    col_codigo = cols.get("cod_municipio")
    col_depto_nombre = cols["departamento"]

    campos = [col_nombre, col_depto_nombre] + ([col_codigo] if col_codigo else [])
    dim = df[campos].drop_duplicates().reset_index(drop=True)

    rename_map = {col_nombre: "nombre_municipio", col_depto_nombre: "nombre_departamento"}
    if col_codigo:
        rename_map[col_codigo] = "codigo_municipio"
    dim = dim.rename(columns=rename_map)

    # Enlazar con id_departamento
    dim = dim.merge(
        dim_departamento[["id_departamento", "nombre_departamento"]],
        on="nombre_departamento", how="left",
    )
    dim = dim.drop(columns=["nombre_departamento"])
    dim.insert(0, "id_municipio", range(1, len(dim) + 1))

    cols_finales = ["id_municipio"] + (["codigo_municipio"] if col_codigo else []) + ["nombre_municipio", "id_departamento"]
    return dim[cols_finales]


def construir_dim_zona(df: pd.DataFrame, cols: dict) -> pd.DataFrame:
    dim = df[[cols["zona"]]].drop_duplicates().reset_index(drop=True)
    dim.columns = ["zona"]
    dim.insert(0, "id_zona", range(1, len(dim) + 1))
    return dim


def construir_dim_sexo(df: pd.DataFrame, cols: dict) -> pd.DataFrame:
    dim = df[[cols["sexo"]]].drop_duplicates().reset_index(drop=True)
    dim.columns = ["sexo"]
    dim.insert(0, "id_sexo", range(1, len(dim) + 1))
    return dim


def construir_hechos(df: pd.DataFrame, cols: dict, dim_tiempo, dim_departamento,
                      dim_municipio, dim_zona, dim_sexo) -> pd.DataFrame:
    hechos = df.copy()

    hechos = hechos.merge(
        dim_tiempo[["id_tiempo", "fecha"]], left_on="_fecha_dt", right_on="fecha", how="left"
    )
    hechos = hechos.merge(
        dim_departamento[["id_departamento", "nombre_departamento"]],
        left_on=cols["departamento"], right_on="nombre_departamento", how="left",
    )
    hechos = hechos.merge(
        dim_municipio[["id_municipio", "nombre_municipio", "id_departamento"]],
        left_on=[cols["municipio"], "id_departamento"],
        right_on=["nombre_municipio", "id_departamento"], how="left",
    )
    hechos = hechos.merge(
        dim_zona, left_on=cols["zona"], right_on="zona", how="left"
    )
    hechos = hechos.merge(
        dim_sexo, left_on=cols["sexo"], right_on="sexo", how="left"
    )

    hechos["cantidad"] = pd.to_numeric(hechos[cols["cantidad"]], errors="coerce").fillna(0).astype(int)

    tabla_hechos = hechos[["id_tiempo", "id_departamento", "id_municipio", "id_zona", "id_sexo", "cantidad"]].reset_index(drop=True)
    tabla_hechos.insert(0, "id_hecho", range(1, len(tabla_hechos) + 1))

    return tabla_hechos


def main():
    if not INPUT_RAW.exists():
        raise FileNotFoundError(f"No se encontró {INPUT_RAW}. Corre primero extraccion.py")

    df = pd.read_csv(INPUT_RAW)
    cols = detectar_columnas(df)

    df = limpiar(df, cols)
    df = enriquecer_fechas(df)

    dim_tiempo = construir_dim_tiempo(df)
    dim_departamento = construir_dim_departamento(df, cols)
    dim_municipio = construir_dim_municipio(df, cols, dim_departamento)
    dim_zona = construir_dim_zona(df, cols)
    dim_sexo = construir_dim_sexo(df, cols)
    hechos = construir_hechos(df, cols, dim_tiempo, dim_departamento, dim_municipio, dim_zona, dim_sexo)

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    dim_tiempo.to_csv(DATA_DIR / "dim_tiempo.csv", index=False)
    dim_departamento.to_csv(DATA_DIR / "dim_departamento.csv", index=False)
    dim_municipio.to_csv(DATA_DIR / "dim_municipio.csv", index=False)
    dim_zona.to_csv(DATA_DIR / "dim_zona.csv", index=False)
    dim_sexo.to_csv(DATA_DIR / "dim_sexo.csv", index=False)
    hechos.to_csv(DATA_DIR / "hechos_delitos.csv", index=False)

    print("\n=== RESUMEN DE TRANSFORMACIÓN ===")
    print(f"dim_tiempo        : {len(dim_tiempo):,} filas")
    print(f"dim_departamento  : {len(dim_departamento):,} filas")
    print(f"dim_municipio     : {len(dim_municipio):,} filas")
    print(f"dim_zona          : {len(dim_zona):,} filas")
    print(f"dim_sexo          : {len(dim_sexo):,} filas")
    print(f"hechos_delitos    : {len(hechos):,} filas")
    print(f"\nArchivos guardados en: {DATA_DIR}")


if __name__ == "__main__":
    main()