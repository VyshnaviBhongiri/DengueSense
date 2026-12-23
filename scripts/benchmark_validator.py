"""Time the producer's validation step only (no Kafka, Spark or database)."""
import logging, platform, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parents[1] / "producer" / "src"))
from validator import EventValidator
from config import config

logging.disable(logging.CRITICAL)
v, region = EventValidator(), sorted(config.VALID_REGIONS)[0]
print(platform.platform(), platform.python_version())
for n in (1_000, 10_000, 100_000):
    row = {"date": "2024-01-01", "region": region, "cases": "5", "deaths": "0"}
    t = time.perf_counter()
    ok = sum(v.validate(row)[0] is not None for _ in range(n))
    s = time.perf_counter() - t
    print(f"{n:>7} events: {ok} valid, {s:.2f}s, {n / s:,.0f}/s")
