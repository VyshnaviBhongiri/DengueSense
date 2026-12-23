"""
Kafka producer wrapper with reliable delivery settings,
retries, and dead-letter topic support.
"""

import logging
from typing import Optional

from kafka import KafkaProducer
from kafka.errors import KafkaError, KafkaTimeoutError
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

from config import config
from models import DengueEvent, RejectedEvent

logger = logging.getLogger(__name__)


class ReliableKafkaProducer:
    """
    Production-style Kafka producer for DengueSense.
    - acks=all for durability
    - retries with exponential backoff
    - partition key = region (ordering + co-location)
    - DLQ for permanently failed sends
    """

    def __init__(self):
        self._producer: Optional[KafkaProducer] = None
        self._connect()

    def _connect(self) -> None:
        logger.info(
            "Connecting to Kafka at %s (acks=%s, retries=%s)",
            config.KAFKA_BOOTSTRAP_SERVERS,
            config.PRODUCER_ACKS,
            config.PRODUCER_RETRIES,
        )
        self._producer = KafkaProducer(
            bootstrap_servers=config.KAFKA_BOOTSTRAP_SERVERS.split(","),
            acks=config.PRODUCER_ACKS,
            retries=config.PRODUCER_RETRIES,
            linger_ms=config.PRODUCER_LINGER_MS,
            request_timeout_ms=config.PRODUCER_REQUEST_TIMEOUT_MS,
            max_in_flight_requests_per_connection=1,
            key_serializer=lambda k: k if isinstance(k, bytes) else str(k).encode("utf-8"),
            value_serializer=lambda v: v if isinstance(v, bytes) else v,
            # Compression helps with throughput on larger batches
            compression_type="lz4",
        )
        logger.info("Kafka producer connected successfully")

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=10),
        retry=retry_if_exception_type((KafkaTimeoutError, KafkaError)),
        reraise=True,
    )
    def send_event(self, event: DengueEvent) -> None:
        """Send a validated event to the main topic. Raises on permanent failure."""
        future = self._producer.send(
            topic=config.KAFKA_TOPIC_EVENTS,
            key=event.partition_key(),
            value=event.to_kafka_value(),
        )
        # Block for the result so we know delivery succeeded (or raise)
        record_metadata = future.get(timeout=30)
        logger.debug(
            "Sent event_id=%s region=%s -> topic=%s partition=%s offset=%s",
            event.event_id,
            event.region,
            record_metadata.topic,
            record_metadata.partition,
            record_metadata.offset,
        )

    def send_to_dlq(self, rejected: RejectedEvent) -> None:
        """Publish a rejected event to the dead-letter topic."""
        try:
            future = self._producer.send(
                topic=config.KAFKA_TOPIC_DLQ,
                value=rejected.to_kafka_value(),
            )
            future.get(timeout=15)
            logger.info("Sent rejected event to DLQ: %s", rejected.rejection_reason)
        except Exception as exc:
            # Last resort: log so we never silently drop rejection records
            logger.error("Failed to send to DLQ: %s | reason=%s", exc, rejected.rejection_reason)

    def flush(self) -> None:
        if self._producer:
            self._producer.flush()

    def close(self) -> None:
        if self._producer:
            logger.info("Closing Kafka producer...")
            self._producer.flush()
            self._producer.close()
            self._producer = None
