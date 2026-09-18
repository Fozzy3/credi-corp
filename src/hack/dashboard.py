"""Decision dashboard: one offline HTML file, one tab per client, five questions answered in order."""

from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.offline import get_plotlyjs

from hack.decision import CAP, ERP, HIGH_VOL, MAX_BREACH, MC_PATHS, MIN_POS, PILLARS, ROOT

BLUE, ORANGE, AQUA, YELLOW, MAGENTA, RED, GRAY, INK, MUTED = (
    "#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#e34948", "#b4b8bd", "#0b0b0b", "#52514e")
SERIES = [BLUE, ORANGE, AQUA, YELLOW, MAGENTA]
TICKET = 1_000  # illustrative portfolio, millions of base currency


def pct(x: float, d: int = 1, sign: bool = False) -> str:
    if pd.isna(x):
        return "—"
    if x > 0.99 and not sign:
        return "> 99 %"
    return f"{x * 100:{'+' if sign else ''}.{d}f} %".replace(".", ",")


def _fig(fig: go.Figure, height: int = 340) -> str:
    fig.update_layout(
        height=height, margin=dict(l=50, r=20, t=10, b=40), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, system-ui, sans-serif", size=12, color=MUTED), hoverlabel=dict(bgcolor="white"),
        legend=dict(orientation="h", y=1.12, x=0), separators=",.",
    )
    fig.update_xaxes(gridcolor="#ececea", zeroline=False)
    fig.update_yaxes(gridcolor="#ececea", zerolinecolor="#c9c9c5")
    return fig.to_html(full_html=False, include_plotlyjs=False, config={"displayModeBar": False, "responsive": True})


def chart_prices(d: dict) -> str:
    """Indexed value in the client's currency; holdings in colour, the rest grey, stress window shaded."""
    curve = (1 + d["local"]).cumprod() * 100
    sig, w, fig = d["signals"], d["weights"], go.Figure()
    held = list(w[w > 0].sort_values(ascending=False).index)
    for a in [a for a in curve.columns if a not in held] + held[::-1]:
        on = a in held
        fig.add_scatter(x=curve.index, y=curve[a], name=sig.name[a], mode="lines",
                        line=dict(width=2 if on else 1.2, color=SERIES[held.index(a)] if on else GRAY),
                        hovertemplate="%{y:.1f}<extra>" + sig.name[a] + "</extra>")
    y_prev = -1e9
    for a in curve[held].iloc[-1].sort_values().index:  # ponytail: greedy 6-point spacing, enough for 5 labels
        y_prev = y = max(curve[a].iloc[-1], y_prev + 6)
        fig.add_annotation(x=curve.index[-1], y=y, text=f"{sig.name[a].split()[0]} {pct(curve[a].iloc[-1] / 100 - 1, 0, True)}",
                           showarrow=False, xanchor="left", xshift=4, font=dict(size=11, color=INK))
    s = d["stress_dates"]
    fig.add_vrect(x0=s[0], x1=s[-1], fillcolor=RED, opacity=0.10, line_width=0, annotation_text="Estrés", annotation_position="top left")
    fig.update_layout(hovermode="x unified", yaxis_title=f"Valor en {d['client']['base_currency']} (inicio = 100)")
    return _fig(fig.update_layout(margin=dict(r=110)), 380)


def chart_divergence(d: dict) -> str:
    sig, w, fig = d["signals"], d["weights"], go.Figure()
    fig.add_scatter(x=sig.crec_ebitda * 100, y=sig.ret_12m * 100, mode="markers+text", text=sig.name.str.split().str[0],
                    textposition="top center", textfont=dict(size=10, color=INK),
                    marker=dict(size=13, color=[BLUE if w[a] > 0 else GRAY for a in sig.index], line=dict(width=2, color="white")),
                    customdata=np.stack([sig.name, sig.sector], axis=1),
                    hovertemplate="%{customdata[0]} · %{customdata[1]}<br>EBITDA %{x:.1f} %<br>Precio %{y:.1f} %<extra></extra>")
    fig.add_hline(y=0, line_color="#c9c9c5").add_vline(x=0, line_color="#c9c9c5")
    fig.update_layout(xaxis_title="Crecimiento EBITDA últimos 4 trimestres vs 4 anteriores (%)", yaxis_title="Retorno del precio 12 m (%)", showlegend=False)
    return _fig(fig)


