"""Regression tests for the fictional sample. Run python -m unittest."""
from pathlib import Path
import unittest

import run

ROOT = Path(__file__).resolve().parent

import tempfile
from unittest.mock import patch


class ForecastTest(unittest.TestCase):
    def setUp(self):
        self.path = ROOT / "snapshots.csv"

    def test_independent_projects(self):
        cohorts = run.prepare(self.path)
        ids = [{k for k, cutoff in subset} for subset, x, y in cohorts]
        self.assertEqual([len(s) for s in ids], [90, 30, 30])
        self.assertEqual(len(set.union(*ids)), 150)
        self.assertEqual(cohorts[-1][1].shape, (90, 5))

    def test_metrics(self):
        with tempfile.TemporaryDirectory() as directory, patch.object(run, 'R', Path(directory)):
            scores = run.evaluate(self.path)
            self.assertEqual(scores['plan']['MAE_days'], 39.30)
            self.assertEqual(scores['forest']['MAE_days'], 9.66)
            self.assertEqual(scores['whole_project_coverage'], 0.9)
            self.assertEqual(scores['half_width_days'], 27.04)

    def test_reject_future_labels(self):
        lines = self.path.read_text().splitlines()
        lines[1] = lines[1].rsplit(',', 1)[0] + ',2099-12-31'
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'future.csv'
            path.write_text('\n'.join(lines))
            with self.assertRaisesRegex(ValueError, 'unavailable'):
                run.prepare(path)
