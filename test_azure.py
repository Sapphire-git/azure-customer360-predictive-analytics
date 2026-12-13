import unittest
from validate_azure import validate_adf

class AzureDesign(unittest.TestCase):
    def test_adf_package(self):
        self.assertEqual(validate_adf(), {"pipeline":"CustomerArrival","activities":5,"enabled":False})