def chart_frontier(d: dict) -> str:
    """Probability of breaching the client's max drawdown as the equity share grows."""
    fig, x = go.Figure(), d["shares"] * 100
    fig.add_scatter(x=x, y=d["p_base"] * 100, name="Riesgo de los últimos 12 meses", mode="lines", line=dict(width=2, color=BLUE))
    fig.add_scatter(x=x, y=d["p_hist"] * 100, name="Riesgo de la historia larga 2020–2025", mode="lines", line=dict(width=2, color=ORANGE))
    fig.add_hline(y=MAX_BREACH * 100, line_dash="dot", line_color=MUTED, annotation_text=f"Límite aceptado: {pct(MAX_BREACH, 0)}", annotation_position="top right")
    p = max(np.interp(d["share"], d["shares"], d["p_base"]), np.interp(d["share"], d["shares"], d["p_hist"])) * 100
    fig.add_scatter(x=[d["share"] * 100], y=[p], mode="markers+text", text=[f"Recomendado: {pct(d['share'], 0)}"], textposition="bottom right",
                    textfont=dict(color=INK), marker=dict(size=13, color=INK, line=dict(width=2, color="white")), showlegend=False)
    fig.update_traces(hovertemplate="%{x:.0f} % en acciones → %{y:.0f} % de probabilidad<extra></extra>")
    fig.update_layout(xaxis_title="% del portafolio en renta variable", yaxis_title=f"Prob. de caer más de {d['client']['max_drawdown_tolerance_pct']} % (%)")
    return _fig(fig)


def chart_cloud(d: dict) -> str:
    c = d["cloud"].sample(min(6000, len(d["cloud"])), random_state=1)
    fig = go.Figure()
    for ok, name, color in [(False, "No cumple el mandato", GRAY), (True, "Cumple el mandato", BLUE)]:
        s = c[c.ok == ok]
        fig.add_scatter(x=s.vol * 100, y=s.score, mode="markers", name=name, marker=dict(size=4, color=color, opacity=0.45), hoverinfo="skip")
    fig.add_annotation(x=d["mix_vol"] * 100, y=d["mix_score"], text="<b>Elegido</b>", showarrow=True, arrowcolor=INK, ax=70, ay=-4, bgcolor="white", font=dict(color=INK))
    fig.add_scatter(x=[d["mix_vol"] * 100], y=[d["mix_score"]], mode="markers",
                    marker=dict(size=14, color=INK, line=dict(width=2, color="white")), showlegend=False,
                    hovertemplate="Volatilidad %{x:.1f} % · evidencia %{y:.2f}<extra></extra>")
    fig.update_layout(xaxis_title=f"Volatilidad anual en {d['client']['base_currency']} (%)", yaxis_title="Puntaje de evidencia (0–1)")
    return _fig(fig)


def chart_montecarlo(d: dict) -> str:
    """One row per decision: P10-P90 range of the final value, P50 marker; blue = respects the mandate, grey = does not."""
    mc, fig = d["mc"].iloc[::-1], go.Figure()
    for ok, name, color in [(True, "Cumple el mandato", BLUE), (False, "Rompe el mandato", GRAY)]:
        m = mc[mc.cumple_mandato == ok]
        fig.add_bar(y=m.decision, x=m.p90 - m.p10, base=m.p10, orientation="h", name=name, marker=dict(color=color, opacity=0.55, cornerradius=4), width=0.45,
                    customdata=np.stack([m.p10, m.p50, m.p90, m.prob_romper_mandato * 100], axis=1),
                    hovertemplate="P10 %{customdata[0]:,.0f} · P50 %{customdata[1]:,.0f} · P90 %{customdata[2]:,.0f}<br>P(romper mandato) %{customdata[3]:.0f} %<extra></extra>")
    fig.add_scatter(y=mc.decision, x=mc.p50, mode="markers", name="Mediana (P50)", marker=dict(size=11, color=INK, symbol="line-ns", line=dict(width=3, color=INK)), hoverinfo="skip")
    fig.add_vline(x=1000, line_dash="dot", line_color=MUTED, annotation_text="capital inicial", annotation_position="bottom right")
    fig.update_layout(barmode="overlay", xaxis_title=f"Valor al final del horizonte por cada {TICKET:,} M {d['client']['base_currency']} invertidos (P10 a P90)".replace(",", "."), margin=dict(l=330))
    return _fig(fig, 60 + 46 * len(mc))


