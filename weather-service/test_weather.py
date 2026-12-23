from fetch_weather import fetch

def fake(url, params):
    if "geocoding" in url:
        return {"results": [{"name": "X", "admin1": "Telangana", "latitude": 1, "longitude": 2}]}
    return {"daily": {"time": ["2024-01-01", "2024-01-02"], "temperature_2m_mean": [20, 22],
                      "precipitation_sum": [1, 2], "relative_humidity_2m_mean": [50, 60]}}

def test_monthly_aggregation():
    m = fetch("X", "a", "b", get=fake)["months"][0]
    assert (m["temp"], m["rain"], m["humidity"]) == (21.0, 3.0, 55.0)

def test_no_match_is_skipped():
    assert fetch("X", "a", "b", get=lambda u, p: {}) is None
