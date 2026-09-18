"""From raw files to an investment decision per client: SQL cleaning + signals (DuckDB), mandate-aware mix, drawdown sizing.

CLI:  uv run python -m hack.decision            # writes data/processed/*.csv and dashboard/index.html
"""

from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data" / "dataset_start"
HIST_END = "2025-08-01"  # from here on the intraday file is a different simulated path: it does not reconcile with the daily file

# Every judgement call lives here, visible, so the jury can argue with a number instead of with the code.
HIGH_VOL = 0.30  # annualised vol above which an asset counts as "alta volatilidad" (CL_02 constraint)
CAP = 0.30  # prudential cap per issuer inside the equity sleeve
MAX_BREACH = 0.20  # accepted probability of breaching the client's max drawdown over the horizon
MIN_POS = 0.10  # a position is either 0 or at least this: no 5 % crumbs the advisor cannot explain
STRESS_VOL = 1.5  # "stress persists" scenario: daily returns scaled by this
ERP = 0.05  # Monte Carlo only: assumed equity risk premium; expected return of an asset = risk-free + beta x ERP
MC_PATHS = 10_000
EVENT_MIN_CAR = 0.02  # |abnormal return| below this = the market shrugged, the event is neutral
SEVERITY = {"High": 0.5, "Medium": 0.25, "Low": 0.1}
FX = {"USD": None, "COP": "fx_cop", "PEN": "fx_pen"}
PILLARS = {  # weight of each evidence pillar by client priority
    "CL_01": {"calidad": 0.6, "riesgo": 0.2, "evento": 0.2},  # crecimiento de capital
    "CL_02": {"calidad": 0.3, "riesgo": 0.5, "evento": 0.2},  # preservación + crecimiento moderado
    "CL_03": {"calidad": 0.4, "riesgo": 0.4, "evento": 0.2},  # diversificación geográfica
}


def build(data_dir: str | Path = DATA) -> duckdb.DuckDBPyConnection:
    """Run sql/01_limpieza.sql and sql/02_senales.sql over data_dir; returns the connection with every table."""
    con = duckdb.connect()
    for f in ("01_limpieza.sql", "02_senales.sql"):
        con.execute((ROOT / "sql" / f).read_text().replace("{d}", str(data_dir)))
    return con


def max_drawdown(ret: np.ndarray) -> float:
    """Worst peak-to-trough loss of a daily return series (<= 0)."""
    curve = np.concatenate([[1.0], np.cumprod(1 + ret)])
    return float((curve / np.maximum.accumulate(curve) - 1).min())


def weight_grid(n: int, step: float = 0.05, cap: float = CAP) -> np.ndarray:
    """Every long-only portfolio of n assets in `step` increments with no weight above `cap`."""
    units, top = round(1 / step), round(cap / step)
    head = np.indices((top + 1,) * (n - 1)).reshape(n - 1, -1).T
    last = units - head.sum(axis=1)
    keep = (last >= 0) & (last <= top)
    return np.column_stack([head[keep], last[keep]]) * step


def feasible(w: np.ndarray, meta: pd.DataFrame, client_id: str) -> np.ndarray:
    """Client mandate as a boolean mask over portfolios (rows of w). meta: sector, country, high_vol per asset."""
    by = lambda col: np.column_stack([w[:, (meta[col] == v).to_numpy()].sum(axis=1) for v in meta[col].unique()])
    if client_id == "CL_01":  # Máx. 45% en un solo sector
        return by("sector").max(axis=1) <= 0.45 + 1e-9
    if client_id == "CL_02":  # Máx. 25% en activos de alta volatilidad
        return w[:, meta.high_vol.to_numpy()].sum(axis=1) <= 0.25 + 1e-9
    if client_id == "CL_03":  # Al menos 3 países y 3 sectores (posiciones >= 10 % para que cuenten)
        return ((by("country") >= 0.10 - 1e-9).sum(axis=1) >= 3) & ((by("sector") >= 0.10 - 1e-9).sum(axis=1) >= 3)
    raise ValueError(f"no mandate rule for {client_id}")


