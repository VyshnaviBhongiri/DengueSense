#!/usr/bin/env python3
"""
Seed PostgreSQL directly from dengue_data.csv (bypass Kafka/Spark for quick demo).
Still uses the same validator + stable event IDs + idempotent inserts.

Usage (from project root, with producer venv active and Postgres up):
  python scripts/seed_from_csv.py
  python scripts/seed_from_csv.py --csv data/dengue_data.csv
"""

from __future__ import annotations
import argparse
import csv
import sys
from datetime import datetime, timezone
from pathlib import Path

# Import producer modules
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "producer" / "src"))

from config import config
from validator import EventValidator

try:
    import psycopg2
    from psycopg2.extras import execute_batch
except ImportError:
    print("Install psycopg2-binary: pip install psycopg2-binary")
    sys.exit(1)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--csv", default=str(ROOT / "data" / "dengue_data.csv"))
    parser.add_argument("--host", default="localhost")
    parser.add_argument("--port", type=int, default=5432)
    parser.add_argument("--db", default="denguesense")
    parser.add_argument("--user", default="denguesense")
    parser.add_argument("--password", default="denguesense_dev")
    args = parser.parse_args()

    path = Path(args.csv)
    if not path.exists():
        print(f"CSV not found: {path}")
        sys.exit(1)

    validator = EventValidator()
    events = []
    rejected = 0
    with path.open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            event, rej = validator.validate(row)
            if rej:
                rejected += 1
                print(f"  REJECT: {rej.rejection_reason}")
                continue
            events.append(event)

    print(f"Validated: {len(events)} events, rejected: {rejected}")

    conn = psycopg2.connect(
        host=args.host, port=args.port, dbname=args.db,
        user=args.user, password=args.password,
    )
    conn.autocommit = False
    cur = conn.cursor()

    event_sql = """
        INSERT INTO dengue_events (
            event_id, event_date, region, cases, deaths, source,
            ingestion_timestamp, processing_timestamp
        ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
        ON CONFLICT (event_id) DO NOTHING
    """
    now = datetime.now(timezone.utc)
    event_data = [
        (e.event_id, e.event_date, e.region, e.cases, e.deaths, e.source,
         e.ingestion_timestamp, now)
        for e in events
    ]
    execute_batch(cur, event_sql, event_data, page_size=100)

    # Build aggregates
    from collections import defaultdict
    agg = defaultdict(lambda: {"cases": 0, "deaths": 0, "n": 0, "max": 0})
    for e in events:
        key = (e.region, e.event_date)
        agg[key]["cases"] += e.cases
        agg[key]["deaths"] += e.deaths
        agg[key]["n"] += 1
        agg[key]["max"] = max(agg[key]["max"], e.cases)

    agg_sql = """
        INSERT INTO regional_daily_aggregates (
            region, aggregate_date, total_cases, total_deaths,
            event_count, avg_cases, max_cases, last_updated_at
        ) VALUES (%s,%s,%s,%s,%s,%s,%s,NOW())
        ON CONFLICT (region, aggregate_date) DO UPDATE SET
            total_cases = EXCLUDED.total_cases,
            total_deaths = EXCLUDED.total_deaths,
            event_count = EXCLUDED.event_count,
            avg_cases = EXCLUDED.avg_cases,
            max_cases = EXCLUDED.max_cases,
            last_updated_at = NOW()
    """
    agg_data = [
        (region, dt, s["cases"], s["deaths"], s["n"],
         round(s["cases"] / s["n"], 2) if s["n"] else 0, s["max"])
        for (region, dt), s in agg.items()
    ]
    execute_batch(cur, agg_sql, agg_data, page_size=50)
    conn.commit()
    cur.close()
    conn.close()

    print(f"Inserted/upserted {len(events)} events and {len(agg_data)} aggregates into PostgreSQL.")
    print("Start the Spring Boot API and React dashboard to view the data.")


if __name__ == "__main__":
    main()
