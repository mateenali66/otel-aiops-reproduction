"""A retrain of two models over five folds must build its tables without the Friedman ranking."""
import tempfile
import unittest
from pathlib import Path

import pandas as pd

from fdes.tables import build_tables


class TwoModelRun(unittest.TestCase):
    def test_friedman_is_skipped_below_three_models(self):
        archived = pd.read_csv(Path(__file__).resolve().parents[1] / "expected" / "model_results_per_fold.csv")
        two = archived[archived["model"].isin(["IsolationForest", "OneClassSVM"])]
        with tempfile.TemporaryDirectory() as tmp:
            results, tables = Path(tmp) / "results", Path(tmp) / "tables"
            results.mkdir()
            two.to_csv(results / "model_results.csv", index=False)
            pd.DataFrame({"model": ["IsolationForest", "OneClassSVM"], "fold": [1, 1],
                          "fusion_strategy": ["average", "average"],
                          "f1_score": [0.5, 0.5], "auc_roc": [0.5, 0.5]}
                         ).to_csv(results / "fusion_results.csv", index=False)
            manifest = build_tables(results, tables, Path(tmp) / "no_artifact_code")
            self.assertIn("table5_fusion.csv", manifest["written"])
            self.assertTrue(any(s.startswith("friedman_ranking.csv") for s in manifest["skipped"]))
            self.assertFalse((tables / "friedman_ranking.csv").exists())


if __name__ == "__main__":
    unittest.main()
