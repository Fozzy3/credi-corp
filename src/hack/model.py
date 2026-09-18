"""A defensible baseline in thirty minutes: LightGBM, honest cross-validation, importance, lift table.

Not a leaderboard model. A model whose numbers you can defend in front of a business panel.
"""

from typing import NamedTuple

import lightgbm as lgb
import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.metrics import f1_score, roc_auc_score, root_mean_squared_error
from sklearn.model_selection import KFold, StratifiedKFold, TimeSeriesSplit


class Result(NamedTuple):
    model: object
    scores: np.ndarray  # one per fold
    importance: pd.Series  # feature -> split importance, descending
    oof: pd.Series  # out-of-fold prediction aligned to df.index (NaN where never held out); feed this to lift()


def prepare(df: pd.DataFrame) -> pd.DataFrame:
    """Make a frame LightGBM accepts: text -> category, datetime -> days since epoch, bool -> int."""
    X = df.copy()
    for c in X.columns:
        s = X[c]
        if pd.api.types.is_datetime64_any_dtype(s):
            X[c] = (s - pd.Timestamp("1970-01-01")).dt.days
        elif pd.api.types.is_bool_dtype(s):
            X[c] = s.astype(int)
        elif not pd.api.types.is_numeric_dtype(s):
            X[c] = s.astype("category")
    return X


def baseline(df: pd.DataFrame, target: str, drop: tuple[str, ...] = (), task: str | None = None,
             time_col: str | None = None, cv: int = 5, **params) -> Result:
    """Fit LightGBM on df minus `target` and `drop`.

    task: 'clf' | 'reg' | None (guessed from the target).
    time_col: sort by it and use forward-chained folds, so the score is honest for prediction problems.
    drop: anything that leaks the target (ids, post-outcome columns, the target's own aggregates).
    """
    order = df.sort_values(time_col).index if time_col else df.index
    X = prepare(df.loc[order].drop(columns=[target, *drop, *([time_col] if time_col else [])])).reset_index(drop=True)
    y = df.loc[order, target].reset_index(drop=True)
    task = task or ("clf" if y.nunique() <= 20 and not pd.api.types.is_float_dtype(y) else "reg")
    defaults = dict(n_estimators=300, learning_rate=0.05, num_leaves=31, verbose=-1, random_state=0)
    binary = task == "clf" and y.nunique() == 2
    if task == "clf":
        model = lgb.LGBMClassifier(**{**defaults, **params})
        splits = TimeSeriesSplit(cv) if time_col else StratifiedKFold(cv, shuffle=True, random_state=0)
        metric = "roc_auc" if binary else "f1_macro"
    else:
        model = lgb.LGBMRegressor(**{**defaults, **params})
        splits = TimeSeriesSplit(cv) if time_col else KFold(cv, shuffle=True, random_state=0)
        metric = "rmse"

    oof_sorted = np.full(len(y), np.nan)
    scores = []
    for tr, te in splits.split(X, y):
        m = clone(model).fit(X.iloc[tr], y.iloc[tr])
        if binary:
            pred = m.predict_proba(X.iloc[te])[:, 1]
            scores.append(roc_auc_score(y.iloc[te], pred))
        elif task == "clf":
            pred = m.predict(X.iloc[te])
            scores.append(f1_score(y.iloc[te], pred, average="macro"))
        else:
            pred = m.predict(X.iloc[te])
            scores.append(root_mean_squared_error(y.iloc[te], pred))
        oof_sorted[te] = pred
    model.fit(X, y)
    oof = pd.Series(oof_sorted, index=order).reindex(df.index)  # back to the caller's row order
    importance = pd.Series(model.feature_importances_, index=X.columns).sort_values(ascending=False)
    scores = np.array(scores)
    print(f"{task} | {metric}: {scores.mean():.3f} +/- {scores.std():.3f} | folds: {np.round(scores, 3)}")
    return Result(model, scores, importance, oof)


def lift(y_true, score, bins: int = 10) -> pd.DataFrame:
    """Decile table: acting on the top k% scored, what share of positives do you capture? Pitch gold.

    Rows with NaN score (never held out) are ignored.
    """
    d = pd.DataFrame({"y": np.asarray(y_true, dtype=float), "s": np.asarray(score, dtype=float)}).dropna()
    d = d.sort_values("s", ascending=False).reset_index(drop=True)
    d["bin"] = d.index * bins // len(d) + 1
    base = d["y"].mean()
    t = d.groupby("bin").agg(n=("y", "size"), positives=("y", "sum"), rate=("y", "mean"))
    t["lift"] = t["rate"] / base
    t["cum_capture"] = t["positives"].cumsum() / t["positives"].sum()
    return t
