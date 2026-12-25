import unittest
import pandas as pd
from demand.app import analyze
from retrieval.app import evaluate
from forecast.app import backtest, scores
from streamlit.testing.v1 import AppTest

class Tests(unittest.TestCase):
    data = pd.read_csv("hour.csv")

    def test_totals(self):
        report = analyze(self.data)
        self.assertEqual(report.rides.sum(), 3292679)
        self.assertEqual(report.query("peak_rank == 1").hr.tolist(), [13, 17])

    def test_duplicates(self):
        with self.assertRaises(ValueError):
            analyze(pd.concat([self.data, self.data]))

    def test_rank(self):
        example = pd.DataFrame({"question":["hat", "zzz"], "document":["hat","cat"]})
        self.assertEqual(evaluate(example, 0).reciprocal_rank.tolist(), [1, 0])

    def test_future_target(self):
        original = backtest(self.data)
        changed = self.data.copy()
        changed.loc[changed.index[-1], "cnt"] += 999
        self.assertTrue(original.forecast.equals(backtest(changed).forecast))
        self.assertLess(scores(original)["forecast"], scores(original)["last_week"])

    def test_apps(self):
        for app in ("demand", "forecast", "retrieval"):
            page = AppTest.from_file(app+"/app.py").run(timeout=60)
            self.assertFalse(page.exception)
            self.assertEqual(len(page.metric), 3)
