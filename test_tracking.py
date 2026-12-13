import json
import tempfile
import unittest
from pathlib import Path
from tracking import track_local, load_local

class LocalTracking(unittest.TestCase):
    def test_record_and_reload(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            report={"winner":"logistic","model_version":"retention-1","feature_version":"customer-v1",
                    "validation":{"logistic":{"threshold":0.42}},
                    "test":{"logistic":{"precision":0.3,"confusion":[[1,2],[3,4]]}}}
            (root/"evaluation.json").write_text(json.dumps(report))
            (root/"pipeline.joblib").write_bytes(b"synthetic-model")
            run=track_local(root)
            loaded=load_local(root,run)
            self.assertEqual(loaded["model_version"],"retention-1")
            self.assertEqual(json.loads(loaded["metrics"])["logistic_precision"],0.3)
            self.assertEqual(Path(loaded["artifact_dir"]).joinpath("pipeline.joblib").read_bytes(),b"synthetic-model")
            with self.assertRaises(KeyError):
                load_local(root,"missing")
