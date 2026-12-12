import unittest
from contracts import errors


class Contracts(unittest.TestCase):
    def test_schema(self):
        row = dict(id="1", source="A", day="2025-01-01", available="2025-01-01",
                   version=1, email="a@example.invalid", country=None)
        self.assertFalse(errors("crm", row))
        self.assertTrue(errors("crm", dict(row, locale="en")))
        self.assertFalse(errors("crm", dict(row, version=2, locale="en")))
        self.assertTrue(errors("crm", dict(row, available="2024-01-01")))


class Population(unittest.TestCase):
    def test_aliases(self):
        from sources import generate
        feeds, truth = generate(50)
        self.assertEqual(truth["legacy-0"], truth["acct-0-alt"])
        self.assertGreater(len(feeds["crm"]), 50)
        self.assertGreater(len(feeds["subscriptions"]), 50)
        self.assertEqual(len({r["email"] for r in feeds["accounts"]
                              if r["account"] == "acct-0"}), 2)

    def test_cohorts(self):
        from sources import generate
        feeds, truth = generate()
        invalid = [(name, errors(name, r)) for name in feeds for r in feeds[name]
                   if errors(name, r)]
        self.assertEqual(invalid, [("orders", ["cents"])] * 12)
        self.assertTrue(all(feeds.values()))
        positives = {r["source"] for r in feeds["outcomes"] if r["churn"]}
        self.assertEqual(positives, {r["source"] for r in feeds["cancellations"]})
        self.assertTrue(30 < len(positives) < 150)
        self.assertTrue(all(r["available"] > r["day"] for r in feeds["outcomes"]))
        self.assertTrue(any(r["available"] > r["day"] for r in feeds["usage"]))
        self.assertEqual(generate(20), generate(20))
        self.assertNotEqual(generate(20), generate(20, 42))

    def test_export(self):
        import hashlib
        import tempfile
        from pathlib import Path
        from export import export
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder) / "a"
            manifest = export(root, 60)
            self.assertEqual(manifest, export(Path(folder) / "b", 60))
            with self.assertRaises(FileExistsError):
                export(root, 60)
            for name, stats in manifest["feeds"].items():
                data = (root / (name + ".jsonl")).read_bytes()
                self.assertEqual(len(data.splitlines()), stats["rows"])
                self.assertEqual(hashlib.sha256(data).hexdigest(), stats["sha256"])
