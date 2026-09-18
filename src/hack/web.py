"""Aggregate the Value Finders files into web/data.js for the landing and the chatbot.

uv run python -m hack.web data/dataset_start web/data.js
"""

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from hack import clean


def ids(s: pd.Series) -> pd.Series:
    """'VF-A1' | 'VFA01' | 'VF_A6' -> 'VF_A01'; 'ISS01' -> 'ISS_01'."""
    return s.str.replace(r"^VF[-_]?A0?(\d)$", r"VF_A0\1", regex=True).str.replace(
        r"^ISS[-_]?0?(\d)$", r"ISS_0\1", regex=True
    )


def prices(raw: pd.DataFrame) -> pd.DataFrame:
    """Daily closes with fixed ids, mixed dates (US mm/dd), x100 typos and duplicates removed."""
    px = raw.assign(
        asset_id=ids(raw.asset_id.astype(str)),
        date=pd.to_datetime(raw.date, format="mixed", dayfirst=False),
        close=clean.money(raw.close.astype(str)),
    ).dropna(subset=["close"])
    med = px.groupby("asset_id").close.transform("median")
    # ponytail: >5x the asset median is a missing decimal point; fine while prices stay in one range
    px["close"] = px.close.where(px.close < 5 * med, px.close / 100)
    return px.drop_duplicates(["asset_id", "date"], keep="last").sort_values(["asset_id", "date"])[
        ["date", "asset_id", "close"]
    ].reset_index(drop=True)


def stats(close: pd.Series) -> dict:
    r = close.pct_change().dropna()
    return {
        "retorno_pct": round((close.iloc[-1] / close.iloc[0] - 1) * 100, 1),
        "vol_anual_pct": round(r.std() * np.sqrt(252) * 100, 1),
        "max_drawdown_pct": round((close / close.cummax() - 1).min() * 100, 1),
    }


# Teammate's CL_03 model portfolio (deck Value_Funders_Diversificacion_Regional_v4, slide 7)
TEAM_CL03 = {"VF_A05": 0.35, "VF_A04": 0.30, "VF_A08": 0.20, "VF_A01": 0.15}


def team_portfolio(con, dec) -> dict:
    """The validation the teammate's deck asks for next: correlations, Monte Carlo sizing and USD/PEN sensitivity."""
    w = pd.Series(TEAM_CL03)
    ret = con.sql("select date, asset_id, ret from returns").df().pivot(index="date", columns="asset_id", values="ret").sort_index().fillna(0).iloc[1:]
    mac = con.sql("select distinct date, fx_pen, risk_regime from returns").df().set_index("date").sort_index()
    pen = mac.fx_pen.reindex(ret.index).fillna(0)
    hist = con.sql(f"select date, asset_id, close from prices_hist where date < '{dec.HIST_END}'").df()
    hist = hist.pivot(index="date", columns="asset_id", values="close").sort_index().pct_change().iloc[1:][ret.columns]
    wv = w.reindex(ret.columns).fillna(0).to_numpy()
    usd, local, long = ret.to_numpy() @ wv, ((1 + ret).mul(1 + pen, axis=0) - 1).to_numpy() @ wv, hist.to_numpy() @ wv
    tol, months, shares = 0.15, 24, np.round(np.arange(0, 1.0001, 0.05), 2)
    curve = lambda r, fx: np.maximum(dec.breach_prob(r, tol, months, shares), dec.breach_prob(long, tol, months, shares, fx=fx))
    p, p_hedged = curve(local, pen.to_numpy()), curve(usd, None)
    share = float(shares[p <= dec.MAX_BREACH].max())
    stress = (mac.risk_regime.reindex(ret.index) == "Stress").to_numpy()
    episode = lambda r: round(float(np.prod(1 + r[stress]) - 1), 4)
    return {
        "pesos": TEAM_CL03,
        "correlaciones": ret[w.index].corr().round(2).to_dict(),
        "vol_cartera": round(float(usd.std() * np.sqrt(252)), 3),
        "vol_promedio": round(float((ret[w.index].std() * np.sqrt(252) * w).sum()), 3),
        "p_todo_invertido": round(float(p[-1]), 3),
        "renta_variable": share,
        "renta_variable_cubierta": float(shares[p_hedged <= dec.MAX_BREACH].max()),
        "curva": {"rv": shares.tolist(), "p": p.round(3).tolist()},
        "caida_12m": {"todo": round(dec.max_drawdown(local), 4), "tamano": round(dec.max_drawdown(share * local), 4)},
        "estres": {"todo": episode(local), "tamano": episode(share * local)},
    }


