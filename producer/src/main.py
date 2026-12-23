"""
DengueSense Event Producer
==========================
Modes:
  1. CSV batch mode  – read a CSV file and publish validated events
  2. Streaming mode  – generate synthetic events at a configurable rate

Usage examples (from project root, with venv activated):

  # Publish the sample CSV once
  python producer/src/main.py --mode csv

  # Generate 500 synthetic events at 20 events/sec
  python producer/src/main.py --mode stream --count 500 --rate 20

  # Simulate some invalid records (for testing DLQ)
  python producer/src/main.py --mode csv --include-invalid
"""

from __future__ import annotations

import argparse
import csv
import logging
import random
import signal
import sys
import time
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Iterator, Optional

from config import config
from models import DengueEventRaw, DengueEvent
from validator import EventValidator
from kafka_producer import ReliableKafkaProducer

# Structured-ish logging for portfolio quality
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-7s | %(name)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("denguesense.producer")

# Graceful shutdown flag
_shutdown = False


def _handle_signal(signum, frame):
    global _shutdown
    logger.info("Received signal %s – initiating graceful shutdown...", signum)
    _shutdown = True


signal.signal(signal.SIGINT, _handle_signal)
signal.signal(signal.SIGTERM, _handle_signal)


# ---------------------------------------------------------------------------
# CSV reader
# ---------------------------------------------------------------------------

def read_csv_events(csv_path: str) -> Iterator[dict]:
    path = Path(csv_path)
    if not path.exists():
        raise FileNotFoundError(f"CSV file not found: {csv_path}")

    with path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            yield row


def inject_invalid_rows(rows: list[dict]) -> list[dict]:
    """Append a few deliberately invalid records for DLQ testing."""
    invalid = [
        {"event_date": "not-a-date", "region": "Delhi", "cases": 5, "deaths": 0},
        {"event_date": "2024-06-01", "region": "UnknownCity", "cases": 3, "deaths": 0},
        {"event_date": "2024-06-01", "region": "Mumbai", "cases": -1, "deaths": 0},
        {"event_date": "2024-06-01", "region": "Chennai", "cases": 10, "deaths": 15},  # deaths > cases
        {"event_date": "2099-01-01", "region": "Delhi", "cases": 2, "deaths": 0},  # future
    ]
    return rows + invalid


# ---------------------------------------------------------------------------
# Synthetic event generator
# ---------------------------------------------------------------------------

REGIONS = list(config.VALID_REGIONS)
SOURCES = ["hospital_report", "clinic", "lab", "field_survey"]


def generate_synthetic_events(count: int, start_date: Optional[date] = None) -> Iterator[dict]:
    """Yield synthetic dengue event dicts."""
    base = start_date or (date.today() - timedelta(days=30))
    for i in range(count):
        if _shutdown:
            break
        d = base + timedelta(days=i % 30)
        yield {
            "event_date": d.isoformat(),
            "region": random.choice(REGIONS),
            "cases": random.randint(0, 40),
            "deaths": random.randint(0, 3),
            "source": random.choice(SOURCES),
        }


# ---------------------------------------------------------------------------
# Core publish loop
# ---------------------------------------------------------------------------

def publish_events(
    rows: Iterator[dict],
    rate: float = 0.0,
    producer: Optional[ReliableKafkaProducer] = None,
) -> dict:
    """
    Validate and publish a stream of rows.
    rate > 0 means throttle to approximately `rate` events per second.
    Returns a summary dict.
    """
    validator = EventValidator()
    own_producer = producer is None
    if own_producer:
        producer = ReliableKafkaProducer()

    stats = {
        "total_read": 0,
        "published": 0,
        "rejected": 0,
        "duplicates_in_batch": 0,
        "errors": 0,
    }
    seen_ids: set[str] = set()
    interval = 1.0 / rate if rate > 0 else 0.0

    try:
        for row in rows:
            if _shutdown:
                logger.info("Shutdown requested – stopping publish loop")
                break

            stats["total_read"] += 1
            event, rejected = validator.validate(row)

            if rejected:
                stats["rejected"] += 1
                producer.send_to_dlq(rejected)
                continue

            # In-batch duplicate detection (same natural key)
            if event.event_id in seen_ids:
                stats["duplicates_in_batch"] += 1
                logger.debug("Skipping in-batch duplicate event_id=%s", event.event_id)
                continue
            seen_ids.add(event.event_id)

            try:
                producer.send_event(event)
                stats["published"] += 1
            except Exception as exc:
                stats["errors"] += 1
                logger.error("Failed to publish event_id=%s: %s", event.event_id, exc)
                # Send original payload to DLQ so nothing is silently lost
                from models import RejectedEvent
                producer.send_to_dlq(
                    RejectedEvent(
                        raw_payload=str(row),
                        rejection_reason=f"Kafka publish failure: {exc}",
                        rejection_stage="producer",
                    )
                )

            if interval > 0:
                time.sleep(interval)

            if stats["total_read"] % 100 == 0:
                logger.info(
                    "Progress: read=%d published=%d rejected=%d",
                    stats["total_read"],
                    stats["published"],
                    stats["rejected"],
                )

        producer.flush()
    finally:
        if own_producer:
            producer.close()

    return stats


# ---------------------------------------------------------------------------
# CLI entry point
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description="DengueSense Event Producer")
    parser.add_argument(
        "--mode",
        choices=["csv", "stream"],
        default="csv",
        help="csv = read from file, stream = generate synthetic events",
    )
    parser.add_argument("--csv-path", default=config.CSV_PATH, help="Path to CSV file")
    parser.add_argument("--count", type=int, default=200, help="Number of synthetic events (stream mode)")
    parser.add_argument("--rate", type=float, default=config.EVENTS_PER_SECOND, help="Events per second")
    parser.add_argument(
        "--include-invalid",
        action="store_true",
        help="Inject a few invalid rows (useful for testing DLQ)",
    )
    args = parser.parse_args()

    logger.info("=" * 60)
    logger.info("DengueSense Producer starting")
    logger.info("  mode=%s  rate=%.1f eps  kafka=%s", args.mode, args.rate, config.KAFKA_BOOTSTRAP_SERVERS)
    logger.info("=" * 60)

    if args.mode == "csv":
        rows = list(read_csv_events(args.csv_path))
        if args.include_invalid:
            rows = inject_invalid_rows(rows)
            logger.info("Injected invalid rows for DLQ testing (total rows now: %d)", len(rows))
        row_iter = iter(rows)
    else:
        row_iter = generate_synthetic_events(args.count)

    start = time.perf_counter()
    stats = publish_events(row_iter, rate=args.rate)
    elapsed = time.perf_counter() - start

    logger.info("=" * 60)
    logger.info("Producer finished")
    logger.info("  total_read          : %d", stats["total_read"])
    logger.info("  published           : %d", stats["published"])
    logger.info("  rejected (DLQ)      : %d", stats["rejected"])
    logger.info("  in-batch duplicates : %d", stats["duplicates_in_batch"])
    logger.info("  publish errors      : %d", stats["errors"])
    logger.info("  elapsed             : %.2f s", elapsed)
    if elapsed > 0 and stats["published"] > 0:
        logger.info("  effective throughput: %.1f events/s", stats["published"] / elapsed)
    logger.info("=" * 60)

    # Non-zero exit if everything failed
    if stats["published"] == 0 and stats["total_read"] > 0:
        sys.exit(1)


if __name__ == "__main__":
    main()
