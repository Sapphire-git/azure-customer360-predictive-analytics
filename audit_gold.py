"""Independent checks on the default fixture. Truth is evaluation-only."""
from collections import Counter
from tempfile import TemporaryDirectory
from pathlib import Path
import sqlite3
from bronze import ingest
from export import export
from sources import generate
from features import training, retention
from gold import profiles

DATES = ("2025-01-01","2025-04-01","2025-07-01","2025-10-01")


def audit():
    with TemporaryDirectory() as tmp:
        root = Path(tmp) / "s"
        export(root)
        db = sqlite3.connect(":memory:")
        ingest(db, root, "initial", 1)
        rows, audit_counts = profiles(db, "2026-01-01")
        samples = list(training(db, "2026-01-01", DATES))
        db.close()
    raw, truth = generate()
    paid = {p["order"] for p in raw["payments"] if p["status"] == "paid"}
    expected = sum(o["cents"] for o in raw["orders"] if o["id"] in paid)
    attributed = sum(r["spend"] for r in rows.values())
    assert attributed + audit_counts["unresolved_paid"] == expected
    conflicts = {s for s,n in Counter(r["source"] for r in raw["accounts"]).items() if n > 1}
    cancelled = {r["source"] for r in raw["cancellations"]}
    expected_labels = {(truth[r["source"]], r["day"]): int(r["source"] in cancelled)
                       for r in raw["outcomes"] if r["source"] not in conflicts}
    assert len(samples) == len(expected_labels)
    assert {(r["customer"],r["cutoff"]): r["churn"] for r in samples} == expected_labels
    print("Paid, attributed, unresolved cents:", expected, attributed, expected-attributed)
    print("Segments:", Counter(r["segment"] for r in rows.values()))
    print("Samples:", len(samples), "positives:", sum(r["churn"] for r in samples))
    for row in retention(samples):
        print(row)


if __name__ == "__main__":
    audit()
