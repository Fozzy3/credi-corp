-- 02 · Señales por activo al cierre del último día disponible (= "hoy"). Nada usa información posterior a esa fecha.

create or replace table returns as
select p.date, p.asset_id, p.close, p.close / lag(p.close) over w - 1 as ret, p.close * p.volume as usd_volume,
       m.market_factor, m.risk_regime, m.us_10y_yield - lag(m.us_10y_yield) over w as d_yield,
       m.usd_cop / lag(m.usd_cop) over w - 1 as fx_cop, m.usd_pen / lag(m.usd_pen) over w - 1 as fx_pen
from prices p join macro m using (date)
window w as (partition by p.asset_id order by p.date);

create or replace table price_signals as
with px as (
    select *, row_number() over (partition by asset_id order by date desc) as rn,
           close / max(close) over (partition by asset_id order by date) - 1 as dd
    from returns
)
select asset_id,
       max(close) filter (rn = 1) as close,
       max(close) filter (rn = 1) / max(close) filter (rn = 22) - 1 as ret_1m,
       max(close) filter (rn = 1) / max(close) filter (rn = 64) - 1 as ret_3m,
       max(close) filter (rn = 1) / max(close) filter (rn = 127) - 1 as ret_6m,
       max(close) filter (rn = 1) / arg_min(close, date) - 1 as ret_12m,
       stddev_samp(ret) * sqrt(252) as vol_12m,
       stddev_samp(ret) filter (rn <= 63) * sqrt(252) as vol_3m,
       min(dd) as maxdd_12m,
       max(dd) filter (rn = 1) as dd_actual,
       regr_slope(ret, market_factor) as beta,
       corr(ret, market_factor) as corr_mercado,
       corr(ret, d_yield) as corr_tasas,
       exp(sum(ln(1 + ret)) filter (risk_regime = 'Stress')) - 1 as ret_stress,
       exp(sum(ln(1 + ret)) filter (risk_regime = 'Recovery')) - 1 as ret_recovery,
       avg(usd_volume) filter (rn <= 63) as adv_usd
from px group by 1;

-- Fundamentales: últimos 4 trimestres (TTM) contra los 4 anteriores.
create or replace table fund_signals as
with f as (select *, row_number() over (partition by issuer_id order by period_end desc) as q from fundamentals),
t as (
    select issuer_id, max(period_end) as ultimo_trimestre,
           sum(revenue_usd_m) filter (q <= 4) as rev, sum(revenue_usd_m) filter (q between 5 and 8) as rev0,
           sum(ebitda_usd_m) filter (q <= 4) as ebitda, sum(ebitda_usd_m) filter (q between 5 and 8) as ebitda0,
           sum(net_income_usd_m) filter (q <= 4) as ni, sum(net_income_usd_m) filter (q between 5 and 8) as ni0,
           max(debt_usd_m - cash_usd_m) filter (q = 1) as deuda_neta
    from f group by 1
)
select issuer_id, ultimo_trimestre, rev / rev0 - 1 as crec_ingresos, ebitda / ebitda0 - 1 as crec_ebitda,
       ni / ni0 - 1 as crec_utilidad, ebitda / rev as margen_ebitda, ebitda / rev - ebitda0 / rev0 as delta_margen,
       deuda_neta / ebitda as deuda_neta_ebitda
from t;

-- Eventos: retorno anormal acumulado (activo - beta x mercado) a 10 ruedas y hasta hoy. Un evento sectorial aplica a todo el sector.
create or replace table event_signals as
with ev as (
    select e.*, a.asset_id from events e join assets a on e.scope = a.asset_id or e.scope = a.sector
), win as (
    select ev.asset_id, ev.event_date, ev.event_type, ev.headline, ev.severity, r.ret - s.beta * r.market_factor as ar,
           row_number() over (partition by ev.asset_id, ev.event_date order by r.date) as n
    from ev join price_signals s using (asset_id) join returns r on r.asset_id = ev.asset_id and r.date >= ev.event_date
)
select asset_id, event_date, event_type, headline, severity,
       sum(ar) filter (n <= 10) as car_10d, sum(ar) as car_hoy, count(*) as ruedas_desde_evento
from win group by all;

create or replace table signals as
select a.asset_id, a.name, a.sector, a.country, p.* exclude (asset_id), f.* exclude (issuer_id)
from assets a join price_signals p using (asset_id) join fund_signals f using (issuer_id)
order by a.asset_id;