def reasons(a: str, d: dict) -> tuple[str, str]:
    s, sc, ev = d["signals"].loc[a], d["scores"].loc[a], d["events"][d["events"].asset_id == a]
    why = []
    if sc.evento == 0:
        why.append(f"evento negativo sin recuperar (retorno anormal {pct(ev.car_hoy.min(), 0, True)} desde el evento)")
    if sc.evento > 0.5:
        why.append(f"evento positivo confirmado por el precio ({pct(ev.car_hoy.max(), 0, True)} anormal)")
    if s.vol_12m > HIGH_VOL:
        why.append(f"alta volatilidad ({pct(s.vol_12m, 0)} anual)")
    if sc.riesgo >= 0.7:
        why.append(f"defensivo: volatilidad {pct(s.vol_12m, 0)}, {pct(s.ret_stress, 1, True)} en el episodio de estrés")
    if sc.calidad >= 0.7:
        why.append(f"fundamentales mejorando: EBITDA {pct(s.crec_ebitda, 0, True)}, deuda neta/EBITDA {s.deuda_neta_ebitda:.1f}x".replace(".", ","))
    if s.maxdd_12m > -0.20 and sc.riesgo < 0.7:
        why.append(f"caída máxima contenida ({pct(s.maxdd_12m, 0)} en 12 m)")
    if sc.calidad <= 0.4:
        why.append(f"fundamentales por debajo del grupo: EBITDA {pct(s.crec_ebitda, 0, True)}, utilidad {pct(s.crec_utilidad, 0, True)}")
    action = "Comprar" if d["weights"][a] > 0 else "Evitar" if sc.evento == 0 else "No incluir"
    return action, "; ".join(why) or "sin señal fuerte a favor ni en contra"


def table(df: pd.DataFrame, cls: str = "") -> str:
    return df.to_html(index=False, border=0, classes=f"t {cls}", escape=False)


