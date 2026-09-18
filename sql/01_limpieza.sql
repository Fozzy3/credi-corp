-- 01 · Limpieza. Entrada: los 7 CSV crudos en {d}. Salida: tablas limpias + bitácora `dq` con cada arreglo contado.
-- Se ejecuta desde hack.decision.build(); {d} se reemplaza por la carpeta de datos.

create or replace macro norm_id(x, prefix) as prefix || lpad(regexp_extract(x, '(\d+)\s*$', 1), 2, '0');  -- 'VF-A1' -> 'VF_A01'
create or replace macro to_date(x) as coalesce(try_cast(x as date), try_strptime(x, '%m/%d/%Y')::date);
create or replace macro to_ts(x) as coalesce(try_cast(x as timestamp), try_strptime(x, '%m/%d/%Y %H:%M:%S'));
create or replace macro to_num(x) as case
    when upper(trim(x)) like '%K' then try_cast(replace(rtrim(upper(trim(x)), 'K'), ',', '') as double) * 1000
    else try_cast(replace(x, ',', '') as double) end;

create or replace table assets as select * from read_csv('{d}/04_asset_reference.csv');
create or replace table clients as select * from read_csv('{d}/05_client_profiles.csv');
create or replace table events as select * from read_csv('{d}/06_events.csv');

create or replace table macro as
select * replace (last_value(us_inflation_yoy ignore nulls) over (order by date) as us_inflation_yoy)  -- dato mensual -> ffill
from read_csv('{d}/02_macro_raw.csv');

-- Precios diarios: fuente de verdad (coherente con market_factor y con los eventos).
create or replace view prices_raw as select * from read_csv('{d}/01_market_prices_raw.csv', all_varchar = true);
create or replace table prices as
with typed as (
    select to_date(date) as date, norm_id(asset_id, 'VF_A') as asset_id, to_num(open) as open, to_num(high) as high,
           to_num(low) as low, to_num(close) as close_raw, to_num(volume) as volume
    from prices_raw
), fixed as (
    select *, case when close_raw between low * 0.5 and high * 1.5 then close_raw
                   when close_raw / 100 between low * 0.98 and high * 1.02 then close_raw / 100 end as close  -- 3589.00 -> 35.89
    from typed
)
select date, asset_id, max(open) as open, max(high) as high, max(low) as low,
       max(close) as close, max(volume) as volume
from fixed group by 1, 2;

-- Histórico intradía (10 min, 2020+) -> cierre diario = última barra válida. Solo se usa como escenario de riesgo largo.
create or replace view hist_raw as select * from read_csv('{d}/01_market_prices_raw_expanded.csv', all_varchar = true);
create or replace table prices_hist as
select norm_id(asset_id, 'VF_A') as asset_id, to_ts(date)::date as date, last(to_num(close) order by to_ts(date), to_num(close)) as close
from hist_raw where to_num(close) is not null group by 1, 2;

