"""
Event validation for Telangana dengue surveillance records.
Accepts CSV columns: date (or event_date), region, cases, deaths [, source]
"""

from datetime import date, datetime
from typing import Tuple, Optional
import logging

from models import DengueEventRaw, DengueEvent, RejectedEvent
from config import config

logger = logging.getLogger(__name__)


class EventValidator:
    def __init__(self, valid_regions: Optional[set] = None):
        self.valid_regions = valid_regions or config.VALID_REGIONS

    def _extract_date(self, row: dict) -> Optional[str]:
        for alias in config.DATE_COLUMN_ALIASES:
            if alias in row and row[alias]:
                return str(row[alias]).strip()
        return None

    def validate(
        self,
        row: dict,
        ingestion_ts: Optional[datetime] = None,
    ) -> Tuple[Optional[DengueEvent], Optional[RejectedEvent]]:
        raw_payload = str(row)
        try:
            date_str = self._extract_date(row)
            if not date_str:
                return None, self._reject(raw_payload, "Missing required field: date / event_date")
            if "region" not in row or not str(row["region"]).strip():
                return None, self._reject(raw_payload, "Missing required field: region")
            if "cases" not in row:
                return None, self._reject(raw_payload, "Missing required field: cases")
            if "deaths" not in row:
                return None, self._reject(raw_payload, "Missing required field: deaths")

            try:
                event_date = date.fromisoformat(date_str)
            except (ValueError, TypeError):
                return None, self._reject(raw_payload, f"Invalid date format: {date_str}")

            if event_date.year > date.today().year + 1:
                return None, self._reject(raw_payload, f"event_date is too far in the future: {event_date}")

            try:
                cases = int(row["cases"])
                deaths = int(row["deaths"])
            except (ValueError, TypeError):
                return None, self._reject(
                    raw_payload,
                    f"cases/deaths must be integers, got cases={row['cases']}, deaths={row['deaths']}",
                )

            if cases < 0 or deaths < 0:
                return None, self._reject(raw_payload, "cases and deaths must be non-negative")
            if cases > config.MAX_CASES_PER_EVENT:
                return None, self._reject(raw_payload, f"cases ({cases}) exceeds maximum")
            if deaths > config.MAX_DEATHS_PER_EVENT:
                return None, self._reject(raw_payload, f"deaths ({deaths}) exceeds maximum")

            region = str(row["region"]).strip()
            if region not in self.valid_regions:
                return None, self._reject(
                    raw_payload,
                    f"Unknown region '{region}'. Allowed: {sorted(self.valid_regions)}",
                )

            source = str(row.get("source", "surveillance_report")).strip().lower() or "surveillance_report"
            raw = DengueEventRaw(
                event_date=event_date, region=region, cases=cases, deaths=deaths, source=source
            )
            return DengueEvent.from_raw(raw, ingestion_ts), None
        except Exception as exc:
            logger.exception("Unexpected validation error")
            return None, self._reject(raw_payload, f"Validation error: {exc}")

    def _reject(self, raw_payload: str, reason: str) -> RejectedEvent:
        logger.warning("Rejected event: %s | payload=%s", reason, raw_payload[:200])
        return RejectedEvent(raw_payload=raw_payload, rejection_reason=reason)
