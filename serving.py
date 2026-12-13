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


def publish(conn, profile, scores, outcomes):
    for name, frame in (("profile",profile),("scores",scores),("outcomes",outcomes)):
        frame.to_sql(name,conn,index=False)
    conn.executescript(Path(__file__).with_name("local.sql").read_text())
    return pd.read_sql_query("SELECT * FROM portfolio",conn)


def build(model_dir, destination):
    report = json.loads((model_dir/"evaluation.json").read_text())
    pipe = joblib.load(model_dir/"pipeline.joblib")
    with TemporaryDirectory() as tmp:
        root = Path(tmp)/"inputs"
        export(root)
        db = sqlite3.connect(":memory:")
        ingest(db,root,"one",1)
        day = DATES[-1]
        scores = batch(db,day,pipe,report)
        rows,_ = profiles(db,day)
        profile = pd.DataFrame([dict(customer=k,**v) for k,v in rows.items()])
        outcomes = pd.DataFrame(training(db,"2026-01-01",DATES))[["customer","cutoff","churn"]]
        db.close()
    mart = sqlite3.connect(":memory:")
    result = publish(mart,profile,scores,outcomes)
    destination.mkdir(parents=True,exist_ok=False)
    for name in ("customer360","portfolio","segments","distribution","outcomes","scores"):
        pd.read_sql_query("SELECT * FROM "+name,mart).to_csv(destination/(name+".csv"),index=False)
    mart.close()
    return result


if __name__ == "__main__":
    import sys
    print(build(Path(sys.argv[1]),Path(sys.argv[2])).T)
