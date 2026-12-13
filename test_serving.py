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

    def test_kpis(self):
        import pandas as pd
        import sqlite3
        from serving import publish
        p = pd.DataFrame(dict(customer=list("abc"),cutoff=["d"]*3,active=[1,1,0],
                              spend=[500,100,0],mrr=[200,100,0],sessions=[3,6,0],segment=["x"]*3))
        s = pd.DataFrame(dict(customer=list("ab"),cutoff=["d"]*2,risk=[.8,.1],flagged=[1,0],
                              model=["m"]*2,threshold=[.5]*2,feature_version=["v"]*2))
        o = pd.DataFrame(dict(customer=["a","b"],cutoff=["d"]*2,churn=[1,0]))
        with sqlite3.connect(":memory:") as db:
            row = publish(db,p,s,o).iloc[0]
            self.assertEqual(list(row),["d",3,2,600,200,300,150,2,1,200,3,2,.5,.5])
            self.assertEqual(db.execute("select sum(paid_cents) from segments").fetchone()[0],600)
        with self.assertRaises(sqlite3.IntegrityError):
            publish(sqlite3.connect(":memory:"),p,pd.concat([s,s]),o)
