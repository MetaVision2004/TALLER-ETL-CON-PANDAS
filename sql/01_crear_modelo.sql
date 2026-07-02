-- =====================================================================
-- Parte 3: Modelo estrella - Delitos Sexuales en Colombia
-- Base de datos: Supabase (PostgreSQL)
-- =====================================================================

-- Limpieza previa (opcional, útil en desarrollo)
DROP TABLE IF EXISTS hechos_delitos CASCADE;
DROP TABLE IF EXISTS dim_municipio CASCADE;
DROP TABLE IF EXISTS dim_departamento CASCADE;
DROP TABLE IF EXISTS dim_zona CASCADE;
DROP TABLE IF EXISTS dim_sexo CASCADE;
DROP TABLE IF EXISTS dim_tiempo CASCADE;

-- ---------------------------------------------------------------------
-- Dimensión Tiempo
-- ---------------------------------------------------------------------
CREATE TABLE dim_tiempo (
    id_tiempo   INTEGER PRIMARY KEY,
    fecha       DATE NOT NULL,
    anio        INTEGER NOT NULL,
    trimestre   INTEGER NOT NULL,
    mes         INTEGER NOT NULL,
    nombre_mes  VARCHAR(20) NOT NULL,
    semana      INTEGER NOT NULL,
    dia         INTEGER NOT NULL,
    dia_semana  VARCHAR(20) NOT NULL
);

-- ---------------------------------------------------------------------
-- Dimensión Departamento
-- ---------------------------------------------------------------------
CREATE TABLE dim_departamento (
    id_departamento     INTEGER PRIMARY KEY,
    codigo_departamento VARCHAR(10),
    nombre_departamento VARCHAR(100) NOT NULL
);

-- ---------------------------------------------------------------------
-- Dimensión Municipio
-- ---------------------------------------------------------------------
CREATE TABLE dim_municipio (
    id_municipio     INTEGER PRIMARY KEY,
    codigo_municipio VARCHAR(10),
    nombre_municipio VARCHAR(100) NOT NULL,
    id_departamento  INTEGER NOT NULL,
    CONSTRAINT fk_municipio_departamento
        FOREIGN KEY (id_departamento) REFERENCES dim_departamento (id_departamento)
);

-- ---------------------------------------------------------------------
-- Dimensión Zona
-- ---------------------------------------------------------------------
CREATE TABLE dim_zona (
    id_zona INTEGER PRIMARY KEY,
    zona    VARCHAR(50) NOT NULL
);

-- ---------------------------------------------------------------------
-- Dimensión Sexo
-- ---------------------------------------------------------------------
CREATE TABLE dim_sexo (
    id_sexo INTEGER PRIMARY KEY,
    sexo    VARCHAR(20) NOT NULL
);

-- ---------------------------------------------------------------------
-- Tabla de Hechos
-- ---------------------------------------------------------------------
CREATE TABLE hechos_delitos (
    id_hecho        SERIAL PRIMARY KEY,
    id_tiempo       INTEGER NOT NULL,
    id_departamento INTEGER NOT NULL,
    id_municipio    INTEGER NOT NULL,
    id_zona         INTEGER NOT NULL,
    id_sexo         INTEGER NOT NULL,
    cantidad        INTEGER NOT NULL CHECK (cantidad >= 0),

    CONSTRAINT fk_hechos_tiempo
        FOREIGN KEY (id_tiempo) REFERENCES dim_tiempo (id_tiempo),
    CONSTRAINT fk_hechos_departamento
        FOREIGN KEY (id_departamento) REFERENCES dim_departamento (id_departamento),
    CONSTRAINT fk_hechos_municipio
        FOREIGN KEY (id_municipio) REFERENCES dim_municipio (id_municipio),
    CONSTRAINT fk_hechos_zona
        FOREIGN KEY (id_zona) REFERENCES dim_zona (id_zona),
    CONSTRAINT fk_hechos_sexo
        FOREIGN KEY (id_sexo) REFERENCES dim_sexo (id_sexo)
);

-- ---------------------------------------------------------------------
-- Índices para acelerar consultas analíticas (Parte 4)
-- ---------------------------------------------------------------------
CREATE INDEX idx_hechos_tiempo ON hechos_delitos (id_tiempo);
CREATE INDEX idx_hechos_departamento ON hechos_delitos (id_departamento);
CREATE INDEX idx_hechos_municipio ON hechos_delitos (id_municipio);
CREATE INDEX idx_hechos_zona ON hechos_delitos (id_zona);
CREATE INDEX idx_hechos_sexo ON hechos_delitos (id_sexo);