def client_html(d: dict, check: pd.DataFrame, market: dict) -> str:
    c, sig, w, sc = d["client"], d["signals"], d["weights"], d["scores"]
    ccy, tol, share = c["base_currency"], c["max_drawdown_tolerance_pct"], d["share"]
    held = w[w > 0].sort_values(ascending=False)
    avoid = [a for a in sig.index if reasons(a, d)[0] == "Evitar"]
    names = lambda ix: ", ".join(sig.name[a] for a in ix)
    curve = (1 + d["local"]).cumprod()
    r12, dd12 = curve.iloc[-1] - 1, (curve / curve.cummax() - 1).min()

    alloc = pd.DataFrame({"Activo": [f"Liquidez en {ccy}"] + [sig.name[a] for a in held.index],
                          "Sector · país": ["—"] + [f"{sig.sector[a]} · {sig.country[a]}" for a in held.index],
                          "% del portafolio": [pct(1 - share, 1)] + [pct(share * x, 1) for x in held],
                          f"Por cada {TICKET:,} M {ccy}".replace(",", "."): [f"{(1 - share) * TICKET:,.0f} M".replace(",", ".")] + [f"{share * x * TICKET:,.0f} M".replace(",", ".") for x in held]})
    actions = pd.DataFrame([{"Activo": sig.name[a], "Decisión": f'<span class="pill {reasons(a, d)[0][:3].lower()}">{reasons(a, d)[0]}</span>',
                             "% en renta variable": pct(w[a], 0) if w[a] else "—", "Por qué": reasons(a, d)[1]} for a in sc.score.sort_values(ascending=False).index])
    signals = pd.DataFrame({
        "Activo": sig.name, "Sector": sig.sector, "País": sig.country, "Ret. 12 m": sig.ret_12m.map(lambda x: pct(x, 0, True)),
        "Volatilidad": sig.vol_12m.map(lambda x: pct(x, 0)), "Caída máx.": sig.maxdd_12m.map(lambda x: pct(x, 0)), "Beta": sig.beta.map(lambda x: f"{x:.2f}".replace(".", ",")),
        "En estrés": sig.ret_stress.map(lambda x: pct(x, 1, True)), "EBITDA": sig.crec_ebitda.map(lambda x: pct(x, 0, True)), "Ingresos": sig.crec_ingresos.map(lambda x: pct(x, 0, True)),
        "Deuda neta/EBITDA": sig.deuda_neta_ebitda.map(lambda x: f"{x:.1f}x".replace(".", ",")),
        "Riesgo": sc.riesgo.map(lambda x: f"{x:.2f}".replace(".", ",")), "Calidad": sc.calidad.map(lambda x: f"{x:.2f}".replace(".", ",")), "Evento": sc.evento.map(lambda x: f"{x:.2f}".replace(".", ",")), "Puntaje": sc.score.map(lambda x: f"<b>{x:.2f}</b>".replace(".", ",")),
    }).sort_values("Puntaje", ascending=False)
    ev = d["events"].sort_values("event_date")
    events = pd.DataFrame({"Fecha": ev.event_date.dt.strftime("%Y-%m-%d"), "Activo": ev.asset_id.map(sig.name), "Evento": ev.headline + " (" + ev.severity + ")",
                           "Anormal 10 ruedas": ev.car_10d.map(lambda x: pct(x, 1, True)), "Anormal a hoy": ev.car_hoy.map(lambda x: pct(x, 1, True))})
    chk = pd.DataFrame({"Señal": check["señal"], "Correlación de rangos (IC)": check.ic_medio.map(lambda x: f"{x:+.2f}".replace(".", ",")),
                        "t": check.t.map(lambda x: f"{x:.1f}".replace(".", ",")), "Meses": check.meses})
    sens = pd.DataFrame({"Si cambia…": [s for s, _ in d["sens"]], "Renta variable recomendada": [pct(v, 0) for _, v in d["sens"]],
                         "Cambio": ["—"] + [pct(v - share, 0, True).replace(" %", " pp") for _, v in d["sens"][1:]]})
    num = lambda x: f"{x:,.0f}".replace(",", ".")
    mc = d["mc"]
    mc_table = pd.DataFrame({"#": mc.ranking, "Decisión": mc.decision, "Valor esperado": mc.valor_esperado.map(num), "P10": mc.p10.map(num), "P50": mc.p50.map(num), "P90": mc.p90.map(num),
                             "Prob. de perder capital": mc.prob_perdida.map(lambda x: pct(x, 0)), "Prob. de romper el mandato": mc.prob_romper_mandato.map(lambda x: pct(x, 0)),
                             "Caída máx. mediana": mc.caida_max_mediana.map(lambda x: pct(x, 0)),
                             "Mandato": mc.cumple_mandato.map(lambda ok: '<span class="pill com">Cumple</span>' if ok else '<span class="pill evi">Rompe</span>')})
    pw = PILLARS[c["client_id"]]
    mandate = [
        (f"Caída máxima tolerada {tol} % en {c['horizon_months']} meses", f"probabilidad de romperla ≤ {pct(MAX_BREACH, 0)} con {pct(share, 0)} en acciones (vs {pct(d['p_naive'], 0)} si se invierte todo por partes iguales)"),
        (c["constraint"], f"{d['n_ok']:,} de {d['n_grid']:,} portafolios posibles la cumplen; el elegido es el de más evidencia por unidad de riesgo".replace(",", ".")),
        (f"Liquidez {c['liquidity_need'].lower()}", f"el activo menos líquido transa USD {sig.adv_usd.min() / 1e6:,.0f} M al día: la posición se deshace en una rueda".replace(",", ".")),
        (f"Moneda base {ccy}", "todo el riesgo se mide en la moneda del cliente" + ("" if ccy == "USD" else f" (el USD/{ccy} aporta {pct(d['fx_vol'], 1)} de volatilidad anual y no amortigua: correlación ≈ 0 con el mercado)")),
    ]
    return f"""
<section class="client" id="{c['client_id']}">
  <div class="hero">
    <div class="eyebrow">{c['client_id']} · {c['profile_name']} · {c['priority']} · horizonte {c['horizon_months']} meses · riesgo {c['risk_tolerance']}</div>
    <h1>Invertir <b>{pct(share, 0)}</b> en una canasta defensiva de renta variable y mantener <b>{pct(1 - share, 0)}</b> en liquidez en {ccy}.</h1>
    <p>Comprar {names(held.index)}. Evitar {names(avoid) or "—"}. Con todo invertido, la probabilidad de violar la caída máxima de {tol} % es {pct(d['p_naive'], 0)}.</p>
  </div>
  <div class="tiles">
    <div class="tile"><span>Renta variable recomendada</span><b>{pct(share, 0)}</b><small>el resto en liquidez en {ccy}</small></div>
    <div class="tile"><span>Prob. de romper el mandato</span><b>{pct(d['p_naive'], 0)} → ≤ {pct(MAX_BREACH, 0)}</b><small>todo invertido por igual → recomendado</small></div>
    <div class="tile"><span>Episodio de estrés feb-2026</span><b>{pct(d['naive_stress'], 1)} → {pct(d['port_stress'], 1)}</b><small>misma comparación; la canasta sola: {pct(d['mix_stress'], 1)}</small></div>
    <div class="tile"><span>Portafolios que cumplen el mandato</span><b>{f"{d['n_ok']:,} / {d['n_grid']:,}".replace(",", ".")}</b><small>evaluados uno por uno</small></div>
  </div>

  <h2><i>1</i> ¿Qué está ocurriendo?</h2>
  <p class="lead">El mercado cayó {pct(market['mkt'], 0)} en 12 meses con un episodio de estrés en febrero de 2026, pero la dispersión es enorme: medido en {ccy}, de {pct(r12.max(), 0, True)} ({sig.name[r12.idxmax()]}) a {pct(r12.min(), 0, True)} ({sig.name[r12.idxmin()]}). Ningún activo cayó menos de {pct(-dd12.max(), 0)} desde su pico: el universo completo es más riesgoso que el mandato del cliente.</p>
  {chart_prices(d)}

  <h2><i>2</i> ¿Qué datos o señales lo explican?</h2>
  <p class="lead">Tres pilares de evidencia por activo: <b>riesgo</b> (volatilidad, caída máxima, beta, comportamiento en estrés), <b>calidad</b> (crecimiento de ingresos y EBITDA, margen, apalancamiento) y <b>eventos</b> (reacción anormal del precio). Pesos para este cliente: riesgo {pct(pw['riesgo'], 0)}, calidad {pct(pw['calidad'], 0)}, eventos {pct(pw['evento'], 0)}. El momentum de precio se deja fuera a propósito: en estos datos no predice nada; la volatilidad sí persiste.</p>
  <div class="grid2"><div><h3>Precio vs fundamentales: lo que cayó no es lo que se deterioró</h3>{chart_divergence(d)}</div>
  <div><h3>¿Qué señal predice? Prueba sobre la historia 2020–2025</h3>{table(chk)}<h3>Eventos: el mercado no ha perdonado los choques negativos</h3>{table(events, "nw")}</div></div>
  <h3>Señales por activo (pilares de 0 a 1; más alto es mejor)</h3><div class="scroll">{table(signals, "num")}</div>

  <h2><i>3</i> ¿Qué significa para {c['profile_name']}?</h2>
  <div class="grid2"><div><h3>Cuánta renta variable soporta el mandato</h3>{chart_frontier(d)}</div>
  <div><h3>Mandato del cliente, punto por punto</h3><ul class="check">{''.join(f'<li><b>{a}</b><br>{b}</li>' for a, b in mandate)}</ul></div></div>

  <h2><i>4</i> ¿Qué debería hacer?</h2>
  <div class="grid2"><div><h3>Portafolio recomendado hoy</h3>{table(alloc)}</div>
  <div><h3>El elegido entre todos los portafolios que cumplen el mandato</h3>{chart_cloud(d)}</div></div>
  <h3>Decisión por activo</h3>{table(actions)}

  <h3>Simulación Monte Carlo: {num(MC_PATHS)} futuros de {c['horizon_months']} meses para cada decisión alternativa</h3>
  <p class="lead">Cada decisión se enfrenta a los mismos {num(MC_PATHS)} futuros simulados (bootstrap por bloques de la historia 2020–2025 más el USD/{ccy}), y se ordena como lo haría un comité: primero las que cumplen el mandato, luego por valor esperado. Las apuestas de todo invertido prometen más valor esperado, pero su P10 destruye entre un tercio y la mitad del capital y rompen el mandato en prácticamente todos los futuros.</p>
  {chart_montecarlo(d)}
  <div class="scroll">{table(mc_table, "mc")}</div>
  <p class="lead" style="font-size:12.5px">Supuestos solo de esta simulación: retorno esperado de cada activo = tasa libre de riesgo ({pct(d['rf'], 1)}, bono de EE. UU. a 10 años del dataset) + beta × prima de riesgo de {pct(ERP, 0)}; la liquidez rinde la tasa libre de riesgo. El tamaño de la sección 3 es más conservador a propósito: no supone retorno alguno. Valores por cada {num(TICKET)} M {ccy}.</p>

  <h2><i>5</i> ¿Qué riesgo, supuesto o cambio modificaría la recomendación?</h2>
  <div class="grid2"><div><h3>Sensibilidad del tamaño de la posición</h3>{table(sens)}</div>
  <div><h3>Disparadores de revisión y supuestos</h3><ul class="check">
    <li><b>Régimen de riesgo pasa a «Stress»</b><br>recalcular de inmediato: el tamaño baja como muestra la tabla.</li>
    <li><b>Evento de severidad alta sobre una posición</b><br>en esta muestra los choques negativos no se han recuperado (Pacifica {pct(market['car_a02'], 0, True)}, Sierra {pct(market['car_a07'], 0, True)} anormal a hoy): salir primero, reevaluar después.</li>
    <li><b>Supuesto: la liquidez rinde 0 % y no cae</b><br>conservador; con tasa positiva en {ccy} el margen es mayor.</li>
    <li><b>Supuesto: no proyectamos retornos</b><br>12 meses no alcanzan para estimarlos y el momentum no predice; decidimos con riesgo, calidad y eventos.</li>
    <li><b>Dato: dos fuentes de precios no concilian</b><br>el archivo intradía es otra trayectoria desde ago-2025 (correlación {market['src_corr']}); usamos el diario para decidir y el intradía solo como historia de riesgo, y gobierna el escenario más exigente.</li>
    <li><b>Parámetros de juicio</b><br>alta volatilidad = más de {pct(HIGH_VOL, 0)} anual; tope por emisor {pct(CAP, 0)}; posición mínima {pct(MIN_POS, 0)}; confianza {pct(1 - MAX_BREACH, 0)}. Todos viven como constantes al inicio de <code>decision.py</code>.</li></ul></div></div>
</section>"""


