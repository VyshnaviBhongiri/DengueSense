# DengueSense Architecture

## High-Level Overview

```
┌─────────────────────┐
│  CSV / Event Gen    │  Python producer (validation, stable event IDs)
└──────────┬──────────┘
           │ produce (key = region)
           ▼
┌─────────────────────┐
│   Apache Kafka      │  Topic: dengue-events (6 partitions)
│   + DLQ topic       │  Topic: dengue-events-dlq
└──────────┬──────────┘
           │ consume
           ▼
┌─────────────────────┐
│ Spark Structured    │  Parse → Deduplicate → Aggregate (region, date)
│ Streaming           │  Checkpointing + idempotent PostgreSQL writes
└──────────┬──────────┘
           │ UPSERT
           ▼
┌─────────────────────┐
│   PostgreSQL 16     │  dengue_events, regional_daily_aggregates, rejected_events
└──────────┬──────────┘
           │ JDBC / JPA
           ▼
┌─────────────────────┐
│ Spring Boot REST API│  /api/v1/status, /regions, /events, /aggregates, /metrics
└──────────┬──────────┘
           │ HTTP
           ▼
┌─────────────────────┐
│  React Dashboard    │  Live metrics, tables, filters
└─────────────────────┘

Monitoring: Prometheus scrapes Actuator → Grafana dashboards
```

## Design Decisions (Interview Talking Points)

### Why Kafka?
- Decouples producers from consumers
- Partitions by region → ordered processing per region, parallel processing across regions
- Durable log enables replay after failures
- Consumer groups allow scaling Spark consumers later

### Why Spark Structured Streaming?
- Unified batch + streaming API (important for the benchmark comparison)
- Built-in windowing, watermarks, checkpointing
- Mature Kafka source and JDBC sink patterns
- Easy to reason about in interviews (micro-batch model)

### Why not claim exactly-once just from checkpointing?
Spark checkpointing + Kafka offsets give **at-least-once** processing by default.
True end-to-end exactly-once requires:
1. Idempotent writes (event_id PK, UPSERT on aggregates)
2. Or transactional sinks with careful offset management

We implement (1) with PostgreSQL constraints — this is the honest, production-grade approach.

### Idempotency strategy
- **Producer**: stable `event_id = SHA-256(date|region|cases|deaths|source)[:32]`
- **Events table**: PRIMARY KEY on `event_id` → `INSERT ... ON CONFLICT DO NOTHING`
- **Aggregates table**: UNIQUE (region, aggregate_date) → `ON CONFLICT DO UPDATE`

### Failure modes we deliberately handle
| Failure | Mitigation |
|---------|------------|
| Invalid CSV row | Validator → DLQ topic + rejected_events table |
| Kafka broker down | Producer retries + exponential backoff |
| Duplicate event published | event_id PK / in-batch dedup |
| Spark job restart | Checkpoint recovery + idempotent DB writes |
| PostgreSQL briefly down | foreachBatch retries; Spark will reprocess micro-batch |

## Component Versions (Starter)

| Component | Version |
|-----------|---------|
| Java | 17 |
| Spring Boot | 3.2.5 |
| Python | 3.10+ |
| Kafka (Confluent) | 7.5.3 |
| PostgreSQL | 16 |
| Spark | 3.5.1 |
| React | 18.3 |
| Vite | 5.3 |
| Prometheus | 2.47 |
| Grafana | 10.2 |

## Data Disclaimer

All sample data is **synthetic / demonstration only**. This platform is an engineering portfolio project and is **not** a clinical decision-support system. Never present simulated data as live government surveillance data.
