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

    def test_preprocess(self):
        import pandas as pd
        x = pd.DataFrame({"a":[1.,2.,None,9.]})
        models = model.fit(x, [1,0,0,0])
        x.loc[0,"a"] = 999
        for pipe in models.values():
            self.assertEqual(pipe[0].statistics_[0], 2)
        self.assertEqual(models["prior"].predict_proba(x)[0,1], .25)

    def test_budget(self):
        import numpy as np
        self.assertEqual(model.policy([1,1]+[0]*8, np.arange(10,0,-1)/10), (1.,2,.9))
        self.assertGreater(model.policy([0,1], np.ones(2))[2], 1)

    def test_metrics(self):
        import numpy as np
        report = model.metrics([0,1,0,1], np.array([.1,.7,.2,.9]), .8)
        self.assertEqual(report["confusion"], [[2,0],[1,1]])
        self.assertEqual(report["recall"], .5)
        self.assertEqual(report["pr_auc"], 1.)

    def test_artifacts(self):
        import joblib
        import pandas as pd
        with model.TemporaryDirectory() as tmp:
            root = model.Path(tmp) / "v1"
            report = model.run(root)
            x, _ = list(model.cohorts())[-1]
            pipe = joblib.load(root / "pipeline.joblib")
            result = model.score(pipe,x,report)
            pd.testing.assert_series_equal(result.risk, pd.read_csv(root/"scores.csv").risk)
            with self.assertRaises(ValueError):
                model.score(pipe,x.iloc[:,::-1],report)

    def test_tracking_payload(self):
        from tracking import payload
        params, metrics = payload(dict(winner="tree", model_version="x", feature_version="v1",
                                       validation={"tree":{"threshold":.3}},
                                       test={"tree":{"ap":.4,"confusion":[[1,0],[1,0]]}}))
        self.assertEqual(params["threshold"], .3)
        self.assertEqual(metrics, {"tree_ap":.4})
