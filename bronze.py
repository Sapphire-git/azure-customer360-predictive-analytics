"""Local ingestion from an immutable, trusted manifest and JSONL files."""
import hashlib
import json
from contracts import FIELDS, errors


def read_batch(root):
    meta = json.loads((root / "manifest.json").read_bytes())["feeds"]
    if set(meta) != set(FIELDS):
        raise ValueError("feed list")
    result = []
    for name in sorted(meta):
        payload = (root / (name + ".jsonl")).read_bytes()
        lines = payload.splitlines()
        if (hashlib.sha256(payload).hexdigest() != meta[name]["sha256"]
                or len(lines) != meta[name]["rows"]):
            raise ValueError(name)
        for number, raw in enumerate(lines, 1):
            try:
                row = json.loads(raw)
                issues = errors(name, row) if isinstance(row, dict) else ["object"]
            except ValueError:
                issues = ["json"]
            result.append((name, number, raw, issues))
    return result
