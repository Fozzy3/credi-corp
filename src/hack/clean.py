"""Coercions for messy exports: money strings, dd/mm/yyyy dates, ugly column names."""

import re
import unicodedata

import pandas as pd


def columns(df: pd.DataFrame) -> pd.DataFrame:
    """snake_case ascii names: 'Valor Total ($)' -> 'valor_total', 'Año' -> 'ano'."""

    def norm(c: object) -> str:
        c = unicodedata.normalize("NFKD", str(c)).encode("ascii", "ignore").decode()
        return re.sub(r"[^0-9a-zA-Z]+", "_", c).strip("_").lower() or "col"

    out = df.copy()
    out.columns = [norm(c) for c in df.columns]
    return out


def _num(x: str) -> float:
    x = x.strip()
    neg = x.startswith("-") or (x.startswith("(") and x.endswith(")"))
    x = re.sub(r"[^\d,.]", "", x)
    if not x:
        return float("nan")
    if "," in x and "." in x:
        dec = "," if x.rfind(",") > x.rfind(".") else "."
    else:
        sep = "," if "," in x else "." if "." in x else None
        # a lone separator followed by exactly three digits reads as thousands: 1.234 -> 1234, 2.5 -> 2.5
        dec = None if sep is None or x.count(sep) > 1 or len(x.rsplit(sep, 1)[1]) == 3 else sep
    x = "".join(ch if ch.isdigit() else "." if ch == dec else "" for ch in x)
    v = float(x)
    return -v if neg else v


def money(s: pd.Series) -> pd.Series:
    """'$ 1.234.567,89' -> 1234567.89 | '1,234.5' -> 1234.5 | '1.234' -> 1234 | '(500)' -> -500."""
    if pd.api.types.is_numeric_dtype(s):
        return s
    return s.map(lambda x: _num(str(x)) if pd.notna(x) else float("nan")).astype(float)


def dates(df: pd.DataFrame, cols: list[str] | None = None, dayfirst: bool = True) -> pd.DataFrame:
    """Parse text columns that are >=90% dates (dd/mm/yyyy by default). Pass cols to force specific ones."""
    out = df.copy()
    for c in cols or out.select_dtypes(include=["object", "string"]).columns:
        s = out[c]
        if cols is None and s.dropna().astype(str).str.fullmatch(r"\d+").all():
            continue  # pure digits are ids or codes, not dates
        parsed = pd.to_datetime(s, errors="coerce", dayfirst=dayfirst, format="mixed")
        if parsed.notna().sum() >= 0.9 * s.notna().sum() > 0:
            out[c] = parsed
    return out
