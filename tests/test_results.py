"""Recompute the reported results from the saved daily predictions."""
import unittest
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import TimeSeriesSplit
from sklearn.metrics import accuracy_score, precision_score, recall_score, roc_auc_score

from src.features import build_table, load_pm25, load_weather, split_by_time

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"


class ResultsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pm = load_pm25(ROOT / "data/almaty_pm25_daily.csv")
        weather = load_weather(ROOT / "data/almaty_weather_daily.csv")
        cls.train, cls.test = split_by_time(build_table(pm, weather))
        cls.days = pd.read_csv(RESULTS / "forecasts.csv", parse_dates=["forecast_date", "target_date"])
        cls.scores = pd.read_csv(RESULTS / "test_results.csv", index_col="model")

    def test_dates_labels_and_persistence(self):
        d = self.days
        self.assertTrue(d.forecast_date.is_unique)
        self.assertTrue(pd.DatetimeIndex(d.forecast_date).equals(self.test.index))
        self.assertTrue((d.target_date == d.forecast_date + pd.Timedelta(days=1)).all())
        np.testing.assert_array_equal(d.actual, self.test.bad_tomorrow)
        np.testing.assert_array_equal(d.persistence, self.test.bad_today)

    def test_validation_targets_are_known_by_the_next_forecast(self):
        dates = self.train.index
        for fit, validate in TimeSeriesSplit(n_splits=5).split(dates):
            last_target = dates[fit[-1]] + pd.Timedelta(days=1)
            self.assertLessEqual(last_target, dates[validate[0]])

    def test_calendar_uses_training_targets_by_month(self):
        months = (self.train.index + pd.Timedelta(days=1)).month
        rates = self.train.bad_tomorrow.groupby(months).mean()
        predictions = self.days.target_date.dt.month.map(rates) > 0.5
        np.testing.assert_array_equal(self.days.month_rule, predictions)

    def test_accuracy_precision_and_recall(self):
        names = {
            "persistence": "Same as today (baseline)",
            "logistic": "Logistic regression",
            "forest": "Random forest (final)",
        }
        for column, name in names.items():
            with self.subTest(model=name):
                actual, pred = self.days.actual, self.days[column]
                row = self.scores.loc[name]
                self.assertAlmostEqual(row.accuracy, accuracy_score(actual, pred))
                self.assertAlmostEqual(row.precision, precision_score(actual, pred))
                self.assertAlmostEqual(row.recall, recall_score(actual, pred))

    def test_forest_scores_and_auc(self):
        d = self.days
        self.assertTrue(d.forest_score.between(0, 1).all())
        np.testing.assert_array_equal(d.forest, d.forest_score > 0.5)
        self.assertAlmostEqual(self.scores.loc["Random forest (final)", "auc"],
                               roc_auc_score(d.actual, d.forest_score))

    def test_threshold_errors(self):
        d = self.days
        thresholds = pd.read_csv(RESULTS / "thresholds.csv", index_col="threshold")
        for threshold, row in thresholds.iterrows():
            with self.subTest(threshold=threshold):
                warn = d.forest_score >= threshold
                self.assertEqual(row["bad days missed"], ((d.actual == 1) & ~warn).sum())
                self.assertEqual(row["false alarms"], ((d.actual == 0) & warn).sum())

    def test_seasonal_warnings_and_misses(self):
        seasons = pd.read_csv(RESULTS / "by_season.csv", index_col="date")
        labels = ["Winter", "Spring", "Summer", "Autumn"]
        for index, label in enumerate(labels):
            with self.subTest(season=label):
                d = self.days[(self.days.forecast_date.dt.month % 12) // 3 == index]
                row = seasons.loc[label]
                self.assertEqual(row.days, len(d))
                self.assertEqual(row.warnings, d.forest.sum())
                self.assertEqual(row["bad days"], d.actual.sum())
                self.assertEqual(row.caught, (d.actual * d.forest).sum())
                self.assertEqual(row["baseline caught"], (d.actual * d.persistence).sum())

    def test_models_share_the_same_validation_dates(self):
        scores = pd.read_csv(RESULTS / "validation_folds.csv", parse_dates=["start", "end"])
        folds = TimeSeriesSplit(n_splits=5).split(self.train)
        for fold, (_, val) in enumerate(folds, 1):
            rows = scores[scores.fold == fold].set_index("model")
            self.assertCountEqual(rows.index, ["Persistence", "Random forest", "Gradient boosting"])
            dates = self.train.iloc[val]
            self.assertTrue((rows.start == dates.index[0]).all())
            self.assertTrue((rows.end == dates.index[-1]).all())
            self.assertTrue((rows.forecasts == len(val)).all())
            self.assertTrue((rows.bad_days == dates.bad_tomorrow.sum()).all())
            correct = (dates.bad_today == dates.bad_tomorrow).sum()
            self.assertEqual(rows.loc["Persistence", "correct"], correct)

    def test_learning_curve_varies_only_training_history(self):
        curve = pd.read_csv(RESULTS / "learning_curve.csv", parse_dates=["start", "end"])
        folds = list(TimeSeriesSplit(n_splits=5).split(self.train))
        self.assertEqual(set(curve.fold), {3, 4, 5})
        for fold, rows in curve.groupby("fold"):
            fit, val = folds[fold - 1]
            self.assertCountEqual(rows.training_rows, [90, 155, 235, 310, 390, 465])
            for row in rows.itertuples():
                self.assertLessEqual(row.training_rows, len(fit))
                history = self.train.iloc[fit[-row.training_rows:]]
                self.assertEqual(row.training_bad, history.bad_tomorrow.sum())
                self.assertEqual(row.start, self.train.index[val[0]])
                self.assertEqual(row.end, self.train.index[val[-1]])
                self.assertEqual(row.forecasts, len(val))
                self.assertEqual(row.bad_days, self.train.bad_tomorrow.iloc[val].sum())
