"""Optional offline MLflow integration. No remote tracking or registry."""
import json
import os
import shutil
import sqlite3
import time
from pathlib import Path


def payload(report):
    params = {k:report[k] for k in ("winner","model_version","feature_version")}
    params["threshold"] = report["validation"][report["winner"]]["threshold"]
    metrics = {f"{name}_{metric}": value for name,values in report["test"].items()
               for metric,value in values.items() if isinstance(value,float)}
    return params, metrics


def track(root):
    os.environ["MLFLOW_ENABLE_SYSTEM_METRICS_LOGGING"] = "false"
    os.environ["MLFLOW_ENABLE_TELEMETRY"] = "false"
    import mlflow
    root = root.resolve()
    report = json.loads((root/"evaluation.json").read_text())
    params, metrics = payload(report)
    mlflow.set_tracking_uri("sqlite:///" + str(root/"tracking.db"))
    name = "synthetic-retention"
    exp = mlflow.get_experiment_by_name(name)
    eid = exp.experiment_id if exp else mlflow.create_experiment(
        name, artifact_location=(root/"local_artifacts").as_uri())
    with mlflow.start_run(experiment_id=eid):
        mlflow.log_params(params)
        mlflow.log_metrics(metrics)
        for filename in ("evaluation.json","pipeline.joblib"):
            mlflow.log_artifact(str(root/filename))


def track_local(root):
    """Record the same evidence without MLflow when its package is unavailable."""
    root = root.resolve()
    report = json.loads((root/"evaluation.json").read_text())
    params, metrics = payload(report)
    run_id = f"{report['model_version']}-{int(time.time())}"
    store = root/"local_tracking"
    artifacts = store/"artifacts"/run_id
    artifacts.mkdir(parents=True, exist_ok=False)
    for filename in ("evaluation.json","pipeline.joblib"):
        shutil.copy2(root/filename, artifacts/filename)
    with sqlite3.connect(store/"runs.db") as db:
        db.execute("""CREATE TABLE IF NOT EXISTS runs(
          run_id TEXT PRIMARY KEY, model_version TEXT, feature_version TEXT,
          winner TEXT, threshold REAL, metrics TEXT, artifact_dir TEXT)""")
        db.execute("INSERT INTO runs VALUES (?,?,?,?,?,?,?)", (
            run_id, params["model_version"], params["feature_version"], params["winner"],
            params["threshold"], json.dumps(metrics,sort_keys=True), str(artifacts)))
    return run_id


def load_local(root, run_id):
    with sqlite3.connect(Path(root)/"local_tracking/runs.db") as db:
        row = db.execute("SELECT model_version,feature_version,winner,threshold,metrics,artifact_dir FROM runs WHERE run_id=?", (run_id,)).fetchone()
    if not row:
        raise KeyError(run_id)
    artifact_dir = Path(row[-1])
    assert (artifact_dir/"evaluation.json").is_file()
    assert (artifact_dir/"pipeline.joblib").is_file()
    return dict(zip(("model_version","feature_version","winner","threshold","metrics","artifact_dir"), row))


if __name__ == "__main__":
    track(Path("data/retention-1"))
