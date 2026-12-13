#!/usr/bin/env bash
set -euo pipefail
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
python -m unittest discover -v
python validate_azure.py
python release_acceptance.py
python evaluate_lake.py
python audit_gold.py
python model.py "$work/model"
python - "$work/model" <<'PY'
from pathlib import Path
from tracking import track_local, load_local
import sys
root=Path(sys.argv[1])
run_id=track_local(root)
loaded=load_local(root,run_id)
assert loaded["model_version"]=="retention-1"
assert Path(loaded["artifact_dir"],"pipeline.joblib").is_file()
print("Offline experiment reloaded",run_id)
PY
python serving.py "$work/model" "$work/release"
python controls.py "$work/release"
python - "$work/release" <<'PY'
from controls import check, Path
import pandas as pd
import sys
root = Path(sys.argv[1])
path = root/"portfolio.csv"
df = pd.read_csv(path)
df.loc[0,"risk_cents"] += 1
df.to_csv(path,index=False)
try:
    check(root)
except ValueError as exc:
    assert str(exc)=="risk_cents"
else:
    raise AssertionError("corruption undetected")
print("Injected one-cent error rejected")
PY
