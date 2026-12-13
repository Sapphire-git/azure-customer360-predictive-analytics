import sqlite3
import unittest
import json
from tempfile import TemporaryDirectory
from pathlib import Path
from bronze import ingest
from export import export
from features import features, COLUMNS


class Features(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        with TemporaryDirectory() as tmp:
            root = Path(tmp) / "s"
            export(root, 40)
            ingest(self.db, root, "a", 1)

    def test_invariance(self):
        def values():
            return {k:r["values"] for k,r in features(self.db, "2025-01-01").items()}
        before = values()
        self.assertIn("C00004", before)
        self.assertNotIn("C00000", before)
        self.assertFalse(set(COLUMNS) & {"churn","source","email","customer","reason"})
        for i,day in enumerate(["2024-12-31","2025-01-02"]):
            row = dict(id=str(i), source="acct-4", minutes=99999, day=day,
                       version=1, available="2025-01-02")
            self.db.execute("INSERT INTO raw(batch,feed,line,payload,issues) VALUES ('x','usage',?,?, '[]')",
                            (i,json.dumps(row).encode()))
        self.assertEqual(before, values())
        self.assertGreater(features(self.db, "2025-01-02")["C00004"]["values"]["minutes"], 190000)

    def test_maturity(self):
        from features import training, retention
        days = ["2025-01-01","2025-04-01"]
        self.assertFalse(list(training(self.db, "2025-02-06", days)))
        rows = list(training(self.db, "2025-02-07", days))
        self.assertEqual(len(rows), 9)
        self.assertEqual(next(retention(rows))["eligible"], 9)
        self.assertEqual(len({r["customer"] for r in rows}), len(rows))
