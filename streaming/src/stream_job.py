"""
DengueSense Spark Structured Streaming Job
Consumes dengue events from Kafka; writes raw events + regional aggregates
to PostgreSQL with idempotent UPSERTs.

Reliability (honest):
  Kafka + checkpointing = at-least-once
  event_id PK + ON CONFLICT DO NOTHING = no duplicate events
  UNIQUE(region, date) + ON CONFLICT DO UPDATE = safe aggregates

spark-submit \\
  --packages org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.1 \\
  streaming/src/stream_job.py
"""

from __future__ import annotations
import os
import logging
from pyspark.sql import SparkSession, DataFrame
from pyspark.sql.functions import (
    col, from_json, sum as spark_sum, count, avg, max as spark_max,
    to_timestamp, current_timestamp, coalesce, lit, expr
)
from pyspark.sql.types import StructType, StructField, StringType, IntegerType, DateType

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
logger = logging.getLogger("denguesense.spark")

EVENT_SCHEMA = StructType([
    StructField("event_id", StringType(), False),
    StructField("event_date", StringType(), False),
    StructField("region", StringType(), False),
    StructField("cases", IntegerType(), False),
    StructField("deaths", IntegerType(), False),
    StructField("source", StringType(), True),
    StructField("ingestion_timestamp", StringType(), False),
])

KAFKA_BOOTSTRAP = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
TOPIC = os.getenv("KAFKA_TOPIC_EVENTS", "dengue-events")
DLQ_TOPIC = os.getenv("KAFKA_TOPIC_DLQ", "dengue-events-dlq")
CHECKPOINT_DIR = os.getenv("SPARK_CHECKPOINT_DIR", "./streaming/checkpoints")
JDBC_USER = os.getenv("POSTGRES_USER", "denguesense")
JDBC_PASSWORD = os.getenv("POSTGRES_PASSWORD", "denguesense_dev")


def create_spark_session() -> SparkSession:
    return (
        SparkSession.builder
        .appName("DengueSenseStreaming")
        .config("spark.sql.shuffle.partitions", "6")
        .config("spark.sql.streaming.checkpointLocation", CHECKPOINT_DIR)
        .getOrCreate()
    )


def _pg_conn():
    import psycopg2
    return psycopg2.connect(
        host=os.getenv("POSTGRES_HOST", "localhost"),
        port=int(os.getenv("POSTGRES_PORT", "5432")),
        dbname=os.getenv("POSTGRES_DB", "denguesense"),
        user=JDBC_USER,
        password=JDBC_PASSWORD,
    )


def write_events_idempotent(batch_df: DataFrame, batch_id: int) -> None:
    if batch_df.rdd.isEmpty():
        logger.info("Batch %s: empty", batch_id)
        return
    events = (
        batch_df.select(
            col("event_id"),
            col("event_date_parsed").alias("event_date"),
            col("region"),
            col("cases"),
            col("deaths"),
            coalesce(col("source"), lit("surveillance_report")).alias("source"),
            col("ingestion_ts").alias("ingestion_timestamp"),
            current_timestamp().alias("processing_timestamp"),
            col("partition").alias("kafka_partition"),
            col("offset").alias("kafka_offset"),
        ).dropDuplicates(["event_id"])
    )
    logger.info("Batch %s: writing %s events", batch_id, events.count())

    def insert_partition(rows):
        from psycopg2.extras import execute_batch
        conn = _pg_conn()
        conn.autocommit = False
        cur = conn.cursor()
        sql = """
            INSERT INTO dengue_events (
                event_id, event_date, region, cases, deaths, source,
                ingestion_timestamp, processing_timestamp, kafka_partition, kafka_offset
            ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
            ON CONFLICT (event_id) DO NOTHING
        """
        data = [(r.event_id, r.event_date, r.region, r.cases, r.deaths, r.source,
                 r.ingestion_timestamp, r.processing_timestamp, r.kafka_partition, r.kafka_offset)
                for r in rows]
        try:
            execute_batch(cur, sql, data, page_size=100)
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            cur.close(); conn.close()

    events.foreachPartition(insert_partition)


def write_aggregates_idempotent(batch_df: DataFrame, batch_id: int) -> None:
    """Recompute touched keys from stored events, so late data and replays are safe."""
    keys = [(r.region, r.event_date_parsed) for r in
            batch_df.select("region", "event_date_parsed").distinct().collect()]
    if not keys:
        return
    sql = """
        INSERT INTO regional_daily_aggregates (region, aggregate_date, total_cases,
            total_deaths, event_count, avg_cases, max_cases, last_updated_at)
        SELECT region, event_date, SUM(cases), SUM(deaths), COUNT(*), AVG(cases), MAX(cases), NOW()
        FROM dengue_events WHERE region = %s AND event_date = %s
        GROUP BY region, event_date
        ON CONFLICT (region, aggregate_date) DO UPDATE SET
            total_cases = EXCLUDED.total_cases, total_deaths = EXCLUDED.total_deaths,
            event_count = EXCLUDED.event_count, avg_cases = EXCLUDED.avg_cases,
            max_cases = EXCLUDED.max_cases, last_updated_at = NOW()
    """
    conn = _pg_conn()
    try:
        with conn, conn.cursor() as cur:
            cur.executemany(sql, keys)
    finally:
        conn.close()


VALID = ("event_id IS NOT NULL AND event_date_parsed IS NOT NULL AND region IS NOT NULL "
         "AND cases >= 0 AND deaths >= 0 AND ingestion_ts IS NOT NULL")


def process_batch(batch_df: DataFrame, batch_id: int) -> None:
    batch_df.persist()
    try:
        ok = expr(f"coalesce(({VALID}), false)")
        bad = batch_df.filter(~ok)
        if not bad.rdd.isEmpty():
            (bad.select(col("raw").alias("value")).write.format("kafka")
                .option("kafka.bootstrap.servers", KAFKA_BOOTSTRAP)
                .option("topic", DLQ_TOPIC).save())
        good = batch_df.filter(ok)
        write_events_idempotent(good, batch_id)
        write_aggregates_idempotent(good, batch_id)
    finally:
        batch_df.unpersist()


def main():
    spark = create_spark_session()
    spark.sparkContext.setLogLevel("WARN")
    logger.info("DengueSense streaming | Kafka=%s topic=%s", KAFKA_BOOTSTRAP, TOPIC)

    raw = (
        spark.readStream.format("kafka")
        .option("kafka.bootstrap.servers", KAFKA_BOOTSTRAP)
        .option("subscribe", TOPIC)
        .option("startingOffsets", "earliest")
        .option("failOnDataLoss", "false")
        .load()
    )
    parsed = (
        raw.select(
            from_json(col("value").cast("string"), EVENT_SCHEMA).alias("event"),
            col("value").cast("string").alias("raw"), col("partition"), col("offset"),
        )
        .select("event.*", "raw", "partition", "offset")
        .withColumn("event_date_parsed", col("event_date").cast(DateType()))
        .withColumn("ingestion_ts", to_timestamp(col("ingestion_timestamp")))
    )
    query = (
        parsed.writeStream.foreachBatch(process_batch)
        .option("checkpointLocation", CHECKPOINT_DIR)
        .trigger(processingTime="10 seconds")
        .start()
    )
    logger.info("Streaming started. Ctrl+C to stop.")
    query.awaitTermination()


if __name__ == "__main__":
    main()
