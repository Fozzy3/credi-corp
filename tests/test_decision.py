import numpy as np
import pandas as pd
import pytest

from hack import decision as d


@pytest.fixture(scope="module")
def dirty(tmp_path_factory):
    """Tiny dataset with every kind of dirt planted in the real files."""
    p = tmp_path_factory.mktemp("raw")
    (p / "04_asset_reference.csv").write_text(
        "asset_id,issuer_id,name,sector,country,market,currency\nVF_A01,ISS_01,Uno,Energy,Colombia,NYSE,USD\n"
    )
    (p / "01_market_prices_raw.csv").write_text(
        "date,asset_id,market,currency,open,high,low,close,volume\n"
        "2026-01-05,VF_A01,NYSE,USD,10,11,9,10.5,1000\n"
        "2026-01-05,VF_A01,NYSE,USD,10,11,9,10.5,1000\n"  # exact duplicate
        "01/06/2026,VF-A1,NYSE,,10,11,9,1050,1.5K\n"  # us date, id typo, null currency, x100 close, K volume
        "2026-01-07,VFA01,NYSE,USD,10,11,9,10.8,N/A\n"
    )
    (p / "01_market_prices_raw_expanded.csv").write_text(
        "date,asset_id,market,currency,open,high,low,close,volume\n"
        "2024-01-02 09:30:00,VF_A01,NYSE,USD,10,11,9,10.1,5\n"
        "01/02/2024 15:50:00,VF-A1,NYSE,USD,10,11,9,10.4,5\n"
        "2024-01-02 15:40:00,VF_A01,NYSE,USD,10,11,9,,5\n"
    )
    (p / "02_macro_raw.csv").write_text(
        "date,us_10y_yield,us_inflation_yoy,usd_cop,usd_pen,usd_mxn,usd_clp,market_factor,risk_regime\n"
        "2026-01-05,4.1,3.0,4000,3.7,18,900,0.01,Normal\n2026-01-06,4.1,,4010,3.7,18,900,0.0,Normal\n"
        "2026-01-07,4.1,,4020,3.7,18,900,-0.01,Stress\n"
    )
    rows = ["issuer_id,period_end,revenue_usd_m,ebitda_usd_m,net_income_usd_m,debt_usd_m,cash_usd_m"]
    ends = ["2024-09-30", "2024-12-31", "2025-03-31", "Q4-2024", "2025-09-30", "2025-12-31", "2026-03-31", "2026-06-30"]
    for i, e in enumerate(ends):
        iss = "ISS01" if i == 1 else "ISS_01"
        rev = '"1,000.0"' if i == 2 else "2000.0"
        cash = "" if i == 5 else "50"
        rows.append(f"{iss},{e},{rev},500,200,300,{cash}")
    rows.append(rows[1])  # duplicated quarter
    (p / "03_fundamentals_raw.csv").write_text("\n".join(rows) + "\n")
    (p / "05_client_profiles.csv").write_text(
        "client_id,profile_name,base_currency,horizon_months,risk_tolerance,max_drawdown_tolerance_pct,liquidity_need,priority,constraint\n"
        "CL_02,Patrimonio Estable,COP,36,Media-Baja,10,Media,Preservación,Máx. 25% en activos de alta volatilidad\n"
    )
    (p / "06_events.csv").write_text("event_date,scope,event_type,headline,severity\n2026-01-06,VF_A01,Operational,x,High\n")
    return d.build(p)


def test_prices_are_cleaned(dirty):
    px = dirty.sql("select * from prices order by date").df()
    assert len(px) == 3 and set(px.asset_id) == {"VF_A01"}
    assert px.close.tolist() == [10.5, 10.5, 10.8]  # 1050 -> 10.50
    assert px.volume.tolist()[:2] == [1000, 1500] and pd.isna(px.volume[2])
    assert str(px.date[1].date()) == "2026-01-06"


def test_history_takes_last_valid_bar(dirty):
    assert dirty.sql("select close from prices_hist").fetchall() == [(10.4,)]


def test_fundamentals_are_cleaned(dirty):
    f = dirty.sql("select * from fundamentals order by period_end").df()
    assert len(f) == 8 and set(f.issuer_id) == {"ISS_01"}
    assert str(f.period_end[3].date()) == "2025-06-30"  # 'Q4-2024' -> the missing quarter
    assert f.revenue_usd_m[2] == 2000.0  # 1,000.0 spike that reverts -> neighbours' mean
    assert f.cash_usd_m[5] == 50.0


def test_dq_log_counts_every_fix(dirty):
    dq = dict(dirty.sql("select problema, filas from dq").fetchall())
    assert dq["precios: filas duplicadas"] == 1
    assert dq["precios: cierre con error decimal (x100)"] == 1
    assert dq["fundamentales: periodo no parseable"] == 1


def test_max_drawdown():
    assert d.max_drawdown(np.array([0.10, -0.50, 0.20])) == pytest.approx(-0.5)
    assert d.max_drawdown(np.array([0.01, 0.02])) == 0


def test_grid_sums_to_one_and_respects_cap():
    g = d.weight_grid(4, step=0.25, cap=0.5)
    assert np.allclose(g.sum(axis=1), 1) and g.max() <= 0.5 and len(g) == len(np.unique(g, axis=0))


def test_feasible_high_vol_and_diversification():
    w = np.array([[0.5, 0.5, 0.0], [0.2, 0.4, 0.4]])
    meta = pd.DataFrame({"sector": ["a", "b", "c"], "country": ["x", "y", "z"], "high_vol": [True, False, False]})
    assert d.feasible(w, meta, "CL_02").tolist() == [False, True]  # 50% high vol breaks the 25% cap
    assert d.feasible(w, meta, "CL_03").tolist() == [False, True]  # needs 3 countries and 3 sectors


def test_more_equity_means_more_breach_risk():
    rng = np.random.default_rng(0)
    r = rng.normal(0, 0.01, (300, 1))
    p = d.breach_prob(r @ np.array([1.0]), tol=0.10, months=36, shares=np.array([0.2, 0.6, 1.0]))
    assert p[0] <= p[1] <= p[2] and p[2] > 0.5
    assert d.equity_share(np.array([0.0, 0.5, 1.0]), np.array([0.05, 0.15, 0.6]), max_prob=0.2) == 0.5


def test_montecarlo_ranks_decisions_by_mandate_then_value():
    rng = np.random.default_rng(1)
    ret = rng.normal(0, 0.012, (500, 2))
    mc = d.montecarlo(ret, fx=None, drift=np.array([0.08, 0.08]), tol=0.10, months=24, liq_yield=0.04, n_paths=1500,
                      decisions={"todo": (np.array([0.5, 0.5]), 1.0), "poco": (np.array([0.5, 0.5]), 0.1), "liquidez": (np.array([0.5, 0.5]), 0.0)})
    mc = mc.set_index("decision")
    assert mc.loc["liquidez", "prob_romper_mandato"] == 0 and mc.loc["liquidez", "p10"] == pytest.approx(mc.loc["liquidez", "p90"])
    assert mc.loc["liquidez", "valor_esperado"] == pytest.approx(1000 * (1 + 0.04 / 252) ** (24 * 21), rel=1e-6)  # liquidity accrues daily
    assert mc.loc["todo", "p90"] - mc.loc["todo", "p10"] > mc.loc["poco", "p90"] - mc.loc["poco", "p10"]
    assert mc.loc["todo", "prob_romper_mandato"] > 0.2 and not mc.loc["todo", "cumple_mandato"]
    assert mc.ranking.idxmin() == "poco"  # best among those that respect the mandate: more expected value than pure liquidity