def simulation(src: Path) -> dict:
    """Engine output (hack.decision) the page needs: breach curve, daily returns to resample, and the comparison."""
    from hack import decision as dec

    out = dec.run(src)
    regime = out["con"].sql("select distinct date, risk_regime from returns").df().set_index("date").risk_regime
    clients = {}
    for cid, x in out["decisions"].items():
        mix, naive = x["mix_ret"].to_numpy(), x["naive_ret"].to_numpy()
        stress = (regime.reindex(x["mix_ret"].index) == "Stress").to_numpy()
        strict = np.maximum(x["p_base"], x["p_hist"])  # the engine sizes on the worse of its two risk histories
        p_at = lambda s: float(strict[np.isclose(x["shares"], s)][0])
        row = lambda p, r: {"p": round(p, 4), "estres": round(float(np.prod(1 + r[stress]) - 1), 4), "caida_12m": round(dec.max_drawdown(r), 4)}
        clients[cid] = {
            "renta_variable": x["share"],
            "pesos": {a: round(float(w), 2) for a, w in x["weights"].items() if w > 0},
            "curva": {"rv": x["shares"].tolist(), "p": strict.round(4).tolist()},
            "sensibilidad": [[k, v] for k, v in x["sens"]],
            "retornos_mix": mix.round(6).tolist(),
            "retornos_partes_iguales": naive.round(6).tolist(),
            "comparacion": {
                "todo_invertido": row(x["p_naive"], naive),
                # ponytail: "standard conservative model" = 30 % equity in the same basket; an assumption, stated on the page
                "modelo_30": row(p_at(0.30), 0.30 * mix),
                "nosotros": row(p_at(x["share"]), x["share"] * mix),
            },
        }
        clients[cid]["portafolios"] = {"evaluados": x["n_grid"], "cumplen_mandato": x["n_ok"]}
    con = out["con"]
    market = []  # same definitions as the team's Databricks query: lags in trading days, 20d vol annualised
    for aid, g in con.sql("select asset_id, close from prices order by asset_id, date").df().groupby("asset_id"):
        c = g.close.reset_index(drop=True)
        market.append({
            "asset_id": aid,
            "ret_20d": round(100 * (c.iloc[-1] / c.iloc[-21] - 1), 2),
            "ret_60d": round(100 * (c.iloc[-1] / c.iloc[-61] - 1), 2),
            "vol_20d": round(float(c.pct_change().tail(20).std() * np.sqrt(252) * 100), 2),
            "caida_actual": round(100 * (c.iloc[-1] / c.max() - 1), 2),
        })
    coverage = con.sql("""
        select 'Mercado' fuente, count(*) n from prices union all select 'Macro', count(*) from macro
        union all select 'Fundamentales', count(*) from fundamentals union all select 'Eventos', count(*) from events""").df()
    return {
        "cartera_equipo_cl03": team_portfolio(con, dec),
        "mercado": sorted(market, key=lambda m: -m["ret_60d"]),
        "cobertura": dict(zip(coverage.fuente, coverage.n.astype(int))),
        "trayectorias": 2000, "bloque": 10, "max_prob": dec.MAX_BREACH, "clientes": clients,
        "senales": out["check"].round(3).to_dict("records"),
        "calidad_datos": con.sql("select * from dq").df().to_dict("records"),
        "eventos_impacto": con.sql("select * from event_signals").df().round(4).astype({"event_date": str}).to_dict("records"),
    }


