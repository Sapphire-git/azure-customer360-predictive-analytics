"""Offline retention experiment. Labels are never part of the feature frame."""
import sqlite3
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd
from audit_gold import DATES
from bronze import ingest
from export import export
from features import COLUMNS, VERSION, training


def cohorts():
    with TemporaryDirectory() as tmp:
        root = Path(tmp) / "inputs"
        export(root)
        db = sqlite3.connect(":memory:")
        ingest(db, root, "initial", 1)
        rows = list(training(db, "2026-01-01", DATES))
        db.close()
    return split(rows)


def split(rows):
    if len(set(r["customer"] for r in rows)) != len(rows):
        raise ValueError("customer overlap")
    if any(r["cutoff"] not in DATES or r["version"] != VERSION for r in rows):
        raise ValueError("unexpected cohort or feature version")
    for dates in (DATES[:2], DATES[2:3], DATES[3:]):
        part = [r for r in rows if r["cutoff"] in dates]
        x = pd.DataFrame([r["values"] for r in part], columns=COLUMNS,
                         index=[r["customer"] for r in part], dtype=float)
        yield x, pd.Series([r["churn"] for r in part], index=x.index)


def describe(x, y):
    return dict(n=len(y), positives=int(y.sum()), missing=x.isna().sum().to_dict(),
                median=x.median().to_dict())


def fit(x, y):
    from sklearn.dummy import DummyClassifier
    from sklearn.linear_model import LogisticRegression
    from sklearn.tree import DecisionTreeClassifier
    from sklearn.impute import SimpleImputer
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler

    estimators = dict(prior=DummyClassifier(strategy="prior"),
                      logistic=LogisticRegression(C=0.25, max_iter=1000),
                      tree=DecisionTreeClassifier(max_depth=3, min_samples_leaf=20, random_state=360))
    return {name: make_pipeline(SimpleImputer(strategy="median", add_indicator=True),
                                StandardScaler(), estimator).fit(x, y)
            for name, estimator in estimators.items()}
