"""One smoke test per helper. If any of these break, the hackathon toolbox is broken."""

import numpy as np
import pandas as pd

from hack import clean, load, model, profile


def test_money_parses_colombian_and_us_formats():
    s = pd.Series(["$ 1.234.567,89", "1,234.5", "1.234", "2.5", "(500)", "-1.000", "1,5", "12.345.678", "", None])
    out = clean.money(s)
    assert out.iloc[:8].tolist() == [1234567.89, 1234.5, 1234.0, 2.5, -500.0, -1000.0, 1.5, 12345678.0]
    assert out.iloc[8:].isna().all()


def test_columns_and_dates():
    df = pd.DataFrame({"Fecha Corte": ["01/02/2024", "15/03/2024"], "Año": [2024, 2024], "Cód. Cliente": ["001", "002"]})
    out = clean.dates(clean.columns(df))
    assert list(out.columns) == ["fecha_corte", "ano", "cod_cliente"]
    assert out["fecha_corte"].dt.month.tolist() == [2, 3]  # dayfirst
    assert not pd.api.types.is_datetime64_any_dtype(out["cod_cliente"])  # digits are ids, not dates


def test_read_latin1_semicolon_csv_and_keys(tmp_path):
    p = tmp_path / "Ventas 2024.csv"
    p.write_bytes("id;ciudad;valor\n1;Bogotá;10\n2;Medellín;20\n3;Bogotá;20\n".encode("latin-1"))
    df = load.read(p)
    assert list(df.columns) == ["id", "ciudad", "valor"] and len(df) == 3
    assert profile.keys(df) == [("id",)]
    con = load.duck(tmp_path)
    assert con.sql("select count(*) from ventas_2024").fetchone()[0] == 3
    assert not profile.profile(df).empty


def test_keys_falls_back_to_pairs():
    df = pd.DataFrame({"cliente": [1, 1, 2, 2], "mes": [1, 2, 1, 2], "v": [0, 0, 0, 0]})
    assert ("cliente", "mes") in profile.keys(df)


def test_baseline_and_lift():
    rng = np.random.default_rng(0)
    df = pd.DataFrame({"a": rng.normal(size=600), "b": rng.choice(list("xyz"), 600), "id": range(600)})
    df["y"] = ((df["a"] + (df["b"] == "x")) > 0.5).astype(int)
    r = model.baseline(df, "y", drop=("id",), cv=3)
    assert r.scores.mean() > 0.85
    assert r.importance.index[0] == "a"
    t = model.lift(df["y"], r.oof)
    assert t["lift"].iloc[0] > 1.5 and abs(t["cum_capture"].iloc[-1] - 1) < 1e-9


def test_baseline_time_split_regression():
    df = pd.DataFrame({"t": pd.date_range("2024-01-01", periods=200), "x": np.arange(200.0)})
    df["y"] = df["x"] * 2 + 1
    df = df.sample(frac=1, random_state=0)  # shuffled input: oof must still line up with df.index
    r = model.baseline(df, "y", time_col="t", cv=3)
    assert r.scores.shape == (3,) and r.oof.isna().sum() > 0  # first block never held out
    assert r.oof.index.equals(df.index) and r.oof.corr(df["y"]) > 0.9
