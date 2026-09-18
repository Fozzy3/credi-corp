# Recetas SQL (DuckDB)

Todo corre sobre `con = load.duck("data/raw")`: cada archivo es una vista con el nombre
del archivo en minúsculas y guiones bajos. Copiar, pegar, cambiar nombres.

## Leer archivos con opciones (cuando `duck()` no basta)

```sql
SELECT * FROM read_csv('data/raw/x.csv',
  delim=';', header=true, encoding='latin-1',
  dateformat='%d/%m/%Y', decimal_separator=',',
  ignore_errors=true, sample_size=-1);          -- sample_size=-1: infiere tipos con TODO el archivo

SELECT * FROM read_csv('data/raw/*.csv', union_by_name=true, filename=true);  -- varios archivos

-- Excel (extensión oficial)
INSTALL excel; LOAD excel;
SELECT * FROM read_xlsx('data/raw/x.xlsx', sheet='Hoja1', header=true);

-- Guardar tabla maestra
COPY (SELECT ...) TO 'data/processed/master.parquet' (FORMAT parquet);
```

## Perfil en una línea

```sql
SUMMARIZE clientes;                     -- min, max, nulos, únicos aprox, cuantiles por columna
DESCRIBE clientes;
SELECT count(*), count(DISTINCT id) FROM clientes;   -- ¿es llave?
```

## Grano y duplicados

```sql
SELECT id_cliente, fecha, count(*) AS n
FROM movimientos GROUP BY 1, 2 HAVING n > 1 ORDER BY n DESC LIMIT 20;

SELECT * EXCLUDE (fila) FROM (
  SELECT *, row_number() OVER (PARTITION BY id_cliente, fecha ORDER BY actualizado DESC) AS fila
  FROM movimientos) WHERE fila = 1;                -- quedarse con la última versión
```

## Validar un join (SIEMPRE)

```sql
WITH j AS (SELECT c.id_cliente, m.fecha FROM clientes c LEFT JOIN movimientos m USING (id_cliente))
SELECT (SELECT count(*) FROM clientes) AS izquierda,
       count(*) AS resultado,
       count(*) FILTER (WHERE fecha IS NULL) AS sin_match
FROM j;
-- resultado > izquierda: el join duplica. Agregar movimientos por id_cliente ANTES de unir.
```

## Pareto 80/20

```sql
WITH t AS (SELECT id_cliente, sum(saldo) AS total FROM posiciones GROUP BY 1)
SELECT id_cliente, total,
       total / sum(total) OVER () AS share,
       sum(total) OVER (ORDER BY total DESC) / sum(total) OVER () AS acumulado,
       row_number() OVER (ORDER BY total DESC) AS ranking,
       row_number() OVER (ORDER BY total DESC) / count(*) OVER () AS pct_clientes
FROM t ORDER BY total DESC;
-- Número para el deck: el pct_clientes donde acumulado cruza 0.8
```

## Serie mensual con variación

```sql
WITH m AS (
  SELECT date_trunc('month', fecha) AS mes, sum(monto) AS total
  FROM movimientos GROUP BY 1)
SELECT mes, total,
       total - lag(total) OVER (ORDER BY mes) AS delta,
       total / lag(total, 12) OVER (ORDER BY mes) - 1 AS var_interanual,
       avg(total) OVER (ORDER BY mes ROWS BETWEEN 2 PRECEDING AND CURRENT ROW) AS media_movil_3
FROM m ORDER BY mes;
-- Ojo: el último mes suele estar incompleto. WHERE mes < date_trunc('month', current_date)
```

## Flujos netos (suscripciones − redenciones)

```sql
SELECT fondo, date_trunc('month', fecha) AS mes,
       sum(monto) FILTER (WHERE tipo = 'SUSCRIPCION') AS suscripciones,
       sum(monto) FILTER (WHERE tipo = 'REDENCION')   AS redenciones,
       suscripciones - redenciones AS flujo_neto
FROM movimientos GROUP BY 1, 2 ORDER BY 1, 2;
```

## Cohortes y retención

```sql
WITH primera AS (
  SELECT id_cliente, date_trunc('month', min(fecha)) AS cohorte FROM movimientos GROUP BY 1),
act AS (
  SELECT DISTINCT id_cliente, date_trunc('month', fecha) AS mes FROM movimientos)
SELECT p.cohorte,
       date_diff('month', p.cohorte, a.mes) AS mes_n,
       count(DISTINCT a.id_cliente) AS activos,
       activos / first(activos) OVER (PARTITION BY p.cohorte ORDER BY mes_n) AS retencion
FROM primera p JOIN act a USING (id_cliente)
GROUP BY 1, 2 ORDER BY 1, 2;
```

