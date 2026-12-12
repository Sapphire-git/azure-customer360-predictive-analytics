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
