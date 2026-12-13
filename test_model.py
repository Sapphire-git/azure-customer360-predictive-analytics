import unittest
import model


class Experiment(unittest.TestCase):
    def test_overlap(self):
        with self.assertRaises(ValueError):
            list(model.split([{"customer":"x"}]*2))

    def test_splits(self):
        parts = list(model.cohorts())
        self.assertEqual([(len(x), int(y.sum())) for x,y in parts], [(290,49),(145,26),(145,23)])
        self.assertFalse(set(parts[0][0]) & {"customer","cutoff","churn","computed"})
        self.assertEqual(model.describe(*parts[0])["n"], 290)
