"""Small examples for checking dates, inputs and labels."""
import unittest
from io import StringIO

import numpy as np
import pandas as pd

from src.features import FEATURES, WEATHER_FEATURES, build_table, load_pm25, load_weather, split_by_time


class CleaningTests(unittest.TestCase):
    def test_keep_complete_days_in_date_order(self):
        raw = StringIO(
            "date,pm25,hours_observed\n"
            "2024-01-04,12,24\n"
            "2024-01-01,0,18\n"
            "2024-01-02,40,17\n"
            "2024-01-03,,24\n"
        )
        clean = load_pm25(raw)
        self.assertEqual(clean.date.dt.day.tolist(), [1, 4])
        self.assertEqual(clean.pm25.tolist(), [0, 12])

    def test_weather_columns_after_metadata(self):
        raw = StringIO(
            "latitude,longitude\n43.27,76.95\n\n"
            "time,mean,minimum,precipitation,wind\n2024-02-29,3,-2,0.5,11\n"
        )
        row = load_weather(raw).iloc[0]
        self.assertEqual(row.date, pd.Timestamp("2024-02-29"))
        self.assertEqual((row.temp_mean, row.temp_min, row.rain, row.wind_max), (3, -2, 0.5, 11))


class ForecastTests(unittest.TestCase):
    def setUp(self):
        self.dates = pd.date_range("2024-12-26", periods=10)
        self.pm = pd.DataFrame({"date": self.dates, "pm25": range(10, 20)})
        self.weather = pd.DataFrame({
            "date": self.dates, "temp_mean": range(10), "temp_min": -2,
            "rain": 0, "wind_max": 8,
        })
        self.table = build_table(self.pm, self.weather)

    def test_cutoff_is_strict(self):
        # December 31 is exactly 15. January 1 is 16.
        self.assertEqual(self.table.loc["2024-12-30", "bad_tomorrow"], 0)
        self.assertEqual(self.table.loc["2024-12-31", "bad_today"], 0)
        self.assertEqual(self.table.loc["2024-12-31", "bad_tomorrow"], 1)

    def test_lags_and_averages_include_today(self):
        day = self.table.loc["2025-01-02"]
        self.assertAlmostEqual(day.pm25_today, np.log1p(17))
        self.assertAlmostEqual(day.pm25_yesterday, np.log1p(16))
        self.assertAlmostEqual(day.pm25_3day_avg, np.log1p([15, 16, 17]).mean())
        self.assertAlmostEqual(day.pm25_7day_avg, np.log1p(range(11, 18)).mean())

    def test_minimum_history_and_last_target(self):
        # Four readings are enough for the weekly average. The last day has no target.
        self.assertEqual(self.table.index.tolist(), self.dates[3:-1].tolist())

    def test_gap_cannot_turn_a_two_day_jump_into_tomorrow(self):
        table = build_table(self.pm.drop(index=5), self.weather)
        self.assertEqual(table.index.tolist(), list(self.dates[[3, 7, 8]]))
        # The missing 15 leaves two readings in the three-day window.
        self.assertAlmostEqual(table.loc["2025-01-02", "pm25_3day_avg"], np.log1p([16, 17]).mean())

    def test_weather_matches_by_date(self):
        weather = self.weather.drop(index=5).iloc[::-1]
        table = build_table(self.pm, weather)
        self.assertNotIn(self.dates[5], table.index)
        self.assertEqual(table.loc["2025-01-01", "temp_mean"], 6)

    def test_future_changes_only_affect_the_label_at_forecast_time(self):
        date = self.dates[4]
        self.pm.loc[self.pm.date > date, "pm25"] += 50
        self.weather.loc[self.weather.date > date, WEATHER_FEATURES] += 10
        changed = build_table(self.pm, self.weather)
        self.assertNotEqual(self.table.loc[date, "bad_tomorrow"], changed.loc[date, "bad_tomorrow"])
        pd.testing.assert_frame_equal(self.table.loc[:date, FEATURES], changed.loc[:date, FEATURES])

    def test_split_uses_forecast_date(self):
        train, test = split_by_time(self.table)
        self.assertEqual(train.index.max(), pd.Timestamp("2024-12-31"))
        self.assertEqual(test.index.min(), pd.Timestamp("2025-01-01"))
        self.assertTrue(pd.concat([train, test]).equals(self.table))
