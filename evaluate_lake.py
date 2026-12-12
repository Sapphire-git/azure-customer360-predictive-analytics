"""Offline quality probe. Truth is accessed only after decisions are made."""
import json
import sqlite3
from pathlib import Path
from tempfile import TemporaryDirectory
from bronze import ingest
from export import export
from silver import snapshot, resolve, customers, history


def evaluate(size=600):
    with TemporaryDirectory() as tmp:
        root = Path(tmp) / "source"
        export(root, size)
        db = sqlite3.connect(":memory:")
        accepted, rejected = ingest(db, root, "initial", 1)
        feeds = snapshot(db, "2026-01-01")
        decisions = resolve(feeds)
        ingest(db, root, "initial", 1)
        assert feeds == snapshot(db, "2026-01-01")
        truth = json.loads((root / "identity_truth.json").read_bytes())
        eligible = [s for s in truth if not s.startswith("C")]
        linked = [s for s in eligible if decisions[s][0]]
        correct = sum(decisions[s][0] == truth[s] for s in linked)
        db.close()
        return dict(accepted=accepted, rejected=rejected, eligible=len(eligible),
                    linked=len(linked), correct=correct, precision=correct / len(linked),
                    recall=correct / len(eligible), customers=len(customers(feeds, decisions)),
                    intervals=len(list(history(feeds["subscriptions"]))))


if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2))