CSS = """
:root{--ink:#0b0b0b;--muted:#52514e;--line:#e6e5e0;--bg:#fcfcfb;--card:#fff;--blue:#2a78d6}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 Inter,system-ui,sans-serif}
header{position:sticky;top:0;z-index:9;background:var(--bg);border-bottom:1px solid var(--line);padding:12px 32px;display:flex;gap:16px;align-items:center;flex-wrap:wrap}
header strong{font-size:15px}header span{color:var(--muted);font-size:13px}nav{margin-left:auto;display:flex;gap:6px}
nav button{border:1px solid var(--line);background:var(--card);padding:7px 14px;border-radius:999px;cursor:pointer;font:inherit;font-size:13px;color:var(--muted)}
nav button.on{background:var(--ink);color:#fff;border-color:var(--ink)}
main{max-width:1240px;margin:0 auto;padding:8px 32px 64px}.client{display:none}.client.on{display:block}
.hero{padding:28px 0 8px}.eyebrow{color:var(--muted);font-size:13px;letter-spacing:.02em}
h1{font-size:30px;line-height:1.2;font-weight:600;margin:8px 0;max-width:30ch;letter-spacing:-.01em}h1 b{color:var(--blue)}.hero p{color:var(--muted);max-width:90ch;margin:0}
.tiles{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:20px 0 8px}.tile{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px 16px}
.tile span{display:block;color:var(--muted);font-size:12.5px}.tile b{display:block;font-size:24px;font-weight:600;margin:2px 0;letter-spacing:-.01em}.tile small{color:var(--muted);font-size:12px}
h2{font-size:20px;margin:44px 0 6px;padding-top:20px;border-top:1px solid var(--line);font-weight:600}h2 i{font-style:normal;display:inline-grid;place-items:center;width:26px;height:26px;border-radius:50%;background:var(--ink);color:#fff;font-size:13px;margin-right:8px;vertical-align:3px}
h3{font-size:13.5px;margin:18px 0 6px;font-weight:600}.lead{color:var(--muted);max-width:110ch;margin:0 0 8px}
.grid2{display:grid;grid-template-columns:1fr 1fr;gap:28px;align-items:start}.grid2>div{min-width:0}.t.nw td:first-child{white-space:nowrap}.scroll{overflow-x:auto}
table.t{border-collapse:collapse;width:100%;font-size:13px;font-variant-numeric:tabular-nums}.t th{text-align:left;color:var(--muted);font-weight:500;border-bottom:1px solid var(--line);padding:6px 8px;white-space:nowrap}
.t td{padding:6px 8px;border-bottom:1px solid #f0efeb;vertical-align:top}.t.num td:nth-child(n+4),.t.num th:nth-child(n+4){text-align:right}.t.mc td:nth-child(n+3),.t.mc th:nth-child(n+3){text-align:right}
.pill{padding:2px 9px;border-radius:999px;font-size:12px;font-weight:600;white-space:nowrap}.pill.com{background:#e3f0ff;color:#15509a}.pill.evi{background:#fde5e4;color:#a02221}.pill.no{background:#efeeea;color:var(--muted)}
ul.check{list-style:none;padding:0;margin:0}ul.check li{padding:9px 0 9px 26px;border-bottom:1px solid #f0efeb;position:relative;color:var(--muted);font-size:13.5px}ul.check li b{color:var(--ink)}ul.check li:before{content:"✓";position:absolute;left:2px;color:var(--blue);font-weight:700}
details{margin-top:40px;color:var(--muted)}summary{cursor:pointer;font-weight:600;color:var(--ink)}
@media(max-width:900px){.grid2,.tiles{grid-template-columns:1fr}main,header{padding-left:16px;padding-right:16px}h1{font-size:24px}}
"""

