# Hallazgos — Value Finders · Credicorp Capital · 18-sep-2026

> Documento vivo. Si no está aquí con número y evidencia, no existe.
> Todo se reproduce con `make decision` (≈10 s): `sql/01_limpieza.sql` → `sql/02_senales.sql` → `src/hack/decision.py` → `dashboard/index.html`.

## El reto en una frase

**«¿Qué decisión de inversión recomendarían a este cliente hoy, a partir de la información disponible, y qué evidencia les permite defenderla?»**

Cliente elegido: **CL_02 · Patrimonio Estable** (base COP, 36 meses, riesgo media-baja, caída máxima tolerada 10 %, máx. 25 % en activos de alta volatilidad). «Hoy» = 2026-08-14, último dato disponible.
Por qué este cliente: es el mandato más exigente y el único en pesos; ahí es donde una mala recomendación cuesta más y donde la evidencia pesa más que la opinión. El pipeline resuelve los tres clientes (pestañas del dashboard) por si el giro cambia de cliente.

## Entregables

| Entregable | Dónde | Cómo se corre |
|---|---|---|
| Solución analítica (Python + SQL) | `sql/*.sql`, `src/hack/decision.py`, `tests/test_decision.py` | `make decision` · `uv run pytest` (16 pruebas) |
| Decision dashboard (5 preguntas del jurado) | `dashboard/index.html` (offline, un archivo) | abrir en el navegador |
| Value pitch | `deck/pitch.md`, `deck/qa.md` | `make deck` |
| Tablas planas (Power BI / Excel) | `data/processed/{signals,event_signals,dq,recomendacion}.csv` | las escribe `make decision` |

## La recomendación (CL_02)

**Invertir 15 % en una canasta defensiva de renta variable y mantener 85 % en liquidez en COP.**

| Activo | Sector · país | % de la canasta | % del portafolio | Por cada 1.000 M COP |
|---|---|---|---|---|
| Liquidez en COP | — | — | 85,0 % | 850 M |
| Andes Consumer (VF_A01) | Consumo básico · Colombia | 30 % | 4,5 % | 45 M |
| Atlas Utilities (VF_A08) | Servicios públicos · EE. UU. | 30 % | 4,5 % | 45 M |
| Aurora Health (VF_A05) | Salud · EE. UU. | 20 % | 3,0 % | 30 M |
| Lima Financial (VF_A04) | Financiero · Perú | 10 % | 1,5 % | 15 M |
| Cordillera Energy (VF_A03) | Energía · Colombia | 10 % | 1,5 % | 15 M |

**Evitar:** Pacifica Digital (VF_A02) y Sierra Materials (VF_A07). **No incluir:** Norte Industrials (VF_A06).
Fuente: `data/processed/recomendacion.csv` · `decision.decide()`.

## Inventario de datos

| Tabla | Filas | Grano | Llave | Periodo | Se une con | Alertas |
|---|---|---|---|---|---|---|
| `01_market_prices_raw` | 2.175 → 2.168 | activo × día | (date, asset_id) | 2025-08-01 → 2026-08-14 | assets, macro (date) | 7 duplicados, 3 ids mal escritos, 4 fechas mm/dd, 6 volúmenes texto, 1 cierre ×100 |
| `01_market_prices_raw_expanded` | 538.836 | activo × barra de 10 min | (date, asset_id) | 2020-01-02 → 2026-08-14 | assets | **no concilia con el diario desde 2025-08-01** |
| `02_macro_raw` | 271 | día | date | igual que precios | precios (date) | inflación solo mensual (258 nulos) |
| `03_fundamentals_raw` | 65 → 64 | emisor × trimestre | (issuer_id, period_end) | 2024-Q3 → 2026-Q2 | assets (issuer_id) | `Q4-2024`, `ISS04`, `"1,845.7"`, caja nula, fila duplicada |
| `04_asset_reference` | 8 | activo | asset_id | — | todo | 8 sectores distintos, 5 países, todo en USD |
| `05_client_profiles` | 3 | cliente | client_id | — | — | restricción en texto libre |
| `06_events` | 5 | evento | (event_date, scope) | feb → jul 2026 | assets por asset_id **o por sector** | 1 evento es sectorial (Technology) |

