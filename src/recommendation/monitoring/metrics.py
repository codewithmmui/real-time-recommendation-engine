from prometheus_client import Counter, Histogram

REQUESTS = Counter("recommendation_requests_total", "Recommendation requests")
ERRORS = Counter("recommendation_errors_total", "Recommendation errors")
LATENCY = Histogram("recommendation_latency_seconds", "Recommendation latency")
EVENTS = Counter("event_ingestion_total", "Events ingested", ["event_type"])
FALLBACKS = Counter("recommendation_fallback_total", "Fallback recommendations")
