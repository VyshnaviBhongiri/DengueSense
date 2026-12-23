"""One-month-ahead evaluation with expanding-window, chronological testing."""
from pathlib import Path
import numpy as np, pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from xgboost import XGBRegressor

DATA = Path(__file__).parents[1] / "data" / "dengue_data.csv"
FEATURES = ["lag1", "lag2", "lag3", "lag12", "month_sin", "month_cos"]

def features(df):
    df = df.sort_values(["region", "date"]).copy()
    g = df.groupby("region").cases
    for n in (1, 2, 3, 12):
        df[f"lag{n}"] = g.shift(n)
    df["history_mean"] = g.transform(lambda s: s.shift().expanding().mean())
    m = pd.to_datetime(df.date).dt.month
    df["month_sin"], df["month_cos"] = np.sin(2*np.pi*m/12), np.cos(2*np.pi*m/12)
    return df.dropna()

def evaluate(df, test_months=6):
    df = features(df)
    out = []
    for month in sorted(df.date.unique())[-test_months:]:
        train, test = df[df.date < month], df[df.date == month]
        r = test[["cases"]].copy()
        r["historical_mean"], r["last_value"], r["seasonal_naive"] = test.history_mean, test.lag1, test.lag12
        for name, model in (("linear", LinearRegression()),
                            ("random_forest", RandomForestRegressor(random_state=42)),
                            ("xgboost", XGBRegressor(n_estimators=100, max_depth=3, random_state=42))):
            r[name] = model.fit(train[FEATURES], train.cases).predict(test[FEATURES])
        out.append(r)
    r = pd.concat(out)
    y = r.pop("cases")
    return pd.DataFrame({"MAE": r.sub(y, axis=0).abs().mean(),
                         "RMSE": np.sqrt(r.sub(y, axis=0).pow(2).mean())}).sort_values("MAE").round(2)

if __name__ == "__main__":
    print(evaluate(pd.read_csv(DATA)).to_string())
