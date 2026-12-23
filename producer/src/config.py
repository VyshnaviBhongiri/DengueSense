"""
Configuration for the DengueSense event producer.
All settings can be overridden via environment variables.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")


class Config:
    KAFKA_BOOTSTRAP_SERVERS: str = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
    KAFKA_TOPIC_EVENTS: str = os.getenv("KAFKA_TOPIC_EVENTS", "dengue-events")
    KAFKA_TOPIC_DLQ: str = os.getenv("KAFKA_TOPIC_DLQ", "dengue-events-dlq")

    BATCH_SIZE: int = int(os.getenv("PRODUCER_BATCH_SIZE", "50"))
    EVENTS_PER_SECOND: float = float(os.getenv("PRODUCER_EVENTS_PER_SECOND", "10"))
    CSV_PATH: str = os.getenv(
        "PRODUCER_CSV_PATH",
        str(PROJECT_ROOT / "data" / "dengue_data.csv"),
    )

    PRODUCER_ACKS: str = os.getenv("PRODUCER_ACKS", "all")
    PRODUCER_RETRIES: int = int(os.getenv("PRODUCER_RETRIES", "5"))
    PRODUCER_LINGER_MS: int = int(os.getenv("PRODUCER_LINGER_MS", "20"))
    PRODUCER_REQUEST_TIMEOUT_MS: int = int(os.getenv("PRODUCER_REQUEST_TIMEOUT_MS", "30000"))

    # Telangana districts from the provided dataset
    VALID_REGIONS: set[str] = {
        "Hyderabad",
        "Khammam",
        "Medchal-Malkajgiri",
        "Nizamabad",
        "Ranga Reddy",
    }
    MAX_CASES_PER_EVENT: int = 10_000
    MAX_DEATHS_PER_EVENT: int = 1_000
    DATE_COLUMN_ALIASES: tuple[str, ...] = ("date", "event_date")


config = Config()