def breach_prob(port_ret, tol, months, shares, fx=None, n_paths=2000, block=10, seed=7) -> np.ndarray:
    """P(max drawdown worse than tol over the horizon) for each equity share; the rest sits in base-currency liquidity at 0 %.

    Block bootstrap of the mix's own daily returns, demeaned: no expected return is assumed, only risk is measured.
    fx: optional daily FX returns sampled independently (used when the return history has no FX of its own).
    """
    rng = np.random.default_rng(seed)
    days, k = months * 21, -(-months * 21 // block)

    def paths(x):
        x = np.asarray(x, float)
        x = x[~np.isnan(x)]
        x = x - x.mean()
        start = rng.integers(0, len(x) - block + 1, (n_paths, k))
        return x[start[:, :, None] + np.arange(block)].reshape(n_paths, -1)[:, :days]

    r = paths(port_ret)
    if fx is not None:
        r = (1 + r) * (1 + paths(fx)) - 1
    out = []
    for s in shares:
        curve = np.cumprod(1 + s * r, axis=1)
        dd = (curve / np.maximum.accumulate(np.maximum(curve, 1), axis=1) - 1).min(axis=1)
        out.append((dd < -tol).mean())
    return np.array(out)


def equity_share(shares: np.ndarray, probs: np.ndarray, max_prob: float = MAX_BREACH) -> float:
    """Largest equity share whose breach probability stays within max_prob."""
    ok = shares[probs <= max_prob]
    return float(ok.max()) if len(ok) else 0.0


def montecarlo(ret, fx, drift, decisions, tol, months, liq_yield, n_paths=MC_PATHS, block=10, seed=42, ticket=1000) -> pd.DataFrame:
    """Rank alternative decisions by simulating the horizon: value of `ticket`, P10/P50/P90, P(loss), P(breaching the mandate).

    ret: days x assets daily returns; only their risk is used (demeaned) and `drift` (annual, per asset) is put back explicitly.
    decisions: name -> (weights inside the equity sleeve, equity share); the rest earns liq_yield in base currency.
    Every decision sees the same simulated paths, so differences between rows are the decision, not the dice.
    """
    rng = np.random.default_rng(seed)
    days, k = months * 21, -(-months * 21 // block)
    ret = np.nan_to_num(np.asarray(ret, float))
    ret = ret - ret.mean(axis=0) + np.asarray(drift) / 252
    idx = (rng.integers(0, len(ret) - block + 1, (n_paths, k))[:, :, None] + np.arange(block)).reshape(n_paths, -1)[:, :days]
    fxp = 0.0
    if fx is not None:
        f = np.nan_to_num(np.asarray(fx, float))
        f = f - f.mean()
        fxp = f[(rng.integers(0, len(f) - block + 1, (n_paths, k))[:, :, None] + np.arange(block)).reshape(n_paths, -1)[:, :days]]
    rows = []
    for name, (w, share) in decisions.items():
        r = share * ((1 + (ret @ w)[idx]) * (1 + fxp) - 1) + (1 - share) * liq_yield / 252
        curve = np.cumprod(1 + r, axis=1)
        dd = (curve / np.maximum.accumulate(np.maximum(curve, 1), axis=1) - 1).min(axis=1)
        end = curve[:, -1] * ticket
        rows.append({"decision": name, "renta_variable": share, "valor_esperado": end.mean(), "p10": np.percentile(end, 10), "p50": np.percentile(end, 50),
                     "p90": np.percentile(end, 90), "prob_perdida": (end < ticket).mean(), "prob_romper_mandato": (dd < -tol).mean(), "caida_max_mediana": np.median(dd)})
    out = pd.DataFrame(rows)
    out["cumple_mandato"] = out.prob_romper_mandato <= MAX_BREACH
    out = out.sort_values(["cumple_mandato", "valor_esperado"], ascending=False).reset_index(drop=True)
    out.insert(0, "ranking", out.index + 1)
    return out


def scores(sig: pd.DataFrame, events: pd.DataFrame) -> pd.DataFrame:
    """Three evidence pillars in [0, 1] per asset. Price momentum is left out on purpose: it has no predictive power here."""
    rank = lambda s: s.rank() / len(s)
    out = pd.DataFrame(index=sig.index)
    out["riesgo"] = pd.concat([rank(-sig.vol_12m), rank(sig.maxdd_12m), rank(sig.ret_stress), rank(-sig.beta)], axis=1).mean(axis=1)
    out["calidad"] = pd.concat(
        [rank(sig.crec_ingresos), rank(sig.crec_ebitda), rank(sig.delta_margen), rank(-sig.deuda_neta_ebitda)], axis=1
    ).mean(axis=1)
    hit = events[events.car_10d.abs() >= EVENT_MIN_CAR]
    impact = (np.sign(hit.car_10d) * hit.severity.map(SEVERITY)).groupby(hit.asset_id).sum()
    out["evento"] = (0.5 + impact.reindex(sig.index).fillna(0)).clip(0, 1)
    return out


def signal_check(con) -> pd.DataFrame:
    """Do price signals predict anything? Monthly rank IC on the long history before HIST_END (out of the decision window)."""
    h = con.sql(f"select date, asset_id, close from prices_hist where date < '{HIST_END}'").df()
    h = h.pivot(index="date", columns="asset_id", values="close").sort_index()
    h.index = pd.to_datetime(h.index)
    m, vol = h.resample("ME").last(), h.pct_change().rolling(126).std().resample("ME").last()
    nxt = m.pct_change().shift(-1)
    rows = []
    for name, s, target in [
        ("Momentum 3m → retorno del mes siguiente", m.pct_change(3), nxt),
        ("Momentum 6m → retorno del mes siguiente", m.pct_change(6), nxt),
        ("Momentum 12m → retorno del mes siguiente", m.pct_change(12), nxt),
        ("Volatilidad 6m → volatilidad de los 6m siguientes", vol, vol.shift(-6)),
    ]:
        ic = s.corrwith(target, axis=1, method="spearman").dropna()
        rows.append({"señal": name, "ic_medio": ic.mean(), "t": ic.mean() / ic.std() * np.sqrt(len(ic)), "meses": len(ic)})
    return pd.DataFrame(rows)


def decide(con, client: pd.Series) -> dict:
    """Mix + sizing + evidence for one client."""
    sig = con.sql("select * from signals").df().set_index("asset_id")
    ev = con.sql("select * from event_signals").df()
    ret = con.sql("select date, asset_id, ret from returns").df().pivot(index="date", columns="asset_id", values="ret")
    mac = con.sql("select date, fx_cop, fx_pen, risk_regime from (select distinct date, fx_cop, fx_pen, risk_regime from returns) order by date").df().set_index("date")
    fx = mac[FX[client.base_currency]].fillna(0) if FX[client.base_currency] else pd.Series(0.0, index=mac.index)
    ret = ret.sort_index().fillna(0).iloc[1:]
    local = (1 + ret).mul(1 + fx.reindex(ret.index), axis=0) - 1  # returns in the client's base currency

    sc = scores(sig, ev)
    sc["score"] = sum(sc[p] * wt for p, wt in PILLARS[client.client_id].items())
    meta = sig[["sector", "country"]].assign(high_vol=sig.vol_12m > HIGH_VOL)

    grid = weight_grid(len(sig))
    grid = grid[((grid == 0) | (grid >= MIN_POS - 1e-9)).all(axis=1)]
    ok = feasible(grid, meta, client.client_id)
    vol = np.sqrt(np.einsum("ij,jk,ik->i", grid, local.cov().to_numpy() * 252, grid))
    obj = (grid @ sc.score.to_numpy()) / vol
    best = int(np.argmax(np.where(ok, obj, -np.inf)))
    w = pd.Series(grid[best], index=sig.index)

    tol, months = client.max_drawdown_tolerance_pct / 100, int(client.horizon_months)
    shares = np.round(np.arange(0, 1.0001, 0.05), 2)
    mix, mix_usd, naive = local.to_numpy() @ w.to_numpy(), ret.to_numpy() @ w.to_numpy(), local.mean(axis=1).to_numpy()
    hist = con.sql(f"select date, asset_id, close from prices_hist where date < '{HIST_END}'").df()
    hist = hist.pivot(index="date", columns="asset_id", values="close").sort_index().pct_change().iloc[1:][sig.index]
    mix_hist = hist.to_numpy() @ w.to_numpy()
    fx_ind = fx.to_numpy() if FX[client.base_currency] else None

    def size(tol=tol, max_prob=MAX_BREACH, scale=1.0, hedged=False):
        """Equity share under the stricter of the two risk scenarios (last 12 months vs long history)."""
        p12 = breach_prob((mix_usd if hedged else mix) * scale, tol, months, shares)
        plong = breach_prob(mix_hist * scale, tol, months, shares, fx=None if hedged else fx_ind)
        return min(equity_share(shares, p12, max_prob), equity_share(shares, plong, max_prob)), p12, plong

    share, p_base, p_hist = size()
    sens = [("Recomendación (base)", share), (f"El cliente tolera {tol * 100 + 5:.0f} % de caída (+5 pp)", size(tol=tol + 0.05)[0]),
            ("Exigimos 90 % de confianza en vez de 80 %", size(max_prob=0.10)[0]),
            (f"Vuelve el régimen de estrés (volatilidad ×{STRESS_VOL})", size(scale=STRESS_VOL)[0])]
    sens.append(("Se descarta la historia intradía (solo riesgo de los últimos 12 meses)", equity_share(shares, p_base)))
    if fx_ind is not None:
        sens.append((f"Con cobertura cambiaria USD/{client.base_currency}", size(hedged=True)[0]))

    n, one = len(sig), lambda *names: np.isin(sig.name.str.split().str[0], names).astype(float) / len(names)
    rf = con.sql("select last(us_10y_yield order by date) / 100 from macro").fetchone()[0]
    options = {
        f"Recomendada: canasta defensiva {share * 100:.0f} % + liquidez": (w.to_numpy(), share),
        "Canasta defensiva al 10 % + liquidez": (w.to_numpy(), 0.10),
        "Canasta defensiva, todo invertido": (w.to_numpy(), 1.0),
        "Partes iguales, todo invertido": (np.full(n, 1 / n), 1.0),
        "Perseguir ganadores (Aurora + Lima)": (one("Aurora", "Lima"), 1.0),
        "Comprar lo caído (Pacifica + Sierra + Cordillera)": (one("Pacifica", "Sierra", "Cordillera"), 1.0),
        "Todo en liquidez": (w.to_numpy(), 0.0),
    }
    if share == 0.10:
        options.pop("Canasta defensiva al 10 % + liquidez")
    mc = montecarlo(hist.to_numpy(), fx_ind, rf + sig.beta.to_numpy() * ERP, options, tol, months, liq_yield=rf)

    stress = (mac.risk_regime == "Stress").reindex(local.index).to_numpy()
    episode = lambda r: float(np.prod(1 + r[stress]) - 1)
    return {
        "client": client.to_dict(), "mc": mc, "rf": rf, "weights": w, "signals": sig, "events": ev, "sens": sens, "scores": sc, "meta": meta, "share": share, "shares": shares,
        "p_base": p_base, "p_hist": p_hist,
        "p_naive": float(breach_prob(naive, tol, months, [1.0])[0]),
        "n_grid": len(grid), "n_ok": int(ok.sum()), "fx_vol": float(fx.std() * np.sqrt(252)),
        "cloud": pd.DataFrame({"vol": vol, "score": grid @ sc.score.to_numpy(), "ok": ok}),
        "mix_vol": float(vol[best]), "mix_score": float(obj[best] * vol[best]),
        "mix_dd_12m": max_drawdown(mix), "naive_dd_12m": max_drawdown(naive), "port_dd_12m": max_drawdown(share * mix),
        "mix_stress": episode(mix), "naive_stress": episode(naive), "port_stress": episode(share * mix),
        "local": local, "usd": ret, "mix_ret": pd.Series(mix, index=local.index), "naive_ret": pd.Series(naive, index=local.index),
    }


def run(data_dir: str | Path = DATA) -> dict:
    con = build(data_dir)
    clients = con.sql("select * from clients").df()
    return {"con": con, "check": signal_check(con), "decisions": {c.client_id: decide(con, c) for _, c in clients.iterrows()}}


def export(out: dict, folder: Path = ROOT / "data" / "processed") -> None:
    """Flat files for whoever wants the numbers without the dashboard (Power BI, Excel)."""
    folder.mkdir(parents=True, exist_ok=True)
    for t in ("signals", "event_signals", "dq"):
        out["con"].sql(f"select * from {t}").df().to_csv(folder / f"{t}.csv", index=False)
    rows = []
    for cid, d in out["decisions"].items():
        rows += [{"client_id": cid, "asset_id": a, "peso_renta_variable": x, "peso_portafolio": x * d["share"]} for a, x in d["weights"].items()]
        rows.append({"client_id": cid, "asset_id": "LIQUIDEZ", "peso_renta_variable": 0.0, "peso_portafolio": 1 - d["share"]})
    pd.DataFrame(rows).to_csv(folder / "recomendacion.csv", index=False)
    pd.concat([d["mc"].assign(client_id=cid) for cid, d in out["decisions"].items()]).to_csv(folder / "montecarlo.csv", index=False)


if __name__ == "__main__":
    from hack.dashboard import deck_images, render

    out = run()
    export(out)
    for cid, d in out["decisions"].items():
        held = d["weights"][d["weights"] > 0].sort_values(ascending=False)
        print(d["mc"].round(3).to_string(index=False))
        print(f"{cid} {d['client']['profile_name']}: {d['share']:.0%} renta variable -> " + ", ".join(f"{a} {x:.0%}" for a, x in held.items())
              + f" | P(romper mandato) todo invertido {d['p_naive']:.0%}")
    print("dashboard:", render(out))
    deck_images(out)