## Churn / inactividad (definición explícita)

```sql
WITH ult AS (SELECT id_cliente, max(fecha) AS ultima FROM movimientos GROUP BY 1),
corte AS (SELECT max(fecha) AS f FROM movimientos)
SELECT date_diff('month', ultima, f) >= 6 AS inactivo_6m, count(*) AS clientes,
       count(*) / sum(count(*)) OVER () AS pct
FROM ult, corte GROUP BY 1;
-- Escribir la definición en HALLAZGOS.md. Sin definición no hay churn, hay opinión.
```

## RFM (segmentación operable en 10 min)

```sql
WITH r AS (
  SELECT id_cliente,
         date_diff('day', max(fecha), (SELECT max(fecha) FROM movimientos)) AS recencia,
         count(*) AS frecuencia,
         sum(monto) AS monto
  FROM movimientos GROUP BY 1)
SELECT id_cliente,
       ntile(5) OVER (ORDER BY recencia DESC) AS r,     -- 5 = más reciente
       ntile(5) OVER (ORDER BY frecuencia)     AS f,
       ntile(5) OVER (ORDER BY monto)          AS m,
       CASE WHEN r >= 4 AND f >= 4 AND m >= 4 THEN 'campeones'
            WHEN r <= 2 AND m >= 4 THEN 'valiosos en riesgo'
            WHEN r <= 2 THEN 'dormidos'
            WHEN f <= 2 THEN 'nuevos o esporádicos'
            ELSE 'medios' END AS segmento
FROM r;
```

## Comparar segmentos contra el promedio

```sql
SELECT segmento, count(*) AS n, avg(churn) AS tasa,
       avg(churn) / (SELECT avg(churn) FROM master) AS vs_promedio
FROM master GROUP BY 1 HAVING n >= 30 ORDER BY tasa DESC;
```

## Percentiles y outliers

```sql
SELECT quantile_cont(monto, [0.5, 0.9, 0.99, 0.999]) AS q, max(monto) FROM movimientos;
SELECT * FROM movimientos WHERE monto > (SELECT quantile_cont(monto, 0.999) FROM movimientos);
```

## Pivot

```sql
PIVOT movimientos ON tipo USING sum(monto) GROUP BY id_cliente;
UNPIVOT ancho ON COLUMNS(* EXCLUDE (id)) INTO NAME variable VALUE valor;
```

## Calendario completo (para no perder meses sin datos)

```sql
WITH cal AS (SELECT unnest(generate_series(DATE '2023-01-01', DATE '2026-12-01', INTERVAL 1 MONTH))::DATE AS mes)
SELECT cal.mes, coalesce(sum(m.monto), 0) AS total
FROM cal LEFT JOIN movimientos m ON date_trunc('month', m.fecha) = cal.mes
GROUP BY 1 ORDER BY 1;
```

## ASOF join (precio/valor de unidad vigente a la fecha del movimiento)

```sql
SELECT m.*, v.valor_unidad
FROM movimientos m
ASOF JOIN valores_unidad v ON m.fondo = v.fondo AND m.fecha >= v.fecha;
```

## Top-N por grupo

```sql
SELECT * FROM (
  SELECT asesor, id_cliente, saldo, row_number() OVER (PARTITION BY asesor ORDER BY saldo DESC) AS rk
  FROM posiciones) WHERE rk <= 5;
-- o con QUALIFY:
SELECT asesor, id_cliente, saldo FROM posiciones
QUALIFY row_number() OVER (PARTITION BY asesor ORDER BY saldo DESC) <= 5;
```

## Montos colombianos en texto

```sql
SELECT TRY_CAST(replace(replace(replace(trim(monto_txt), '$', ''), '.', ''), ',', '.') AS DOUBLE) AS monto
FROM x;   -- '$ 1.234.567,89' -> 1234567.89. Para casos mixtos usar clean.money en pandas.
```

## Fechas

```sql
strptime(fecha_txt, '%d/%m/%Y')::DATE, date_trunc('month', f), date_part('dow', f),
date_diff('day', f1, f2), last_day(f), f + INTERVAL 3 MONTH
```

## De pandas a DuckDB y de vuelta

```python
con.register("df", df)                 # DataFrame como tabla
con.sql("select * from df").df()       # y de vuelta
con.sql("select * from df").pl()       # a polars si hay que volar
```
