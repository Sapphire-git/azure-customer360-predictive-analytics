"""Offline inference from eligible customers, independent of label sampling."""
import json
import sqlite3
from pathlib import Path
from tempfile import TemporaryDirectory
import joblib
import pandas as pd
from bronze import ingest
from export import export
from features import features, training, COLUMNS
from gold import profiles
from model import score, DATES


def batch(db, cutoff, pipe, report):
    pool = features(db, cutoff)
    if not pool:
        raise ValueError("no eligible customers")
    x = pd.DataFrame([r["values"] for r in pool.values()], index=list(pool),
                     columns=COLUMNS, dtype=float)
    scores = score(pipe, x, report)
    scores["cutoff"] = cutoff
    scores["feature_version"] = report["feature_version"]
    return scores
