import numpy as np
import pandas as pd

from hack import web


def test_prices_fix_ids_dates_scale_and_dupes():
    raw = pd.DataFrame(
        {
            "date": ["2026-01-05", "2026-01-05", "01/06/2026", "2026-01-07"],
            "asset_id": ["VF_A01", "VF_A01", "VF-A1", "VFA01"],
            "close": ["10.0", "10.0", "1050", "10.8"],
        }
    )
    px = web.prices(raw)
    assert px.asset_id.unique().tolist() == ["VF_A01"]
    assert px.date.dt.day.tolist() == [5, 6, 7]
    assert px.close.tolist() == [10.0, 10.5, 10.8]


def test_stats():
    s = web.stats(pd.Series([100.0, 50.0, 100.0]))
    assert s["retorno_pct"] == 0 and s["max_drawdown_pct"] == -50
    assert np.isfinite(s["vol_anual_pct"])
