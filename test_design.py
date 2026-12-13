from pathlib import Path
import unittest


class Design(unittest.TestCase):
    def test_read_only(self):
        sql = Path("synapse.sql").read_text().upper()
        self.assertNotRegex(sql,r"\b(INSERT|UPDATE|DELETE|MERGE|DROP|TRUNCATE)\b")
        self.assertEqual(sql.count("CREATE VIEW"),5)
        self.assertEqual(sql.count("FORMAT='PARQUET'"),2)