Fuga de información: no hay target; todas las señales usan datos ≤ 2026-08-14. La prueba de señales se hace en 2020–2025, fuera de la ventana de decisión.

## Hallazgos

### H0 · Contexto: el mercado cayó −8,0 % en 12 meses y la dispersión va de +32 % a −27 %

- **Evidencia:** `select exp(sum(ln(1 + market_factor))) - 1 from macro` = **−8,0 %**. Retorno 12 m en USD (`signals.ret_12m`): Aurora Health **+31,9 %**, Lima Financial +20,5 %, Andes −10,0 %, Pacifica −13,8 %, Atlas −14,2 %, Norte −22,4 %, Cordillera −26,5 %, Sierra Materials **−26,7 %**. Régimen «Stress» del 2026-02-09 al 2026-02-20 (10 ruedas) y «Recovery» del 2026-03-02 al 2026-03-13 (`macro.risk_regime`).

### H1 · Con todo invertido, la probabilidad de romper el mandato de CL_02 es > 99 %

- **Evidencia:** ningún activo cayó menos de 13,5 % desde su pico en 12 meses (`price_signals.maxdd_12m`; Aurora −13,5 %, Pacifica −55,4 %). Un portafolio por partes iguales cayó −17,2 % en COP (`decide()['naive_dd_12m']`). Simulando 36 meses (bootstrap por bloques, 2.000 trayectorias, sin suponer retorno): P(caída > 10 %) = **99,9 %** con todo invertido por igual (`decide()['p_naive']`).
- **Así que:** el problema de este cliente no es *qué acciones comprar*, es *cuánta renta variable soporta su mandato*.
- **Decisión:** el asesor dimensiona la renta variable al **15 %**: es la mayor exposición con P(romper el mandato) ≤ 20 % en los dos escenarios de riesgo (12 meses: 0,4 %; historia larga 2020–2025: **19,8 %**). Con 20 % la probabilidad sube a 40 %. Gráfico: dashboard §3.
- **⚠️ El 15 % está en el límite, no holgado.** Con 20.000 trayectorias y 5 semillas, la probabilidad en la historia larga es 19,5–20,1 % con bloques de 10 días (una semilla queda por encima de 20 %) y **23–24 % con bloques de 21 días**. Con **10 %** de renta variable es 3,4–6,0 % en todas las configuraciones. Aplicando la regla de forma estricta, 10 % es la cifra robusta; 15 % solo pasa con bloques de 10 días. Decisión de equipo pendiente.
- **Historial de este número:** se calculó tres veces. (1) 18,4 %: venía de un bug (la serie de tasa de cambio entraba al bootstrap sin ordenar por fecha, `select distinct` sin `order by`) y variaba entre corridas. (2) 19,8 %: bug corregido, configuración de producción. (3) 23–24 %: misma corrección, bloque de 21 días.
- **Valor (por cada 1.000 M COP):** en el episodio de estrés de feb-2026 (10 ruedas) el portafolio por partes iguales perdió **79 M**; el recomendado, **4 M** → **75 M de pérdida evitada en un solo episodio**. Caída máxima de 12 meses: 172 M vs 18 M.
- **Supuestos:** la liquidez rinde 0 % y no cae (conservador); confianza 80 %; no se proyectan retornos.

### H2 · La selección defensiva corta la caída a un tercio a igual exposición

- **Evidencia:** en el estrés de feb-2026 la canasta elegida cayó **−2,7 %** vs **−7,9 %** del portafolio por partes iguales (`decide()['mix_stress']`, `['naive_stress']`); caída máxima 12 m −11,9 % vs −17,2 %. Andes Consumer **subió +2,7 %** en el estrés (beta 0,42); Atlas Utilities tiene la menor volatilidad (15 %) y caja neta (deuda neta/EBITDA −0,2x).
- **Así que:** lo que cayó de precio no es lo que se deterioró: Atlas (−14 % de precio, **EBITDA +30 %**) y Andes (−10 %, EBITDA +11 %, utilidad +26 %) caen con fundamentales mejorando; Cordillera cae −26 % con EBITDA −3 %. Tabla: `signals`; gráfico: dashboard §2.
- **Cómo se eligió:** de **57.744** portafolios posibles (pasos de 5 %, tope 30 % por emisor, posición mínima 10 %) solo **3.701** cumplen «máx. 25 % en alta volatilidad» (vol > 30 %: Pacifica 45 %, Sierra 38 %, Cordillera 35 %, Norte 34 %). Se elige el de mayor puntaje de evidencia por unidad de volatilidad en COP (`decide()`: `feasible`, `weight_grid`).

