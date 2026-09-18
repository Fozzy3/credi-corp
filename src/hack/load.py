"""Load any tabular file. Colombian export gotchas handled: latin-1, ';' separators, sniffed dialects."""

from pathlib import Path

import duckdb
import pandas as pd

TABULAR = {".csv", ".tsv", ".txt", ".parquet", ".json", ".xlsx", ".xlsm", ".xls"}


def read(path: str | Path, **kw) -> pd.DataFrame:
    """Read csv/tsv/txt/xlsx/parquet/json into pandas. Extra kwargs go to the underlying reader."""
    p = Path(path)
    s = p.suffix.lower()
    if s in {".csv", ".tsv", ".txt"}:
        try:
            return duckdb.read_csv(str(p), **kw).df()
        except duckdb.Error:  # ponytail: latin-1 is the usual second guess for Colombian exports
            return duckdb.sql(f"SELECT * FROM read_csv('{p}', encoding='latin-1')").df()
    if s in {".xlsx", ".xlsm", ".xls"}:
        return pd.read_excel(p, **kw)  # sheet_name=None returns every sheet as a dict
    if s == ".parquet":
        return pd.read_parquet(p, **kw)
    if s == ".json":
        return pd.read_json(p, **kw)
    raise ValueError(f"unsupported file type: {s}")


def duck(data_dir: str | Path = "data/raw") -> duckdb.DuckDBPyConnection:
    """In-memory DuckDB with every file under data_dir exposed as a view named after its stem.

    >>> con = duck(); con.sql("show tables"); con.sql("select * from ventas limit 5")
    """
    con = duckdb.connect()
    for p in sorted(Path(data_dir).rglob("*")):
        s = p.suffix.lower()
        if s not in TABULAR:
            continue
        name = "".join(ch if ch.isalnum() else "_" for ch in p.stem.lower())
        if s in {".xlsx", ".xlsm", ".xls"}:
            con.register(name, pd.read_excel(p))
        elif s == ".parquet":
            con.execute(f"CREATE VIEW {name} AS SELECT * FROM read_parquet('{p}')")
        elif s == ".json":
            con.execute(f"CREATE VIEW {name} AS SELECT * FROM read_json_auto('{p}')")
        else:
            _csv_view(con, name, p)
    return con


def _csv_view(con: duckdb.DuckDBPyConnection, name: str, p: Path) -> None:
    for enc in ("utf-8", "latin-1"):
        try:
            con.execute(
                f"CREATE OR REPLACE VIEW {name} AS "
                f"SELECT * FROM read_csv('{p}', ignore_errors=true, encoding='{enc}')"
            )
            con.execute(f"SELECT count(*) FROM {name}")  # force a scan so bad encoding fails here
            return
        except duckdb.Error:
            continue
    raise ValueError(f"could not read {p} as utf-8 or latin-1")
