"""Extra comparisons on the training years only."""
import pandas as pd
from sklearn.base import clone
from sklearn.ensemble import GradientBoostingClassifier


def validation_checks(X, y, today, forest, cv):
    """Compare models on each fold, then vary the forest's training history."""
    boosting = GradientBoostingClassifier(
        n_estimators=100, learning_rate=0.05, max_depth=2, random_state=42
    )
    windows = [90, 155, 235, 310, 390, 465]
    comparison, curve = [], []

    for fold, (fit, val) in enumerate(cv.split(X), start=1):
        assert X.index[fit[-1]] + pd.Timedelta(days=1) <= X.index[val[0]]
        actual = y.iloc[val]

        def counts(pred):
            return {
                "fold": fold, "start": actual.index[0], "end": actual.index[-1],
                "forecasts": len(val), "correct": (actual == pred).sum(),
                "bad_days": actual.sum(), "caught": ((actual == 1) & (pred == 1)).sum(),
            }

        comparison.append({"model": "Persistence", **counts(today.iloc[val])})
        for name, model in [("Random forest", forest), ("Gradient boosting", boosting)]:
            fitted = clone(model).fit(X.iloc[fit], y.iloc[fit])
            comparison.append({"model": name, **counts(fitted.predict(X.iloc[val]))})

        # Each window must be evaluated on the same dates, including the longest one.
        if len(fit) >= max(windows):
            for size in windows:
                recent = fit[-size:]
                fitted = clone(forest).fit(X.iloc[recent], y.iloc[recent])
                curve.append({
                    "training_rows": size, "training_bad": y.iloc[recent].sum(),
                    **counts(fitted.predict(X.iloc[val])),
                })

    return pd.DataFrame(comparison), pd.DataFrame(curve)


def pooled_scores(rows, group):
    """Weight each forecast equally for accuracy and each bad day equally for recall."""
    total = rows.groupby(group)[["forecasts", "correct", "bad_days", "caught"]].sum()
    total["accuracy"] = total.correct / total.forecasts
    total["recall"] = total.caught / total.bad_days
    return total
