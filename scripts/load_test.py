from __future__ import annotations

import argparse
import json
import statistics
import time

import httpx

p = argparse.ArgumentParser()
p.add_argument("--requests", type=int, default=500)
p.add_argument("--url", default="http://127.0.0.1:8000")
a = p.parse_args()
lat = []
errors = 0
started = time.perf_counter()
with httpx.Client(timeout=2) as client:
    for i in range(a.requests):
        before = time.perf_counter()
        try:
            if client.get(f"{a.url}/recommendations/user-{i % 1000}?k=20").status_code != 200:
                errors += 1
        except httpx.HTTPError:
            errors += 1
        lat.append((time.perf_counter() - before) * 1000)
lat.sort()
elapsed = time.perf_counter() - started
print(
    json.dumps(
        {
            "requests_per_second": a.requests / elapsed,
            "p50_ms": statistics.median(lat),
            "p95_ms": lat[int(0.95 * len(lat)) - 1],
            "p99_ms": lat[int(0.99 * len(lat)) - 1],
            "error_rate": errors / a.requests,
        },
        indent=2,
    )
)
