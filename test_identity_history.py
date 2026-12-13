import sqlite3
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from export import export
from bronze import ingest
from silver import audit_identity


class IdentityHistory(unittest.TestCase):
    def test_durable(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            export(root/"feed",32)
            db = sqlite3.connect(root/"audit.db")
            ingest(db,root/"feed","a",1)
            for day in ("2024-12-01","2025-01-01","2025-01-01"):
                audit_identity(db,day)
            db.close()
            db = sqlite3.connect(root/"audit.db")
            rows = db.execute("""SELECT customer,reason FROM identity_history
                                 WHERE source='acct-0' ORDER BY revision""").fetchall()
            self.assertEqual(rows,[("C00000","unique email"),(None,"conflict")])
            self.assertFalse(db.execute("SELECT 1 FROM identity_history WHERE evidence LIKE '%@%'").fetchone())
            db.close()
