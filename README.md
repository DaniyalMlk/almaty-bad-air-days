# Bad Air Days in Almaty

Daniyal Malik · Data Bootcamp, Fall 2026

**Can I beat the guess that tomorrow's air will be like today's?**

[Read the report](notebooks/03_final_report.ipynb) · [Explore the data](notebooks/01_eda.ipynb) · [See the modeling](notebooks/02_modeling.ipynb)

I used daily PM2.5 readings from one monitor in Almaty, Kazakhstan, to predict whether the following day's mean would exceed 15 µg/m³. I took that cutoff from the [WHO 24-hour guideline](https://www.ncbi.nlm.nih.gov/books/NBK574591/table/ch3.tab6/). The forecasts use completed daily readings, historical weather and the time of year.

## What happened in 2025?

The random forest had the highest accuracy in five rounds of time-ordered cross-validation. Here are the results for 312 forecasts made from January 1 through November 12, 2025.

| Forecast | Accuracy | Precision | Recall | Missed bad days | False alarms |
|---|---:|---:|---:|---:|---:|
| Same as today | 78.2% | 78.9% | 78.9% | 34 | 34 |
| Logistic regression | 80.8% | 85.8% | 75.2% | 40 | 20 |
| Random forest | 81.4% | 84.1% | 78.9% | 34 | 24 |

The forest got ten more forecasts right than the baseline. Both caught 127 of 161 bad days. The forest gave ten fewer false alarms.

**Summer was the surprise.** The forest got 77 of 92 forecasts right without issuing a single warning. It missed all 15 bad days. The simple baseline caught seven. On [June 7](figures/june_forecasts.png), for example, PM2.5 reached 33.6 µg/m³ after two days above the cutoff. The baseline predicted a third bad day. The forest gave it a score of 0.404, below the 0.5 needed for a warning.

![Seasonal accuracy and recall for forecasts made in 2025](figures/accuracy_by_season.png)

In a follow-up check, a rule based only on the most common outcome for each month also got 254 forecasts right. It missed nine more bad days than the forest. The [daily predictions](results/forecasts.csv) show where they disagree.

## Data and code

- [OpenAQ daily means](https://docs.openaq.org/resources/measurements) from AirNow locations 8876 (Almaty) and 7094 (Astana). I used Astana only to compare data availability.
- [Open-Meteo historical weather](https://open-meteo.com/en/docs/historical-weather-api) for Almaty from April 2020 to November 2025. These are archived daily estimates. A live warning would need a separate check on availability at the forecast hour.
- [Feature code](src/features.py) handles cleaning, calendar alignment and the time split. [Style settings](src/style.py) are shared across figures. The notebooks write [charts](figures/) and [tables](results/).

## Reproduce the analysis

From the repository root, run the following commands in a Python environment.

```sh
python -m pip install -r requirements.txt
jupyter notebook
```

Run the notebooks from the notebooks folder in order, starting with 01, then 02, then 03. The saved report can also be opened directly. The analysis uses the CSV files already in the repository and requires no API key. These results use Python 3.12, pandas 2.2.3 and scikit-learn 1.8.0.

The optional [download script](src/get_data.py) queries external services using an OPENAQ_API_KEY environment variable. Run it only in a separate copy if you want fresh data. It writes over the CSVs, and the returned dates and monitors can change. Use the committed snapshots to reproduce the numbers above.
