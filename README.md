# Bad Air Days in Almaty

**Can today's pollution and weather tell us if tomorrow's air will be unhealthy?**

Daniyal Malik · Data Bootcamp, Fall 2026 · Final Project

## The project

Almaty, Kazakhstan has some of the worst winter air in Central Asia. I built a model that predicts whether **tomorrow's** PM2.5 will be above the WHO daily limit of 15 µg/m³ (a "bad air day"), using only what is known **today**: recent PM2.5, today's weather, and the time of year.

**Start with the write-up: [`notebooks/03_final_report.ipynb`](notebooks/03_final_report.ipynb)**

## Results

Tested on 312 days in 2025 that the models never saw:

| Forecast | Accuracy | Precision | Recall |
|---|---|---|---|
| "Same as today" (baseline) | 78.2% | 78.9% | 78.9% |
| Logistic regression | 80.8% | 85.8% | 75.2% |
| **Random forest (final)** | **81.4%** | **84.1%** | **78.9%** |

- The random forest beats the simple guess by 3 points (10 more correct days). The gain comes from fewer false alarms.
- Recent pollution and the season do most of the work. Today's weather adds very little once those are known.
- The model is weakest in spring and autumn, when the air can go either way.

![Accuracy by season](figures/accuracy_by_season.png)

## What is in this repo

```
notebooks/
  01_eda.ipynb            explores the data
  02_modeling.ipynb       trains and tests the models
  03_final_report.ipynb   the full write-up (introduction, data, methods, results, conclusion)
src/
  features.py             cleaning and feature code shared by the notebooks
  style.py                chart colors and settings
  get_data.py             downloads the raw data
data/                     the raw data files
figures/                  charts saved by the notebooks
results/                  result tables saved by the modeling notebook
```

## Data

| File | Source |
|---|---|
| `data/almaty_pm25_daily.csv` | [OpenAQ](https://openaq.org), location 8876: daily PM2.5 from the US Embassy network monitor in Almaty, April 2020 to November 2025 |
| `data/astana_pm25_daily.csv` | OpenAQ, location 7094: the same for Astana, used only to explain why I chose Almaty |
| `data/almaty_weather_daily.csv` | [Open-Meteo](https://open-meteo.com) historical weather archive: daily temperature, precipitation and wind for Almaty |

## How to run it

```
pip install -r requirements.txt
jupyter notebook
```

Run the notebooks in order: `01_eda`, `02_modeling`, `03_final_report`. The data is already in the repo, so nothing needs to be downloaded.

To download the data again, get a free API key from OpenAQ and run:

```
export OPENAQ_API_KEY=your_key
python src/get_data.py
```

Tested with Python 3.13 on pandas 2.2 and 3.0, and scikit-learn 1.6 and 1.9. The results are the same on both.
