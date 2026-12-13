"""Optional offline MLflow integration. No remote tracking or registry."""
import json
import os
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


if __name__ == "__main__":
    track(Path("data/retention-1"))
