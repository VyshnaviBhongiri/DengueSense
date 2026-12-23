# DengueSense Development Roadmap

Build the system in clear milestones. Each milestone ends with a working, demonstrable increment and a Git commit.

---

## Milestone 0 — Intermediate Starter (YOU ARE HERE)

**Delivered in this ZIP:**
- Docker Compose (Kafka, Zookeeper, PostgreSQL, Prometheus, Grafana)
- Database schema with constraints and indexes
- Python producer (CSV + synthetic, validation, DLQ, reliable Kafka client)
- Spring Boot API skeleton (all 5 endpoints, pagination, OpenAPI)
- React dashboard skeleton (metrics, tables, filters, dark enterprise UI)
- Spark job skeleton (schema, Kafka source, aggregation shape)
- Sample synthetic dataset
- CI workflow skeleton
- Architecture docs

**Verify:**
```powershell
docker compose up -d
# wait for healthy
docker compose ps
```

---

## Milestone 1 — Producer Hardening & Tests

- [ ] Pytest unit tests for validator (valid, invalid, edge cases)
- [ ] Integration test against Testcontainers Kafka (optional) or local Docker
- [ ] Metrics counters (published / rejected / duplicates)
- [ ] Document exact PowerShell commands to publish CSV and stream mode

**Commit message:** `feat(producer): validation tests and metrics`

---

## Milestone 2 — Backend Completeness

- [ ] Integration tests with Testcontainers PostgreSQL
- [ ] Seed script or Flyway/Liquibase (optional) vs init.sql
- [ ] Actuator health groups
- [ ] Structured JSON logging (optional Logback encoder)
- [ ] CORS and basic rate-limit notes

**Commit message:** `feat(backend): integration tests and health checks`

---

## Milestone 3 — Spark Streaming (Core)

- [ ] Full foreachBatch writer with PostgreSQL UPSERT
- [ ] Deduplication by event_id within watermark
- [ ] Checkpoint directory configuration
- [ ] Write raw events + aggregates
- [ ] Dead-letter handling for malformed JSON
- [ ] Recovery demonstration script (kill -9, restart, verify no dupes)

**Commit message:** `feat(streaming): idempotent Spark job with PostgreSQL sink`

---

## Milestone 4 — End-to-End Integration

- [ ] Single script: start stack → produce → process → query API
- [ ] Verify events appear in API and dashboard
- [ ] Failure simulation: stop Kafka briefly, restart, confirm recovery
- [ ] Failure simulation: publish duplicates, confirm PK prevents doubles

**Commit message:** `feat: end-to-end pipeline verified`

---

## Milestone 5 — Frontend Polish

- [ ] Charts (Recharts): region comparison, time series
- [ ] Loading / empty / error states refined
- [ ] Auto-refresh with last-updated indicator
- [ ] Responsive layout polish

**Commit message:** `feat(frontend): charts and production-grade UX`

---

## Milestone 6 — Monitoring & Observability

- [ ] Micrometer custom metrics (events served, query latency)
- [ ] Grafana dashboard JSON provisioned
- [ ] Consumer lag note / simple lag exporter (optional)
- [ ] Structured logs correlated by event_id where useful

**Commit message:** `feat(monitoring): Grafana dashboards and custom metrics`

---

## Milestone 7 — Performance Benchmark

- [ ] Reproducible scripts for 1k / 10k / 100k events
- [ ] Batch vs streaming comparison
- [ ] Measure throughput, latency percentiles, resource usage
- [ ] Store **actual** measurements only; document hardware
- [ ] Charts + short report in `docs/BENCHMARK.md`

**Commit message:** `docs(benchmark): measured results for batch vs streaming`

---

## Milestone 8 — CI/CD Hardening

- [ ] Make CI fail on real test failures
- [ ] Cache dependencies properly
- [ ] Optional: Docker image builds for backend

**Commit message:** `ci: enforce tests and cache dependencies`

---

## Milestone 9 — AWS Evaluation (No resources without approval)

- [ ] Architecture proposal (S3, ECS/Fargate or EKS, RDS, MSK or self-managed)
- [ ] Cost estimate spreadsheet
- [ ] IAM and secrets approach
- [ ] Teardown checklist
- [ ] **Do not provision anything without explicit user approval**

**Commit message:** `docs(aws): deployment evaluation and cost model`

---

## Guiding Principles

1. **Correctness over cleverness** — idempotency and recovery first.
2. **Honest claims** — never advertise exactly-once without the full story.
3. **Measurable** — benchmarks use real numbers from your machine.
4. **Interview-ready** — every design choice has a one-paragraph “why”.
5. **Windows-friendly** — PowerShell commands that actually work on Windows 11 + Docker Desktop.
