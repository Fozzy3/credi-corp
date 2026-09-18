"""Aggregate the Value Finders files into web/data.json for the landing and the chatbot.

uv run python -m hack.web data/dataset_start web/data.json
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
    }
    out.write_text(json.dumps(data, ensure_ascii=False, indent=1, default=float))
    return data


if __name__ == "__main__":
    src = Path(sys.argv[1] if len(sys.argv) > 1 else "data/dataset_start")
    out = Path(sys.argv[2] if len(sys.argv) > 2 else "web/data.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    d = export(src, out)
    print(f"{out}: {len(d['activos'])} activos, {d['periodo'][0]} → {d['periodo'][1]}")
