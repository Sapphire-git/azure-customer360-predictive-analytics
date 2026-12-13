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


def policy(y, scores, budget=.2):
    """Prefer precision at 10–20% coverage. Never break ties by identity."""
    import numpy as np
    candidates = []
    for threshold in np.unique(scores):
        mask = scores >= threshold
        if .1 <= mask.mean() <= budget:
            hits = int(np.asarray(y)[mask].sum())
            candidates.append((hits/int(mask.sum()), hits, float(threshold)))
    return max(candidates, default=(0., 0, 1.01))


def select(models, validation):
    from sklearn.metrics import average_precision_score
    x, y = validation
    results = {}
    for name, pipe in models.items():
        p = pipe.predict_proba(x)[:,1]
        precision, hits, threshold = policy(y, p)
        results[name] = dict(precision=precision, hits=hits, threshold=threshold,
                             ap=float(average_precision_score(y,p)))
    winner = max(results, key=lambda n: tuple(results[n][k] for k in ("precision","hits","ap")))
    return winner, results


def metrics(y, p, threshold):
    from sklearn import metrics as m
    from sklearn.calibration import calibration_curve
    pred = p >= threshold
    prec, rec, _ = m.precision_recall_curve(y, p)
    observed, predicted = calibration_curve(y, p, n_bins=5, strategy="quantile")
    return dict(precision=float(m.precision_score(y,pred,zero_division=0)),
                recall=float(m.recall_score(y,pred)), f1=float(m.f1_score(y,pred)),
                roc_auc=float(m.roc_auc_score(y,p)), pr_auc=float(m.auc(rec,prec)),
                ap=float(m.average_precision_score(y,p)), brier=float(m.brier_score_loss(y,p)),
                confusion=m.confusion_matrix(y,pred,labels=[0,1]).tolist(),
                calibration=list(zip(predicted.tolist(), observed.tolist())))


def explain(pipe):
    names = pipe[0].get_feature_names_out()
    estimator = pipe[-1]
    weights = estimator.coef_[0] if hasattr(estimator, "coef_") else estimator.feature_importances_
    return dict(sorted(zip(names, weights.tolist()), key=lambda pair: -abs(pair[1])))
