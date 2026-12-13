import unittest
from validate_azure import validate_adf, validate_infra

class AzureDesign(unittest.TestCase):
    def test_adf_package(self):
        self.assertEqual(validate_adf(), {"pipeline":"CustomerArrival","activities":5,"enabled":False})

    def test_disabled_infrastructure(self):
        self.assertEqual(validate_infra(), {"resources":2,"deploymentEnabled":False})
