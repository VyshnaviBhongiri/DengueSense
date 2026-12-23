import pandas as pd
from evaluate import DATA, features

def test_features_ignore_current_and_future():
    df = pd.read_csv(DATA)
    changed = df.copy()
    last = df.date.max()
    changed.loc[changed.date == last, "cases"] = 9999
    cols = ["lag1", "lag12", "history_mean"]
    pd.testing.assert_frame_equal(features(df)[cols], features(changed)[cols])