-- Fundamentales trimestrales.
create or replace view fund_raw as select * from read_csv('{d}/03_fundamentals_raw.csv', all_varchar = true);
create or replace table fundamentals as
with typed as (
    select distinct norm_id(issuer_id, 'ISS_') as issuer_id, to_date(period_end) as period_end,
           to_num(revenue_usd_m) as revenue_usd_m, to_num(ebitda_usd_m) as ebitda_usd_m,
           to_num(net_income_usd_m) as net_income_usd_m, to_num(debt_usd_m) as debt_usd_m, to_num(cash_usd_m) as cash_usd_m
    from fund_raw
), span as (select min(period_end) as mn, datediff('month', min(period_end), max(period_end)) // 3 as n from typed),
grid as (select issuer_id, last_day(mn + to_months(3 * i::int)) as period_end
         from span, generate_series(0, n) g(i), (select distinct issuer_id from typed)),
gap as (  -- un periodo ilegible ('Q4-2024') se asigna al único trimestre que le falta a ese emisor
    select issuer_id, min(period_end) as period_end from grid anti join typed using (issuer_id, period_end)
    group by 1 having count(*) = 1
), dated as (
    select t.* replace (coalesce(t.period_end, gap.period_end) as period_end)
    from typed t left join gap on t.period_end is null and t.issuer_id = gap.issuer_id
), w as (
    select *, lag(revenue_usd_m) over o as r0, lead(revenue_usd_m) over o as r1,
              lag(cash_usd_m) over o as c0, lead(cash_usd_m) over o as c1
    from dated window o as (partition by issuer_id order by period_end)
)
select issuer_id, period_end,
       case when abs(revenue_usd_m / r0 - 1) > 0.25 and abs(r1 / revenue_usd_m - 1) > 0.25 then (r0 + r1) / 2  -- salto que se revierte
            else revenue_usd_m end as revenue_usd_m,
       ebitda_usd_m, net_income_usd_m, debt_usd_m, coalesce(cash_usd_m, (c0 + c1) / 2, c0, c1) as cash_usd_m
from w;

-- Bitácora de calidad: cada arreglo con su conteo (va a HALLAZGOS.md y al dashboard).
create or replace table dq as
with both_src as (
    select corr(a.r, b.r) as c from
        (select asset_id, date, close / lag(close) over (partition by asset_id order by date) - 1 as r from prices) a
        join (select asset_id, date, close / lag(close) over (partition by asset_id order by date) - 1 as r from prices_hist) b
        using (asset_id, date)
)
select * from (values
    ('precios: filas duplicadas', (select count(*) from prices_raw) - (select count(*) from prices), 'se colapsan por (fecha, activo)'),
    ('precios: asset_id mal escrito', (select count(*) from prices_raw where asset_id <> norm_id(asset_id, 'VF_A')), 'VF-A1, VFA03, VF_A6 -> VF_A0n'),
    ('precios: fecha en mm/dd/yyyy', (select count(*) from prices_raw where try_cast(date as date) is null), 'segundo formato de fecha'),
    ('precios: volumen como texto', (select count(*) from prices_raw where try_cast(volume as double) is null), '''1926.5K'' -> 1926500; ''N/A'' -> nulo'),
    ('precios: moneda nula', (select count(*) from prices_raw where currency is null), 'se toma de asset_reference (todo es USD)'),
    ('precios: cierre con error decimal (x100)', (select count(*) from prices_raw where to_num(close) > to_num(high) * 1.5), 'cierre/100 cae dentro de [low, high]'),
    ('intradía: cierres nulos', (select count(*) from hist_raw where to_num(close) is null), 'se descartan; cierre diario = última barra válida'),
    ('intradía: asset_id o fecha mal formados', (select count(*) from hist_raw where asset_id <> norm_id(asset_id, 'VF_A') or try_cast(date as timestamp) is null), 'mismas reglas que precios'),
    ('fundamentales: periodo no parseable', (select count(*) from fund_raw where to_date(period_end) is null), '''Q4-2024'' -> único trimestre faltante del emisor'),
    ('fundamentales: issuer_id mal escrito', (select count(*) from fund_raw where issuer_id <> norm_id(issuer_id, 'ISS_')), 'ISS04 -> ISS_04'),
    ('fundamentales: fila duplicada', (select count(*) from fund_raw) - (select count(*) from fundamentals), 'distinct'),
    ('fundamentales: ingreso atípico que se revierte', (select count(*) from fund_raw where revenue_usd_m like '%,%'), '''1,845.7'' (-35 % y +55 %) -> promedio de vecinos'),
    ('fundamentales: caja nula', (select count(*) from fund_raw where cash_usd_m is null), 'promedio de trimestres vecinos'),
    ('macro: inflación solo mensual', (select count(*) from read_csv('{d}/02_macro_raw.csv') where us_inflation_yoy is null), 'forward fill'),
    ('precios diario vs intradía: NO concilian', (select count(*) from prices p join prices_hist h using (asset_id, date) where abs(p.close / h.close - 1) > 0.002),
        'correlación de retornos = ' || (select round(c, 2) from both_src) || '; el intradía solo se usa antes de 2025-08-01')
) t(problema, filas, regla);
