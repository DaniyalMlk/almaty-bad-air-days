# Bad Air Days in Almaty

Daniyal Malik · Data Bootcamp, Fall 2026

[Final report](notebooks/03_final_report.ipynb) · [Slides (PDF)](presentation/almaty_air_quality.pdf) · [PowerPoint with speaker notes](presentation/almaty_air_quality.pptx) · [Exploratory analysis](notebooks/01_eda.ipynb) · [Modeling](notebooks/02_modeling.ipynb)

**Can I beat the guess that tomorrow’s air will be like today’s?**

My random forest got 254 of 312 forecasts right in 2025. Simply repeating today’s answer got 244 right. Both caught 127 bad days. The difference came from ten fewer false alarms.

Then I looked at summer. The forest got 83.7% right without issuing a single warning.

![The forest caught every winter bad day and missed all 15 summer bad days.](figures/accuracy_by_season.png)

## What would a warning mean?

Imagine a school deciding whether to hold outdoor practice tomorrow. I wanted to know how often a warning would turn out to be unnecessary and how often a bad day would catch the school by surprise.

I called a day bad if the average concentration of fine particles (PM2.5) at one Almaty monitor exceeded **15 µg/m³**. I borrowed the value from the [WHO 24-hour guideline](https://www.ncbi.nlm.nih.gov/books/NBK574591/table/ch3.tab6/). The guideline refers to the 99th percentile of daily averages over a year. Here I used it to classify individual days.

I chose the model by accuracy, then counted misses and false alarms separately. The [CRISP-DM project brief](notebooks/03_final_report.ipynb) explains how I evaluated those trade-offs.

## Why Almaty?

I started with Astana, my hometown. Its monitor had no usable readings in 2020 or 2021. [Almaty gave me 452 more days](figures/almaty_vs_astana.png) across the two records.

I used [OpenAQ](https://docs.openaq.org/resources/measurements) data from AirNow station 8876 in Almaty. Between April 9, 2020 and November 14, 2025, 294 dates had no record and 251 more fell short of 18 hourly readings. That left 1,501 usable days. Of those, 823 exceeded the cutoff.

![Daily PM2.5 at the Almaty monitor, with gaps where too few readings were available.](figures/pm25_over_time.png)

The longest gap lasted 129 days, from May through early September 2022. Losing those months matters because the air was usually cleaner in summer. About 96% of winter readings exceeded the cutoff, compared with 4% in August.

![Share of usable days above the cutoff by month.](figures/bad_days_by_month.png)

## How I tested the forecasts

A bad day followed 84% of bad days, compared with 18% of days at or below the cutoff. That made repeating today’s classification, also called persistence, a useful benchmark.

I joined the readings to [Open-Meteo historical weather](https://open-meteo.com/en/docs/historical-weather-api) by local date. I kept gaps on the calendar so that a missing Tuesday couldn’t turn Wednesday into Monday’s prediction target. Requiring recent pollution history, weather and an answer for the following day left 1,242 forecasts.

![The training period expands over five validation rounds. The 2025 forecasts are held back.](figures/time_split.png)

I trained logistic regression and a random forest on ten inputs covering recent PM2.5, weather and time of year. I used 930 forecast dates through December 2024 for model development. Each validation round tested the next 155 forecasts. The random forest averaged 87.0% accuracy, ahead of logistic regression at 85.9% and persistence at 84.8%. I kept the forest for the final comparison.

### 312 forecasts made from January 1 to November 12, 2025

| Forecast | Accuracy | Precision | Recall | Missed bad days | False alarms |
|---|---:|---:|---:|---:|---:|
| Same as today | 78.2% | 78.9% | 78.9% | 34 | 34 |
| Logistic regression | 80.8% | 85.8% | 75.2% | 40 | 20 |
| Random forest | 81.4% | 84.1% | 78.9% | 34 | 24 |

Compared with persistence, the forest corrected 29 mistakes and made 19 new ones. I resampled the [daily forecasts](results/forecasts.csv) in blocks of seven, 10,000 times. The middle 95% of the accuracy differences ranged from −0.6 to +6.7 percentage points. I wouldn’t count on the lead repeating next year.

## What happened on June 7?

On June 7, the daily mean reached 33.6 µg/m³, the highest reading the forest missed. Both previous days were above 15. Persistence called for a third bad day. The forest scored it at 0.404, short of the 0.5 needed for a warning.

![June readings and the forest’s warning scores around the June 7 peak.](figures/june_forecasts.png)

Over the summer, persistence caught seven of 15 bad days and raised eight false alarms. The forest stayed silent and finished just one correct forecast ahead, 77 to 76. [Lowering the threshold](figures/thresholds.png) to 0.4 would have caught June 7, but only one other summer bad day.

## Would more training data help?

I went back to the training years and tested six lengths of history on the same 465 validation dates. In the last round, the air exceeded the cutoff on just six of the 90 most recent training targets. That jumped to 72 of the next 155. The model struggled when its recent history covered so little of the seasonal cycle.

![Validation accuracy and recall as the forest gets more training history.](figures/learning_curve.png)

Accuracy rose from 46.7% with 90 rows to 84.7% with 155. Increasing the window from 310 to 465 added just four correct answers. I also tried [gradient boosting](results/validation_folds.csv) across all five validation rounds. It scored 85.5%. I had tuned the forest but tried only one boosting configuration, so I treated this as a follow-up.

## What I’d try next

I’d keep the simple rule for summer while testing an earlier warning. These forecasts assume a completed day’s readings and archived weather. At 6 p.m., I’d have to use only the readings available then, plus forecasts for tomorrow’s wind and rain. I’d choose a warning threshold on earlier dates and test it for a full year at a second monitor.

## Reproduce the analysis

I used Python 3.12. From the repository root, run these commands in a fresh environment.

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
jupyter notebook
```

Run [01](notebooks/01_eda.ipynb), [02](notebooks/02_modeling.ipynb) and [03](notebooks/03_final_report.ipynb) in order. The notebooks use the saved [data](data/) and [Python code](src/) to rebuild the [figures](figures/), [results](results/) and report. Run the tests again to check the new outputs.

No API key is needed. The optional [download script](src/get_data.py) needs an `OPENAQ_API_KEY` and overwrites the CSVs. Use a separate copy for fresh downloads because the available dates and monitors can change.
