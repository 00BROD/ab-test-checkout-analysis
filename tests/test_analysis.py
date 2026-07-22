import subprocess
import sys
import unittest
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


class ExperimentSmokeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        subprocess.run([sys.executable, "scripts/generate_experiment.py"], cwd=ROOT, check=True)
        run = subprocess.run(
            [sys.executable, "scripts/analyze_experiment.py"],
            cwd=ROOT, check=True, text=True, capture_output=True,
        )
        cls.output = run.stdout
        cls.df = pd.read_csv(ROOT / "data/experiment.csv")

    def test_seeded_design_shape(self):
        self.assertEqual(len(self.df), 50000)
        self.assertEqual(self.df.groupby("group").size().to_dict(), {"control": 25000, "variant": 25000})

    def test_primary_and_guardrail_direction(self):
        by_group = self.df.groupby("group").agg(conversion=("converted", "mean"), rpv=("revenue", "mean"))
        self.assertGreater(by_group.loc["variant", "conversion"], by_group.loc["control", "conversion"])
        self.assertLess(abs(by_group.loc["variant", "rpv"] - by_group.loc["control", "rpv"]), 0.55)

    def test_readout_avoids_false_equivalence_claim(self):
        self.assertIn("no equivalence margin was prespecified", self.output)
        self.assertIn("RPV sensitivity", self.output)
        self.assertIn("Ship?  NO", self.output)


if __name__ == "__main__":
    unittest.main()
