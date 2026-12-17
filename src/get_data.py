"""Download the raw data for the project.

PM2.5: daily averages from the US Embassy monitor in Almaty and in Astana, from OpenAQ.
Weather: daily values for Almaty from Open-Meteo.

OpenAQ needs a free API key. Put it in an environment variable before running:
    export OPENAQ_API_KEY=your_key
    python src/get_data.py
"""
import os
import time

import pandas as pd
import requests

OPENAQ = "https://api.openaq.org/v3"
HEADERS = {"X-API-Key": os.environ.get("OPENAQ_API_KEY", "")}

# OpenAQ location ids of the two embassy monitors
LOCATIONS = {"almaty": 8876, "astana": 7094}

WEATHER_URL = (
    "https://archive-api.open-meteo.com/v1/archive"
    "?latitude=43.24&longitude=76.92&start_date=2020-04-01&end_date=2025-11-15"
    "&daily=temperature_2m_mean,temperature_2m_min,precipitation_sum,wind_speed_10m_max"
    "&timezone=Asia%2FAlmaty&format=csv"
)


def get(path, **params):
    """Call the OpenAQ API and return the list of results."""
    response = requests.get(f"{OPENAQ}{path}", headers=HEADERS, params=params, timeout=60)
    response.raise_for_status()
    return response.json()["results"]


def daily_pm25(location_id):
    """All daily PM2.5 averages for one monitor."""
    # find the PM2.5 sensor at this location
    location = get(f"/locations/{location_id}")[0]
    sensor_id = [s["id"] for s in location["sensors"] if s["parameter"]["name"] == "pm25"][0]

    # the API returns up to 1,000 days per page, so keep asking until a page is empty
    rows, page = [], 1
    while True:
        batch = get(f"/sensors/{sensor_id}/days", limit=1000, page=page)
        if not batch:
            break
        for day in batch:
            rows.append({
                "date": day["period"]["datetimeFrom"]["local"][:10],
                "pm25": day["value"],
                "hours_observed": (day.get("coverage") or {}).get("observedCount"),
            })
        page += 1
        time.sleep(1)  # stay under the rate limit
    return pd.DataFrame(rows)


if __name__ == "__main__":
    for city, location_id in LOCATIONS.items():
        daily_pm25(location_id).to_csv(f"data/{city}_pm25_daily.csv", index=False)
        print("saved", city)

    # the weather file is saved exactly as Open-Meteo returns it
    with open("data/almaty_weather_daily.csv", "w") as f:
        f.write(requests.get(WEATHER_URL, timeout=60).text)
    print("saved weather")
