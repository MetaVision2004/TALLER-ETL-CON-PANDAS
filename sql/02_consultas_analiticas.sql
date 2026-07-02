-- =====================================================================
-- Parte 4: Consultas Analíticas
-- =====================================================================

-- Consulta 1: Cinco departamentos con mayor número de víctimas
SELECT
    d.nombre_departamento,
    SUM(h.cantidad) AS total_victimas
FROM hechos_delitos h
JOIN dim_departamento d ON d.id_departamento = h.id_departamento
GROUP BY d.nombre_departamento
ORDER BY total_victimas DESC
LIMIT 5;


-- Consulta 2: Tendencia anual de delitos sexuales
SELECT
    t.anio,
    SUM(h.cantidad) AS total_victimas
FROM hechos_delitos h
JOIN dim_tiempo t ON t.id_tiempo = h.id_tiempo
GROUP BY t.anio
ORDER BY t.anio;


-- Consulta 3: Diez municipios con mayor número de casos
SELECT
    m.nombre_municipio,
    d.nombre_departamento,
    SUM(h.cantidad) AS total_victimas
FROM hechos_delitos h
JOIN dim_municipio m ON m.id_municipio = h.id_municipio
JOIN dim_departamento d ON d.id_departamento = m.id_departamento
GROUP BY m.nombre_municipio, d.nombre_departamento
ORDER BY total_victimas DESC
LIMIT 10;


-- Consulta 4: Distribución por sexo de las víctimas
SELECT
    s.sexo,
    SUM(h.cantidad) AS total_victimas,
    ROUND(100.0 * SUM(h.cantidad) / SUM(SUM(h.cantidad)) OVER (), 2) AS porcentaje
FROM hechos_delitos h
JOIN dim_sexo s ON s.id_sexo = h.id_sexo
GROUP BY s.sexo
ORDER BY total_victimas DESC;


-- Consulta 5: Porcentaje de casos en zona urbana vs. rural
SELECT
    z.zona,
    SUM(h.cantidad) AS total_victimas,
    ROUND(100.0 * SUM(h.cantidad) / SUM(SUM(h.cantidad)) OVER (), 2) AS porcentaje
FROM hechos_delitos h
JOIN dim_zona z ON z.id_zona = h.id_zona
GROUP BY z.zona
ORDER BY total_victimas DESC;


-- Consulta 6: Total mensual por departamento
SELECT
    d.nombre_departamento,
    t.anio,
    t.mes,
    t.nombre_mes,
    SUM(h.cantidad) AS total_victimas
FROM hechos_delitos h
JOIN dim_departamento d ON d.id_departamento = h.id_departamento
JOIN dim_tiempo t ON t.id_tiempo = h.id_tiempo
GROUP BY d.nombre_departamento, t.anio, t.mes, t.nombre_mes
ORDER BY d.nombre_departamento, t.anio, t.mes;