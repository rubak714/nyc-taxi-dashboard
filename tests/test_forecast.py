import numpy as np
import pandas as pd

from experiments.forecast import FEATURES, WEEK, add_features, error


def series(trips) -> pd.DataFrame:
    time = pd.date_range("2025-01-06", periods=len(trips), freq="h")
    return pd.DataFrame({"zone_id": 1, "time": time, "trips": trips})


def test_a_forecast_never_sees_anything_younger_than_a_week():
    trips = np.random.default_rng(0).integers(1, 100, 7 * WEEK)
    changed = trips.copy()
    changed[-WEEK + 1 :] = 999  # everything less than a week before the last hour
    before, after = add_features(series(trips)), add_features(series(changed))
    pd.testing.assert_series_equal(before[FEATURES].iloc[-1], after[FEATURES].iloc[-1])


def test_the_simple_rules_look_at_the_same_hour():
    df = add_features(series(np.arange(6 * WEEK))).iloc[-1]
    assert df["last_week"] == df["trips"] - WEEK
    assert df["four_weeks"] == df["trips"] - 2.5 * WEEK


def test_the_error_is_the_share_of_all_trips():
    assert error(pd.Series([10, 30]), pd.Series([14, 26])) == 0.2
