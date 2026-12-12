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
