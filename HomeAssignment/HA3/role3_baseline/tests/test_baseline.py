import csv
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class BaselineTests(unittest.TestCase):
    def test_baseline_runs_and_outputs_21_rows(self):
        subprocess.run([sys.executable, str(ROOT / "baseline" / "run_baseline.py")], check=True, cwd=ROOT)
        with (ROOT / "baseline" / "predictions.csv").open(encoding="utf-8", newline="") as f:
            predictions = list(csv.DictReader(f))
        with (ROOT / "baseline" / "error_analysis.csv").open(encoding="utf-8", newline="") as f:
            audit = list(csv.DictReader(f))
        self.assertEqual(len(predictions), 21)
        self.assertEqual(len(audit), 21)
        self.assertEqual(len({r["expression_id"] for r in predictions}), 21)

    def test_missing_expression_is_explicitly_excluded(self):
        data = json.loads((ROOT / "results" / "metrics.json").read_text(encoding="utf-8"))
        self.assertEqual(data["missing_batch1_annotation"]["expression_id"], "EXP_10")
        self.assertFalse(data["missing_batch1_annotation"]["included_in_metrics"])

    def test_rule_uses_expression_span_only(self):
        sys.path.insert(0, str(ROOT / "baseline"))
        from rules import predict
        p = predict("carrying that guilt")
        self.assertEqual(p["predicted_primary"], "BURDEN")
        self.assertNotIn("FORCE", p["predicted_schemas"])


if __name__ == "__main__":
    unittest.main()
