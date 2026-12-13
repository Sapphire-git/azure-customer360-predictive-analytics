import unittest
from release_acceptance import inspect

class ReleaseInventory(unittest.TestCase):
    def test_section19_inventory(self):
        result=inspect()
        self.assertEqual(result["notebooks"],10)
        self.assertGreaterEqual(result["interviewQAs"],30)
        self.assertEqual(result["adf"]["activities"],5)
        self.assertIn("pyspark/delta",result["nativeRuntimeGaps"])
