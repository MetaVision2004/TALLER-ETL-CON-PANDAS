"""
Parte 1 - Actividad 2: Exploración
====================================
Explora la estructura del DataFrame descargado por extraccion.py:
columnas, tipos de datos, nulos, duplicados y estadísticas descriptivas.
"""

import pandas as pd
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
INPUT_RAW = DATA_DIR / "delitos_sexuales_raw.csv"


def explorar(df: pd.DataFrame) -> None:
    print("\n=== 1. COLUMNAS Y TIPOS DE DATOS ===")
    print(df.dtypes)

    print("\n=== 2. DIMENSIONES ===")
    print(f"Filas: {df.shape[0]:,} | Columnas: {df.shape[1]}")

    print("\n=== 3. PRIMEROS REGISTROS ===")
    print(df.head())

    print("\n=== 4. REGISTROS NULOS POR COLUMNA ===")
    nulos = df.isnull().sum()
    porcentaje = (nulos / len(df) * 100).round(2)
    resumen_nulos = pd.DataFrame({"nulos": nulos, "porcentaje_%": porcentaje})
    print(resumen_nulos[resumen_nulos["nulos"] > 0].sort_values("nulos", ascending=False))
    if nulos.sum() == 0:
        print("No se encontraron valores nulos.")

    print("\n=== 5. REGISTROS DUPLICADOS ===")
    duplicados = df.duplicated().sum()
    print(f"Filas totalmente duplicadas: {duplicados:,} ({duplicados / len(df) * 100:.2f}%)")

    print("\n=== 6. ESTADÍSTICAS DESCRIPTIVAS (numéricas) ===")
    print(df.describe(include="number"))

    print("\n=== 7. ESTADÍSTICAS DESCRIPTIVAS (categóricas) ===")
    print(df.describe(include="object"))

    print("\n=== 8. VALORES ÚNICOS POR COLUMNA CLAVE (si existen) ===")
    for col in df.columns:
        col_lower = col.lower()
        if any(k in col_lower for k in ["departamento", "municipio", "zona", "sexo"]):
            print(f"\n-- {col} --")
            print(df[col].value_counts(dropna=False).head(15))


def main():
    if not INPUT_RAW.exists():
        raise FileNotFoundError(
            f"No se encontró {INPUT_RAW}. Corre primero extraccion.py"
        )
    df = pd.read_csv(INPUT_RAW)
    explorar(df)
    return df


if __name__ == "__main__":
    main()