import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from export import export
from bronze import read_batch


class Lake(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "source"
        self.meta = export(self.root, 32)["feeds"]

    def test_manifest(self):
        rows = read_batch(self.root)
        self.assertEqual(len(rows), sum(m["rows"] for m in self.meta.values()))
        self.assertEqual([r[0] for r in rows if r[-1]], ["orders"])
        (self.root / "crm.jsonl").write_bytes(b"")
        with self.assertRaises(ValueError):
            read_batch(self.root)

    def test_replay(self):
        import sqlite3
        from bronze import initialize, land
        db = sqlite3.connect(":memory:")
        initialize(db)
        counts = land(db, self.root, "a")
        self.assertEqual(counts[1], 1)
        self.assertEqual(land(db, self.root, "a"), counts)
        with self.assertRaises(sqlite3.IntegrityError):
            db.execute("DELETE FROM raw")
        other = self.root.parent / "other"
        export(other, 3)
        with self.assertRaises(ValueError):
            land(db, other, "a")

    def test_recovery(self):
        import sqlite3
        from unittest.mock import Mock
        from bronze import ingest
        db = sqlite3.connect(":memory:")
        with self.assertRaises(OSError):
            ingest(db, self.root, "a", 1, checkpoint=Mock(side_effect=OSError))
        for table in ("cursor_log", "raw"):
            self.assertFalse(db.execute("SELECT * FROM " + table).fetchone())
        ingest(db, self.root, "a", 1, checkpoint=Mock(side_effect=[OSError, None]))
        ingest(db, self.root, "old", 0, backfill=True)
        self.assertEqual(db.execute("SELECT * FROM cursor_log").fetchall(), [(1, "a")])
        self.assertEqual(db.execute("SELECT count(*) FROM audit").fetchone()[0], 6)
        with self.assertRaises(ValueError):
            ingest(db, self.root, "gap", 3)

    def test_identity(self):
        from silver import resolve, snapshot
        from bronze import ingest
        import sqlite3
        db = sqlite3.connect(":memory:")
        ingest(db, self.root, "a", 1)
        self.assertEqual(resolve(snapshot(db, "2024-12-01"))["acct-0"][0], "C00000")
        decisions = resolve(snapshot(db, "2026-01-01"))
        self.assertEqual(decisions["acct-0"], (None, "conflict"))
        self.assertEqual(decisions["legacy-0"][0], "C00000")
        self.assertEqual(resolve({"crm": [], "accounts": [{"source":"x","email":"y"}]})["x"][1],
                         "unmatched")

    def test_correction(self):
        from silver import customers, history
        rows = [dict(account="a", day=i, available=j, id=str(k), plan=p)
                for k, (i,j,p) in enumerate([(1,1,"a"), (5,5,"b"), (3,6,"c"), (3,7,"d")])]
        expected = [("a",3), ("d",5), ("b",None)]
        for data in (rows, list(reversed(rows)) + rows):
            self.assertEqual([(r["plan"], r["valid_to"]) for r in history(data)], expected)
        crm = [dict(source=s, country=c, day=1, id=s) for s,c in [("C",None), ("alias","IN")]]
        self.assertEqual(customers({"crm":crm}, {s:("C","ok") for s in ("C","alias")})["C"]["country"],"IN")

    def test_quality(self):
        from evaluate_lake import evaluate
        report = evaluate(32)
        self.assertEqual(report["customers"], 32)
        self.assertEqual(report["precision"], 1)
        self.assertEqual(report["eligible"] - report["linked"], 2)