### H3 · El momentum no predice nada aquí; la volatilidad sí. No perseguimos ganadores

- **Evidencia:** correlación de rangos (IC) mensual sobre 2020–2025: momentum 3/6/12 m → retorno siguiente **−0,04 / +0,02 / −0,01** (|t| < 1, 54–63 meses); volatilidad 6 m → volatilidad siguiente **+0,95** (`decision.signal_check()`).
- **Así que:** comprar Aurora «porque subió 32 %» no tiene respaldo; medir riesgo sí. Por eso el puntaje usa riesgo (50 %), calidad de fundamentales (30 %) y eventos (20 %), y deja fuera el momentum.

### H4 · Los choques negativos no se han recuperado: salir primero, reevaluar después

- **Evidencia:** retorno anormal acumulado (activo − beta × mercado), `event_signals`: Pacifica, caída de proveedor de nube (High): −19,7 % a 10 ruedas, **−20,5 % a hoy** (134 ruedas después); Sierra, debilidad de demanda (High): −5,8 % → **−17,1 %** (sigue cayendo); repricing sectorial Technology: −6,9 % → −11,6 %. Los positivos también persisten: Cordillera +6,2 % → +13,2 %, Lima +0,5 % → +6,0 %.
- **Así que:** Pacifica y Sierra quedan en «Evitar» aunque parezcan baratas. n = 5 eventos: es una regla prudencial, no una ley estadística.

### H5 · Calidad de datos: 15 problemas corregidos con regla explícita, y dos fuentes que no concilian

- **Evidencia:** bitácora `dq` (dashboard, al final; `data/processed/dq.csv`). El archivo intradía coincide con el diario solo el 2025-08-01; después es otra trayectoria: correlación de retornos diarios **0,07**, 2.138 de 2.168 cierres difieren (p. ej. Aurora +32 % en el diario vs −15 % en el intradía).
- **Cuál creemos:** el diario: correlación con `market_factor` 0,28–0,49 (intradía 0,03–0,19) y reacciona a los 5 eventos. El intradía se usa **solo antes de 2025-08-01**, como historia larga de riesgo, y gobierna el escenario más exigente.

### H6 · Monte Carlo de decisiones alternativas: las que prometen más valor esperado rompen el mandato en > 99 % de los futuros

- **Evidencia:** `decision.montecarlo()` · `data/processed/montecarlo.csv` · dashboard §4. 10.000 futuros de 36 meses por decisión (mismos futuros para todas), por cada 1.000 M COP:

| # | Decisión | Valor esperado | P10 | P50 | P90 | P(perder capital) | P(romper mandato) |
|---|---|---|---|---|---|---|---|
| 1 | Canasta defensiva 15 % + liquidez | 1.143 | 1.051 | 1.143 | 1.236 | 2 % | 2 % |
| 2 | Canasta defensiva 10 % + liquidez | 1.139 | 1.077 | 1.140 | 1.201 | 0 % | 0 % |
| 3 | Todo en liquidez | 1.131 | 1.131 | 1.131 | 1.131 | 0 % | 0 % |
| 4 | Comprar lo caído (Pacifica + Sierra + Cordillera) | 1.388 | 507 | 1.163 | 2.516 | 41 % | > 99 % |
| 5 | Partes iguales, todo invertido | 1.308 | 588 | 1.169 | 2.186 | 39 % | > 99 % |
| 6 | Perseguir ganadores (Aurora + Lima) | 1.291 | 647 | 1.181 | 2.083 | 36 % | > 99 % |
| 7 | Canasta defensiva, todo invertido | 1.237 | 647 | 1.145 | 1.939 | 39 % | > 99 % |

