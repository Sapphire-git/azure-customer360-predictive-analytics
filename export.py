"""Run from repository root with python export.py [new_directory]."""
import hashlib
import json
from pathlib import Path
import sys
from contracts import errors
from sources import generate


def export(root, size=600, seed=360):
    feeds, truth = generate(size, seed)
    root.mkdir(parents=True, exist_ok=False)
    manifest = dict(size=size, seed=seed, feeds={}, positives=sum(r["churn"] for r in feeds["outcomes"]))
    for name, rows in feeds.items():
        payload = "".join(json.dumps(r, sort_keys=True) + "\n" for r in rows).encode()
        (root / (name + ".jsonl")).write_bytes(payload)
        manifest["feeds"][name] = dict(rows=len(rows), invalid=sum(bool(errors(name, r)) for r in rows),
                                       sha256=hashlib.sha256(payload).hexdigest())
    (root / "identity_truth.json").write_text(json.dumps(truth, sort_keys=True))
    (root / "manifest.json").write_text(json.dumps(manifest, indent=2))
    return manifest


if __name__ == "__main__":
    print(json.dumps(export(Path(sys.argv[1] if len(sys.argv) > 1 else "data/source")), indent=2))
