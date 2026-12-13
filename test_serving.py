import unittest
from unittest.mock import patch
import numpy as np
from serving import batch, COLUMNS


class Serving(unittest.TestCase):
    def test_unlabelled(self):
        class Pipe:
            def predict_proba(self, x):
                return np.array([[.3,.7]] * len(x))
        report = dict(winner="a", validation={"a":{"threshold":.6}},
                      model_version="x", feature_version="v1")
        with patch("serving.features", return_value={"new":{"values":dict.fromkeys(COLUMNS,1)}}):
            row = batch(None,"2025-10-01",Pipe(),report).iloc[0]
            self.assertTrue(row.flagged)
            self.assertEqual(row.customer,"new")
