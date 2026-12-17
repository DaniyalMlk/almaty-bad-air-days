"""Download the raw data for the project.

PM2.5: daily averages from the US Embassy network monitors in Almaty and Astana, from OpenAQ.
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

# city center coordinates, used to find the monitors nearby
CITIES = {"almaty": (43.24, 76.92), "astana": (51.13, 71.43)}

WEATHER_URL = (
    "https://archive-api.open-meteo.com/v1/archive"
    "?latitude=43.24&longitude=76.92&start_date=2020-04-01&end_date=2025-11-15"
    "&daily=temperature_2m_mean,temperature_2m_min,precipitation_sum,wind_speed_10m_max"
    "&timezone=Asia%2FAlmaty&format=csv"
)


def get(path, **params):
    """Call the OpenAQ API and return the list of results."""
    r = requests.get(f"{OPENAQ}{path}", headers=HEADERS, params=params, timeout=60)
    if r.status_code != 200:
        raise SystemExit(f"{path} -> HTTP {r.status_code}: {r.text[:300]}")
    return r.json()["results"]


def daily_pm25(sensor_id):
    """All daily averages for one sensor."""
    # the API returns up to 1,000 days per page, so keep asking until a page is empty
    rows, page = [], 1
    while True:
        batch = get(f"/sensors/{sensor_id}/days", limit=1000, page=page)
        if not batch:
            break
        for d in batch:
            rows.append({
                "date": d["period"]["datetimeFrom"]["local"][:10],
                "pm25": d["value"],
                "hours_observed": (d.get("coverage") or {}).get("observedCount"),
            })
        page += 1
        time.sleep(1)  # stay under the rate limit
    return pd.DataFrame(rows)


def save_city(name, lat, lon):
    """Find the embassy monitor within 25 km of the city and save its daily PM2.5."""
    for loc in get("/locations", coordinates=f"{lat},{lon}", radius=25000, limit=100):
        # AirNow is the provider name OpenAQ uses for the US Embassy monitors
        if (loc.get("provider") or {}).get("name") != "AirNow":
            continue
        for s in loc["sensors"]:
            if s["parameter"]["name"] == "pm25":
                df = daily_pm25(s["id"])
                df.to_csv(f"data/{name}_pm25_daily.csv", index=False)
                print(f"saved {name}: {len(df)} days from station {loc['id']}")


if __name__ == "__main__":
    for name, (lat, lon) in CITIES.items():
        save_city(name, lat, lon)

    # the weather file is saved exactly as Open-Meteo returns it
    with open("data/almaty_weather_daily.csv", "w") as f:
        f.write(requests.get(WEATHER_URL, timeout=60).text)
    print("saved weather")