- **Supuestos (solo aquí):** retorno esperado = tasa libre de riesgo 4,1 % (US 10y del dataset) + beta × prima de 5 % (`ERP`); la liquidez rinde 4,1 %. Por eso aquí P(romper mandato) con 15 % es 2 % y no 19,8 %: H1 no supone retorno alguno ni rendimiento de la liquidez. Son dos preguntas distintas y se muestran por separado.
- **Así que:** entre 10 % y 15 % la diferencia de valor esperado es 4 M por cada 1.000 M; el costo de la prudencia es pequeño.

## Qué cambiaría la recomendación (dashboard §5 · `decide()['sens']`)

| Si cambia… | Renta variable |
|---|---|
| Recomendación base | 15 % |
| El cliente tolera 15 % de caída | 20 % |
| Se exige 90 % de confianza | 10 % |
| Vuelve el régimen de estrés (vol ×1,5) | 10 % |
| El organizador invalida el intradía (solo riesgo 12 m) | 25 % |
| Cobertura cambiaria USD/COP | 15 % (el dólar aporta 5,5 % de vol y no amortigua: corr ≈ 0 con el mercado) |

## Robustez frente a nuestros propios parámetros (`notebooks/01_robustez.py`)

| Parámetro de juicio que movemos | Renta variable | Canasta |
|---|---|---|
| Alta volatilidad > 25 % (entra Lima; solo 360 portafolios cumplen) | 15 % | igual |
| Alta volatilidad > 30 % (base; 3.701 cumplen) | 15 % | Andes 30, Atlas 30, Aurora 20, Lima 10, Cordillera 10 |
| Alta volatilidad > 35 % (solo Pacifica y Sierra; 33.227 cumplen) | 15 % | igual |
| Pesos riesgo 40 / calidad 40 / evento 20 | 15 % | igual |
| Pesos riesgo 60 / calidad 20 / evento 20 | 15 % | Andes 30, Atlas 30, Aurora 30, Lima 10 |
| Pesos riesgo 60 / calidad 40 / sin eventos | 15 % | Andes 30, Atlas 30, Aurora 30, Lima 10 |

El tamaño (15 %) y el núcleo (Andes, Atlas, Aurora = 80–90 % de la canasta) no se mueven; solo cambia el último 10 % entre Cordillera y Aurora.

## Los otros dos clientes (misma canasta, distinto tamaño)

| Cliente | Renta variable | P(romper mandato) todo invertido |
|---|---|---|
| CL_01 Crecimiento Global (USD, 22 %, 18 m) | 50 % | 38 % |
| CL_03 Diversificación Regional (PEN, 15 %, 24 m) | 25 % | 85 % |

La canasta sale igual para los tres (3 países, 5 sectores: cumple CL_01 y CL_03). Es el resultado clásico de separación: una sola canasta de riesgo bien construida y el perfil del cliente decide cuánto de ella tener.

## Decisiones de alcance (log)

| Decisión | Por qué |
|---|---|
| Cliente foco CL_02 | mandato más exigente, base COP, mayor distancia entre lo ingenuo y lo correcto |
| Diario = fuente de verdad; intradía solo pre-2025-08 | concilia con macro y eventos; el intradía no |
| Sin proyección de retornos ni modelo predictivo | 12 meses no alcanzan; IC del momentum ≈ 0. Una regla transparente es más defendible que un LightGBM sobre 8 activos |
| Búsqueda exhaustiva en rejilla, no optimizador | 57.744 portafolios se evalúan uno por uno: cero caja negra |
| Sin valoración (P/E, EV/EBITDA) | no hay acciones en circulación ni capitalización en los datos |

## Pendientes para el pitch

- [ ] Número principal igual en láminas 1, 4 y 6: **15 % / 85 %**, **> 99 % → ≤ 20 %**, **75 M por cada 1.000 M**
- [ ] Demo: abrir `dashboard/index.html`, pestaña Patrimonio Estable, recorrer 1→5
- [ ] PDF del deck en dos laptops
- [ ] Dos ensayos cronometrados
