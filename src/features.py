"""Cleaning and feature code shared by the notebooks."""
import numpy as np
import pandas as pd

WHO_LIMIT = 15     # WHO 24-hour guideline for PM2.5, in micrograms per cubic meter
MIN_HOURS = 18     # a day needs at least this many hourly readings to count
TEST_START = "2025-01-01"   # days from this date on are the test set

# Inputs are dated today or earlier. The archive does not give publication times.
PM_FEATURES = ["pm25_today", "pm25_yesterday", "pm25_3day_avg", "pm25_7day_avg"]
WEATHER_FEATURES = ["temp_mean", "temp_min", "wind_max", "rain"]
SEASON_FEATURES = ["season_sin", "season_cos"]
FEATURES = PM_FEATURES + WEATHER_FEATURES + SEASON_FEATURES


def load_pm25(path):
    """Read a daily PM2.5 file and keep only days with enough hourly readings."""
    df = pd.read_csv(path, parse_dates=["date"])
    df = df[df["pm25"].notna() & (df["hours_observed"] >= MIN_HOURS)]
    return df.sort_values("date").reset_index(drop=True)


def load_weather(path):
    """Read the Open-Meteo file. The first 3 lines describe the location, so skip them."""
    df = pd.read_csv(path, skiprows=3)
    df.columns = ["date", "temp_mean", "temp_min", "rain", "wind_max"]
    df["date"] = pd.to_datetime(df["date"])
    return df


def build_table(pm, weather):
    """Make one row per day with today's features and tomorrow's answer."""
    # put the readings on a full calendar so a missing day stays missing
    calendar = pd.date_range(pm["date"].min(), pm["date"].max())
    pm25 = pm.set_index("date")["pm25"].reindex(calendar)

    table = pd.DataFrame(index=calendar)
    table.index.name = "date"

    # pollution history, on a log scale because PM2.5 has a few very high days
    log_pm = np.log1p(pm25)
    table["pm25_today"] = log_pm
    table["pm25_yesterday"] = log_pm.shift(1)
    table["pm25_3day_avg"] = log_pm.rolling(3, min_periods=2).mean()
    table["pm25_7day_avg"] = log_pm.rolling(7, min_periods=4).mean()

    # today's weather
    table = table.join(weather.set_index("date"))

    # time of year as two numbers, so that December and January are close together
    day_of_year = table.index.dayofyear
    table["season_sin"] = np.sin(2 * np.pi * day_of_year / 365.25)
    table["season_cos"] = np.cos(2 * np.pi * day_of_year / 365.25)

    # raw values kept for charts and for the baseline
    table["pm25_raw_today"] = pm25
    table["pm25_raw_tomorrow"] = pm25.shift(-1)

    # keep only days where today, yesterday and tomorrow all have readings
    table = table.dropna()

    # the answer: is tomorrow above the project cutoff?
    table["bad_tomorrow"] = (table["pm25_raw_tomorrow"] > WHO_LIMIT).astype(int)
    table["bad_today"] = (table["pm25_raw_today"] > WHO_LIMIT).astype(int)
    return table


def split_by_time(table):
    """Split by forecast date. The corresponding target is one calendar day later."""
    train = table[table.index < TEST_START]
    test = table[table.index >= TEST_START]
    return train, test
