"""Twenty-minute profile of a DataFrame: what every column is, how dirty, and what could be a key.

CLI:  uv run python -m hack.profile data/raw/*.csv
"""

import sys
from itertools import combinations

import pandas as pd


def profile(df: pd.DataFrame) -> pd.DataFrame:
    """One row per column: dtype, null %, cardinality, and either range or top values."""
    rows = []
    for c in df.columns:
        s = df[c]
        r = {"col": c, "dtype": str(s.dtype), "null_pct": round(s.isna().mean() * 100, 1), "n_unique": s.nunique()}
        if pd.api.types.is_numeric_dtype(s):
            r |= {"min": s.min(), "p50": s.median(), "max": s.max(), "zero_pct": round((s == 0).mean() * 100, 1)}
        elif pd.api.types.is_datetime64_any_dtype(s):
            r |= {"min": s.min(), "max": s.max()}
        else:
            top = s.value_counts().head(3)
            r["top"] = " | ".join(f"{k} ({v})" for k, v in top.items())
        rows.append(r)
    return pd.DataFrame(rows)


def keys(df: pd.DataFrame) -> list[tuple[str, ...]]:
    """Columns (or pairs) that are unique and never null: candidate primary keys. Empty list = check the grain."""
    cols = [c for c in df.columns if df[c].notna().all()]
    singles = [(c,) for c in cols if not df.duplicated(subset=[c]).any()]
    if singles:
        return singles
    # ponytail: pairs only among the 20 highest-cardinality columns; wider than that is not a key, it is a grain problem
    top = sorted(cols, key=lambda c: df[c].nunique(), reverse=True)[:20]
    return [pair for pair in combinations(top, 2) if not df.duplicated(subset=list(pair)).any()]


def report(df: pd.DataFrame, name: str = "df") -> None:
    """Print the whole picture: shape, duplicates, memory, per-column profile, candidate keys."""
    dup = df.duplicated().sum()
    mb = df.memory_usage(deep=True).sum() / 1e6
    print(f"\n== {name}: {len(df):,} rows x {df.shape[1]} cols | {dup:,} duplicate rows | {mb:.1f} MB")
    with pd.option_context("display.max_rows", 500, "display.max_colwidth", 60, "display.width", 220):
        print(profile(df).to_string(index=False))
    print("candidate keys:", keys(df) or "NONE -> what is one row? (grain)")


if __name__ == "__main__":
    from hack.load import read

    for path in sys.argv[1:]:
        report(read(path), path)
