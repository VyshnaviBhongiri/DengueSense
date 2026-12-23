
"""Fetch monthly historical weather for DengueSense regions."""

import json
import urllib.parse
import urllib.request
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

GEO = "https://geocoding-api.open-meteo.com/v1/search"
ARCHIVE = "https://archive-api.open-meteo.com/v1/archive"

VARS = "temperature_2m_mean,precipitation_sum,relative_humidity_2m_mean"

ALIASES = {
    "Medchal-Malkajgiri": ["Medchal", "Malkajgiri"],
    "Ranga Reddy": ["Ibrahimpatnam"],
}

EXPECTED_ADMIN2 = {
    "Medchal-Malkajgiri": "Medchal Malkajgiri",
    "Ranga Reddy": "Ranga Reddy",
}


def get(url, params):
    query = urllib.parse.urlencode(params)
    with urllib.request.urlopen(f"{url}?{query}", timeout=30) as response:
        return json.load(response)


def monthly(daily):
    df = pd.DataFrame(daily)

    if df.empty:
        return []

    df["month"] = df["time"].str[:7]

    result = []

    for month, values in df.groupby("month"):
        result.append({
            "month": month,
            "temp": round(float(values["temperature_2m_mean"].mean()), 1),
            "rain": round(float(values["precipitation_sum"].sum()), 1),
            "humidity": round(
                float(values["relative_humidity_2m_mean"].mean()), 1
            )
        })

    return result


def fetch(region, start, end, get=get):
    names = [region] + ALIASES.get(region, [])
    expected = EXPECTED_ADMIN2.get(region)

    hit = None

    for name in names:
        response = get(GEO, {
            "name": name,
            "count": 10,
            "countryCode": "IN"
        })

        hits = response.get("results", [])

        if expected:
            hit = next(
                (
                    h for h in hits
                    if str(h.get("admin1", "")).casefold() == "telangana"
                    and str(h.get("admin2", "")).casefold()
                    == expected.casefold()
                ),
                None
            )
        else:
            hit = next(
                (
                    h for h in hits
                    if str(h.get("admin1", "")).casefold() == "telangana"
                ),
                None
            )

        if hit:
            break

    if not hit:
        return None

    weather = get(ARCHIVE, {
        "latitude": hit["latitude"],
        "longitude": hit["longitude"],
        "start_date": start,
        "end_date": end,
        "daily": VARS,
        "timezone": "Asia/Kolkata"
    })

    return {
        "region": region,
        "matched": hit["name"],
        "lat": hit["latitude"],
        "lon": hit["longitude"],
        "months": monthly(weather["daily"])
    }


def main():
    csv_path = ROOT / "data" / "dengue_data.csv"
    output_path = ROOT / "frontend" / "public" / "weather.json"

    df = pd.read_csv(csv_path)
    df["date"] = pd.to_datetime(df["date"])

    start = df["date"].min().strftime("%Y-%m-%d")
    end = (
        df["date"].max() + pd.offsets.MonthEnd(0)
    ).strftime("%Y-%m-%d")

    results = []

    print("DengueSense Weather Generator")
    print("-----------------------------")

    for region in df["region"].dropna().unique():
        try:
            row = fetch(region, start, end)

            if row is None:
                print(f"{region}: no verified match")
                continue

            region_df = df[df["region"] == region].copy()
            region_df["month"] = region_df["date"].dt.strftime("%Y-%m")

            cases = region_df.groupby("month")["cases"].sum()

            for item in row["months"]:
                item["cases"] = (
                    int(cases[item["month"]])
                    if item["month"] in cases.index else None
                )

            results.append(row)

            print(
                f"{region}: matched {row['matched']} "
                f"({len(row['months'])} months)"
            )

        except Exception as exc:
            print(f"{region}: FAILED - {exc}")

    if results:
        output_path.parent.mkdir(parents=True, exist_ok=True)

        output_path.write_text(
            json.dumps(results, indent=2, ensure_ascii=False),
            encoding="utf-8"
        )

        print("-----------------------------")
        print(f"SUCCESS: {len(results)} regions saved.")
    else:
        print("No data generated. Existing JSON preserved.")


if __name__ == "__main__":
    main()