JS = """
function show(id){document.querySelectorAll('.client').forEach(s=>s.classList.toggle('on',s.id===id));
document.querySelectorAll('nav button').forEach(b=>b.classList.toggle('on',b.dataset.id===id));
document.querySelectorAll('#'+id+' .js-plotly-plot').forEach(p=>Plotly.Plots.resize(p));try{localStorage.setItem('client',id)}catch(e){}}
let start='%s';try{start=localStorage.getItem('client')||start}catch(e){};show(start);
"""


def render(out: dict, focus: str = "CL_02", path: Path = ROOT / "dashboard" / "index.html") -> Path:
    con, ds = out["con"], out["decisions"]
    ev = con.sql("select asset_id, min(car_hoy) c from event_signals group by 1").df().set_index("asset_id").c
    market = {"mkt": con.sql("select exp(sum(ln(1 + market_factor))) - 1 from macro").fetchone()[0], "car_a02": ev.get("VF_A02"), "car_a07": ev.get("VF_A07"),
              "src_corr": con.sql("select regexp_extract(regla, '= ([-0-9.]+)', 1) from dq where problema like '%NO concilian%'").fetchone()[0].replace(".", ",")}
    today = con.sql("select max(date) from prices").fetchone()[0]
    stress = con.sql("select date from macro where risk_regime = 'Stress' order by 1").df().date
    for d in ds.values():
        d["stress_dates"] = [stress.iloc[0], stress.iloc[-1]]
    dq = con.sql("select problema as Problema, filas as Filas, regla as 'Regla aplicada' from dq").df()
    buttons = "".join(f'<button data-id="{k}" onclick="show(\'{k}\')">{d["client"]["profile_name"]} · {d["client"]["base_currency"]}</button>' for k, d in ds.items())
    html = f"""<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Decisión de inversión</title><style>{CSS}</style><script>{get_plotlyjs()}</script></head><body>
<header><strong>Decisión de inversión</strong><span>Corte de datos: {today:%Y-%m-%d} · 8 activos · Python + SQL (DuckDB) · reproducible con <code>make decision</code></span><nav>{buttons}</nav></header>
<main>{''.join(client_html(d, out['check'], market) for d in ds.values())}
<details><summary>Calidad de datos: {len(dq)} problemas detectados y corregidos con regla explícita (sql/01_limpieza.sql)</summary>{table(dq)}</details></main>
<script>{JS % focus}</script></body></html>"""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(html, encoding="utf-8")
    return path


