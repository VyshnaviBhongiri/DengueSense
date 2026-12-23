"""
Pydantic models for event validation and serialization.
Schema aligned to the provided Telangana dengue dataset:
  date, region, cases, deaths
"""

from datetime import date, datetime, timezone
from typing import Optional
import hashlib
import json

from pydantic import BaseModel, Field, field_validator, model_validator


class DengueEventRaw(BaseModel):
    event_date: date
    region: str
    cases: int = Field(ge=0)
    deaths: int = Field(ge=0)
    source: Optional[str] = "surveillance_report"

    @field_validator("region")
    @classmethod
    def normalize_region(cls, v: str) -> str:
        return v.strip()

    @field_validator("source")
    @classmethod
    def normalize_source(cls, v: Optional[str]) -> Optional[str]:
        return v.strip().lower() if v else "surveillance_report"

    @model_validator(mode="after")
    def deaths_cannot_exceed_cases(self) -> "DengueEventRaw":
        if self.deaths > self.cases:
            raise ValueError(f"deaths ({self.deaths}) cannot exceed cases ({self.cases})")
        return self


class DengueEvent(BaseModel):
    event_id: str
    event_date: date
    region: str
    cases: int
    deaths: int
    source: Optional[str] = None
    ingestion_timestamp: datetime

    @classmethod
    def from_raw(cls, raw: DengueEventRaw, ingestion_ts: Optional[datetime] = None) -> "DengueEvent":
        ts = ingestion_ts or datetime.now(timezone.utc)
        natural_key = (
            f"{raw.event_date.isoformat()}|{raw.region}|{raw.cases}|{raw.deaths}|{raw.source or ''}"
        )
        event_id = hashlib.sha256(natural_key.encode("utf-8")).hexdigest()[:32]
        return cls(
            event_id=event_id,
            event_date=raw.event_date,
            region=raw.region,
            cases=raw.cases,
            deaths=raw.deaths,
            source=raw.source,
            ingestion_timestamp=ts,
        )

    def to_kafka_value(self) -> bytes:
        payload = {
            "event_id": self.event_id,
            "event_date": self.event_date.isoformat(),
            "region": self.region,
            "cases": self.cases,
            "deaths": self.deaths,
            "source": self.source,
            "ingestion_timestamp": self.ingestion_timestamp.isoformat().replace("+00:00", "Z"),
        }
        return json.dumps(payload, separators=(",", ":")).encode("utf-8")

    def partition_key(self) -> bytes:
        return self.region.encode("utf-8")


class RejectedEvent(BaseModel):
    raw_payload: str
    rejection_reason: str
    rejection_stage: str = "producer"
    rejected_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    def to_kafka_value(self) -> bytes:
        return json.dumps(self.model_dump(mode="json"), separators=(",", ":")).encode("utf-8")
