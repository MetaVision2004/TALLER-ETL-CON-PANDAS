# Taller ETL con Pandas — Delitos Sexuales en Colombia

## Estado actual: Partes 1 a 4 completas ✅

### Estructura del proyecto
```
taller_etl/
├── etl/
│   ├── extraccion.py       # Parte 1 - Actividad 1: descarga desde la API
│   ├── exploracion.py      # Parte 1 - Actividad 2: columnas, nulos, duplicados, stats
│   ├── transformacion.py   # Parte 2: limpieza, fechas, dimensiones, surrogate keys
│   └── carga.py             # Parte 3: carga CSVs a Supabase vía SQLAlchemy
├── data/                    # Se genera automáticamente (CSV crudo + dimensiones + hechos)
├── sql/
│   ├── 01_crear_modelo.sql          # Parte 3: DDL del modelo estrella
│   └── 02_consultas_analiticas.sql  # Parte 4: las 6 consultas pedidas
├── docs/
└── README.md
```

### Cómo ejecutar, en orden

```bash
# 1. Crear entorno e instalar dependencias
python3 -m venv venv
source venv/bin/activate        # En Windows: venv\Scripts\activate
pip install pandas requests sqlalchemy psycopg2-binary

# 2. Extracción (descarga el dataset completo desde datos.gov.co)
python etl/extraccion.py

# 3. Exploración (usa el CSV generado en el paso anterior)
python etl/exploracion.py

# 4. Transformación (genera data/dim_*.csv y data/hechos_delitos.csv)
python etl/transformacion.py

# 5. Crear las tablas en Supabase
#    Copia y pega sql/01_crear_modelo.sql en el SQL Editor de tu proyecto Supabase
#    (Project -> SQL Editor -> New query -> pegar -> Run)
gxo7aXG8NL5yYqUR
# 6. Cargar los datos a Supabase
# Crea un archivo .env en la raíz del proyecto con:
# SUPABASE_DB_URL=postgresql://usuario:password@host:5432/postgres

python etl/carga.py

# 7. Correr las consultas analíticas
#    Copia sql/02_consultas_analiticas.sql en el SQL Editor de Supabase
```

### Notas importantes

- **Sin App Token:** el portal permite consultas sin token; solo tiene
  límites de tasa más bajos. Si te falla por throttling, puedes pedir uno
  gratis en "API Docs" de https://www.datos.gov.co y pasarlo como
  `descargar_dataset(app_token="TU_TOKEN")` en `extraccion.py`.
- **Detección automática de columnas:** `transformacion.py` no asume
  nombres fijos de columnas — los detecta por palabra clave (fecha,
  departamento, municipio, zona, sexo, cantidad) e imprime el mapeo al
  inicio (`COLUMNAS DETECTADAS`). Si algo no se detecta bien, revisa esa
  salida y ajusta el diccionario `PISTAS` dentro del script.
- **`SUPABASE_DB_URL`:** la encuentras en tu proyecto Supabase, en
  *Project Settings → Database → Connection string* (usa el modo
  "URI", no el "psql"). No la pegues en el chat ni en GitHub: guárdala
  en un archivo `.env` local y añádelo a `.gitignore`.
- No corrí estos scripts contra la API real porque mi entorno no tiene
  salida de red hacia `datos.gov.co`. Corre `extraccion.py` primero y
  avísame cuántos registros trajo y qué columnas detectó
  `transformacion.py`, así verificamos juntos que todo mapeó bien antes
  de cargar a Supabase.

### Pendiente (lo dejamos para después si quieres)

- Informe técnico en PDF (parte de los entregables).
- Punto adicional (+10%): automatización por consola, logging, carga
  incremental, dashboard BI, o Docker — elige uno.