def export(src: Path, out: Path) -> dict:
    def rd(name: str) -> pd.DataFrame:
        return pd.read_csv(src / name, dtype=str, encoding="utf-8-sig")

    px = prices(rd("01_market_prices_raw.csv"))
    ref = rd("04_asset_reference.csv")
    wide = px.pivot(index="date", columns="asset_id", values="close").ffill()
    weekly = wide.resample("W-FRI").last()

    assets = []
    for a in ref.to_dict("records"):
        c = wide[a["asset_id"]].dropna()
        assets.append({**a, "ultimo_cierre": round(c.iloc[-1], 2), **stats(c)})

    macro = rd("02_macro_raw.csv").assign(date=lambda d: pd.to_datetime(d.date, format="mixed"))
    macro = macro.drop_duplicates("date", keep="last").set_index("date").sort_index()
    for c in ["usd_cop", "us_10y_yield"]:
        macro[c] = pd.to_numeric(macro[c], errors="coerce")
    mw = macro[["usd_cop", "us_10y_yield"]].resample("W-FRI").last().ffill()

    fu = rd("03_fundamentals_raw.csv").assign(
        issuer_id=lambda d: ids(d.issuer_id),
        period_end=lambda d: pd.to_datetime(d.period_end, errors="coerce"),
    ).dropna(subset=["period_end"])
    for c in ["revenue_usd_m", "ebitda_usd_m", "debt_usd_m", "cash_usd_m"]:
        fu[c] = clean.money(fu[c])
    last = fu.sort_values("period_end").drop_duplicates("issuer_id", keep="last")
    fundamentals = [
        {
            "issuer_id": r.issuer_id,
            "trimestre": r.period_end.date().isoformat(),
            "margen_ebitda_pct": round(r.ebitda_usd_m / r.revenue_usd_m * 100, 1),
            # ponytail: quarterly EBITDA x4 as annual proxy; use a true LTM sum if the pitch leans on it
            "deuda_neta_ebitda": round((r.debt_usd_m - r.cash_usd_m) / (r.ebitda_usd_m * 4), 2),
        }
        for r in last.itertuples()
    ]

    data = {
        "periodo": [wide.index.min().date().isoformat(), wide.index.max().date().isoformat()],
        "activos": assets,
        "serie_base100": {
            "fechas": [d.date().isoformat() for d in weekly.index],
            **{a: (weekly[a] / wide[a].dropna().iloc[0] * 100).round(1).tolist() for a in weekly.columns},
        },
        "macro_semanal": {
            "fechas": [d.date().isoformat() for d in mw.index],
            "usd_cop": mw.usd_cop.round(0).tolist(),
            "us_10y": mw.us_10y_yield.round(2).tolist(),
        },
        "regimen_riesgo_dias": macro.risk_regime.value_counts().to_dict(),
        "fundamentales": fundamentals,
        "eventos": rd("06_events.csv").to_dict("records"),
        "perfiles_cliente": rd("05_client_profiles.csv").to_dict("records"),
        "simulacion": simulation(src),
    }
    out.write_text("window.DATA = " + json.dumps(data, ensure_ascii=False, default=float) + ";\n")  # a script tag loads over file://, fetch does not
    return data


if __name__ == "__main__":
    src = Path(sys.argv[1] if len(sys.argv) > 1 else "data/dataset_start")
    out = Path(sys.argv[2] if len(sys.argv) > 2 else "web/data.js")
    out.parent.mkdir(parents=True, exist_ok=True)
    d = export(src, out)
    print(f"{out}: {len(d['activos'])} activos, {d['periodo'][0]} → {d['periodo'][1]}")
