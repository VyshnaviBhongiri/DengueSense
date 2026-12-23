-- DengueSense PostgreSQL Schema
-- Telangana district-level monthly dengue surveillance
-- Compatible with PostgreSQL 16

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";

CREATE TABLE IF NOT EXISTS dengue_events (
    event_id             VARCHAR(64) PRIMARY KEY,
    event_date           DATE NOT NULL,
    region               VARCHAR(100) NOT NULL,
    cases                INTEGER NOT NULL CHECK (cases >= 0),
    deaths               INTEGER NOT NULL CHECK (deaths >= 0),
    source               VARCHAR(100) DEFAULT 'surveillance_report',
    ingestion_timestamp  TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    processing_timestamp TIMESTAMPTZ,
    kafka_partition      INTEGER,
    kafka_offset         BIGINT,
    created_at           TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at           TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_dengue_events_region ON dengue_events (region);
CREATE INDEX IF NOT EXISTS idx_dengue_events_event_date ON dengue_events (event_date);
CREATE INDEX IF NOT EXISTS idx_dengue_events_region_date ON dengue_events (region, event_date);
CREATE INDEX IF NOT EXISTS idx_dengue_events_ingestion_ts ON dengue_events (ingestion_timestamp DESC);

CREATE TABLE IF NOT EXISTS regional_daily_aggregates (
    id                      BIGSERIAL PRIMARY KEY,
    region                  VARCHAR(100) NOT NULL,
    aggregate_date          DATE NOT NULL,
    total_cases             INTEGER NOT NULL DEFAULT 0,
    total_deaths            INTEGER NOT NULL DEFAULT 0,
    event_count             INTEGER NOT NULL DEFAULT 0,
    avg_cases               NUMERIC(10, 2),
    max_cases               INTEGER,
    processing_window_start TIMESTAMPTZ,
    processing_window_end   TIMESTAMPTZ,
    last_updated_at         TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_region_date UNIQUE (region, aggregate_date)
);

CREATE INDEX IF NOT EXISTS idx_aggregates_region ON regional_daily_aggregates (region);
CREATE INDEX IF NOT EXISTS idx_aggregates_date ON regional_daily_aggregates (aggregate_date DESC);
CREATE INDEX IF NOT EXISTS idx_aggregates_region_date ON regional_daily_aggregates (region, aggregate_date);

CREATE TABLE IF NOT EXISTS rejected_events (
    id               BIGSERIAL PRIMARY KEY,
    raw_payload      TEXT,
    rejection_reason VARCHAR(500) NOT NULL,
    rejection_stage  VARCHAR(50) NOT NULL,
    original_topic   VARCHAR(100),
    kafka_partition  INTEGER,
    kafka_offset     BIGINT,
    rejected_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_rejected_stage ON rejected_events (rejection_stage);
CREATE INDEX IF NOT EXISTS idx_rejected_at ON rejected_events (rejected_at DESC);

CREATE TABLE IF NOT EXISTS processing_metadata (
    id           BIGSERIAL PRIMARY KEY,
    component    VARCHAR(50) NOT NULL,
    metric_name  VARCHAR(100) NOT NULL,
    metric_value TEXT,
    recorded_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_metadata_component ON processing_metadata (component, recorded_at DESC);

CREATE TABLE IF NOT EXISTS regions (
    region_code  VARCHAR(20) PRIMARY KEY,
    region_name  VARCHAR(100) NOT NULL UNIQUE,
    state        VARCHAR(100) DEFAULT 'Telangana',
    latitude     NUMERIC(9, 6),
    longitude    NUMERIC(9, 6),
    population   BIGINT,
    is_active    BOOLEAN NOT NULL DEFAULT TRUE
);

INSERT INTO regions (region_code, region_name, state, latitude, longitude) VALUES
    ('HYD', 'Hyderabad', 'Telangana', 17.3850, 78.4867),
    ('KHM', 'Khammam', 'Telangana', 17.2473, 80.1514),
    ('MED', 'Medchal-Malkajgiri', 'Telangana', 17.6290, 78.4800),
    ('NZB', 'Nizamabad', 'Telangana', 18.6725, 78.0941),
    ('RR',  'Ranga Reddy', 'Telangana', 17.2543, 78.2980)
ON CONFLICT (region_code) DO NOTHING;

CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_dengue_events_updated_at ON dengue_events;
CREATE TRIGGER trg_dengue_events_updated_at
    BEFORE UPDATE ON dengue_events
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

CREATE OR REPLACE VIEW v_region_summary AS
SELECT
    region,
    SUM(total_cases) AS total_cases,
    SUM(total_deaths) AS total_deaths,
    SUM(event_count) AS total_events,
    MIN(aggregate_date) AS first_date,
    MAX(aggregate_date) AS last_date
FROM regional_daily_aggregates
GROUP BY region;

CREATE OR REPLACE VIEW v_daily_totals AS
SELECT
    aggregate_date,
    SUM(total_cases) AS total_cases,
    SUM(total_deaths) AS total_deaths,
    SUM(event_count) AS total_events
FROM regional_daily_aggregates
GROUP BY aggregate_date
ORDER BY aggregate_date;

GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO denguesense;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO denguesense;