def deck_images(out: dict, focus: str = "CL_02") -> None:
    """Static versions of the three key charts for the Marp deck (deck/img/*.png)."""
    import matplotlib.pyplot as plt

    from hack import plots

    plots.setup()
    d = out["decisions"][focus]
    sig, w, ccy = d["signals"], d["weights"], d["client"]["base_currency"]
    held = list(w[w > 0].sort_values(ascending=False).index)
    short = sig.name.str.split().str[0]

    fig, ax = plt.subplots()
    curve = (1 + d["usd"]).cumprod() * 100
    for a in curve.columns:
        on = a in held
        ax.plot(curve.index, curve[a], color=SERIES[held.index(a)] if on else GRAY, lw=2 if on else 1, zorder=3 if on else 2)
    y_prev = -1e9
    for a in curve.iloc[-1].sort_values().index:
        y_prev = y = max(curve[a].iloc[-1], y_prev + 4.5)
        ax.annotate(f" {short[a]} {pct(curve[a].iloc[-1] / 100 - 1, 0, True)}", (curve.index[-1], y), fontsize=8, color=INK if a in held else MUTED, va="center")
    ax.axvspan(*d["stress_dates"], color=RED, alpha=0.12, lw=0)
    ax.set(title=f"12 meses: de {pct(sig.ret_12m.max(), 0, True)} a {pct(sig.ret_12m.min(), 0, True)}, y nadie cayó menos de {pct(-sig.maxdd_12m.max(), 1)} desde su pico",
           ylabel="Valor en USD (inicio = 100); en color, lo que se compra")
    ax.margins(x=0.12)
    plots.save(fig, "precios")

    fig, ax = plt.subplots()
    ax.axhline(0, color=GRAY, lw=1), ax.axvline(0, color=GRAY, lw=1)
    ax.scatter(sig.crec_ebitda * 100, sig.ret_12m * 100, s=110, color=[BLUE if w[a] > 0 else GRAY for a in sig.index], edgecolor="white", lw=1.5, zorder=3)
    for a in sig.index:
        ax.annotate(short[a], (sig.crec_ebitda[a] * 100, sig.ret_12m[a] * 100), xytext=(0, 9), textcoords="offset points", ha="center", fontsize=9)
    ax.set(title="Lo que cayó de precio no es lo que se deterioró", xlabel="Crecimiento EBITDA, últimos 4 trimestres vs 4 anteriores (%)", ylabel="Retorno del precio 12 m (%)")
    plots.save(fig, "divergencia")

    fig, ax = plt.subplots()
    ax.plot(d["shares"] * 100, d["p_base"] * 100, color=BLUE, lw=2, label="Riesgo de los últimos 12 meses")
    ax.plot(d["shares"] * 100, d["p_hist"] * 100, color=ORANGE, lw=2, label="Riesgo de la historia larga 2020–2025")
    ax.axhline(MAX_BREACH * 100, color=MUTED, ls=":", lw=1)
    ax.annotate(f"límite aceptado {pct(MAX_BREACH, 0)}", (100, MAX_BREACH * 100), ha="right", va="bottom", fontsize=9, color=MUTED)
    p = max(np.interp(d["share"], d["shares"], d["p_base"]), np.interp(d["share"], d["shares"], d["p_hist"])) * 100
    ax.scatter([d["share"] * 100], [p], s=120, color=INK, edgecolor="white", lw=2, zorder=4)
    ax.annotate(f"  Recomendado: {pct(d['share'], 0)}", (d["share"] * 100, p), va="top", fontsize=10, fontweight="bold")
    ax.set(title=f"Cuánta renta variable soporta un mandato de caída máxima {d['client']['max_drawdown_tolerance_pct']} %", xlabel="% del portafolio en renta variable",
           ylabel="Probabilidad de romper el mandato (%)")
    ax.legend(loc="center right")
    plots.save(fig, "frontera")
