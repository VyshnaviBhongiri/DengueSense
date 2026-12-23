"""Forecast the month after the last data point; risk = rank against region history."""
import json
import numpy as np, pandas as pd
import shap
from sklearn.ensemble import RandomForestRegressor
from evaluate import DATA, FEATURES, features

df = pd.read_csv(DATA)
target = (pd.to_datetime(df.date.max()) + pd.DateOffset(months=1)).strftime("%Y-%m-%d")
future = pd.DataFrame({"date": target, "region": df.region.unique(), "cases": 0, "deaths": 0})
table = features(pd.concat([df, future]))
train, nxt = table[table.date < target], table[table.date == target]

def fit(t):
    return RandomForestRegressor(random_state=42).fit(t[FEATURES], t.cases)

errors = []
for m in sorted(train.date.unique())[-6:]:
    test = train[train.date == m]
    errors += list(test.cases - fit(train[train.date < m]).predict(test[FEATURES]))
spread = float(np.quantile(np.abs(errors), 0.8))

model = fit(train)
contrib = shap.TreeExplainer(model).shap_values(nxt[FEATURES])
rows = []
for region, p, c in zip(nxt.region, model.predict(nxt[FEATURES]), contrib):
    top = sorted(zip(FEATURES, c), key=lambda x: -abs(x[1]))[:3]
    drivers = ", ".join(f"{n} {v:+.0f}" for n, v in top)
    q = df[df.region == region].cases.quantile([0.5, 0.75, 0.9]).values
    risk = ["LOW", "MODERATE", "HIGH", "CRITICAL"][int((p >= q).sum())]
    rows.append(dict(region=region, month=target[:7], cases=round(float(p)),
                     low=max(0, round(p - spread)), high=round(p + spread), risk=risk, drivers=drivers))
out = DATA.parents[1] / "frontend" / "public" / "forecasts.json"
out.parent.mkdir(exist_ok=True)
out.write_text(json.dumps(rows, indent=2))
print(pd.DataFrame(rows).to_string(index=False))

observed = df[["date", "region", "cases"]].assign(type="observed", low="", high="", risk="")
predicted = pd.DataFrame(rows).rename(columns={"month": "date"})
predicted = predicted[["date", "region", "cases", "low", "high", "risk"]].assign(type="predicted")
pd.concat([observed, predicted]).assign(source="dengue_data.csv (provenance unverified)").to_csv(
    out.parent / "report.csv", index=False)
