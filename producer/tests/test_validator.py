"""
Unit tests for the event validator (Telangana dataset).
Run from producer/: python -m pytest tests/ -v
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from validator import EventValidator
from models import DengueEvent


def test_valid_row():
    v = EventValidator()
    event, rejected = v.validate({
        "date": "2024-07-01",
        "region": "Hyderabad",
        "cases": 187,
        "deaths": 0,
    })
    assert rejected is None
    assert event is not None
    assert event.region == "Hyderabad"
    assert event.cases == 187
    assert len(event.event_id) == 32


def test_date_alias_event_date():
    v = EventValidator()
    event, rejected = v.validate({
        "event_date": "2024-08-01",
        "region": "Ranga Reddy",
        "cases": 260,
        "deaths": 0,
    })
    assert rejected is None
    assert event.event_date.isoformat() == "2024-08-01"


def test_stable_event_id():
    v = EventValidator()
    row = {"date": "2024-01-01", "region": "Khammam", "cases": 10, "deaths": 0}
    e1, _ = v.validate(row)
    e2, _ = v.validate(row)
    assert e1.event_id == e2.event_id


def test_all_telangana_regions():
    v = EventValidator()
    for region in ["Hyderabad", "Khammam", "Medchal-Malkajgiri", "Nizamabad", "Ranga Reddy"]:
        event, rejected = v.validate({
            "date": "2024-01-01", "region": region, "cases": 1, "deaths": 0
        })
        assert rejected is None, region
        assert event.region == region


def test_unknown_region():
    v = EventValidator()
    event, rejected = v.validate({
        "date": "2024-01-01", "region": "Delhi", "cases": 3, "deaths": 0
    })
    assert event is None
    assert "Unknown region" in rejected.rejection_reason


def test_deaths_exceed_cases():
    v = EventValidator()
    event, rejected = v.validate({
        "date": "2024-01-01", "region": "Hyderabad", "cases": 2, "deaths": 5
    })
    assert event is None
    assert rejected is not None


def test_negative_cases():
    v = EventValidator()
    event, rejected = v.validate({
        "date": "2024-01-01", "region": "Hyderabad", "cases": -1, "deaths": 0
    })
    assert event is None


def test_invalid_date():
    v = EventValidator()
    event, rejected = v.validate({
        "date": "not-a-date", "region": "Hyderabad", "cases": 1, "deaths": 0
    })
    assert event is None
    assert "Invalid date" in rejected.rejection_reason


def test_peak_season_high_cases():
    """July-Aug spikes in the real dataset should be accepted."""
    v = EventValidator()
    event, rejected = v.validate({
        "date": "2024-08-01", "region": "Hyderabad", "cases": 356, "deaths": 0
    })
    assert rejected is None
    assert event.cases == 356
