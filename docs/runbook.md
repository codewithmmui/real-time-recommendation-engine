# Production runbook

| Incident | Symptoms / diagnostics | Recovery | Verification |
|---|---|---|---|
| API unhealthy | Probe failures; inspect error rate, pods, recent deploy | Roll back, restore dependency, scale replicas | `/health`, `/ready`, P95 and error rate normal |
| Redis unavailable | Feature timeouts, fallback counter rises | Fail over Redis; retain popularity fallback; never retry indefinitely | Feature lookup latency and personalization recover |
| Kafka lag grows / consumer stopped | Consumer lag and event freshness increase | Restart/scale consumers; inspect poison events and DLQ | Lag drains without duplicate counter changes |
| FAISS load failure | Readiness/model logs; fallback rises | Validate dimension/mapping checksum; restore champion artifact | Known-query nearest-neighbor smoke test passes |
| Ranker load failure | Retrieval-only fallback, score shift | Restore champion ranker and compatible feature schema | Shadow comparison and latency pass |
| High latency | Check per-stage histogram, CPU, Redis, candidate count | Bound candidates, warm cache/index, scale bottleneck | P95 below SLO for sustained window |
| CTR/quality drop | Compare exposure, source mix, drift and assignment | Pause challenger; validate impression joins and data freshness | Offline gate and online guardrails recover |
| Coverage collapse | Top-1% exposure/category/brand concentration rises | Increase diversity/exploration; audit filters and inventory | Coverage and concentration return to bounds |
| Model rollback | Challenger violates NDCG, coverage, or latency gate | Point model manifest to champion and restart safely | Version endpoint and golden queries match champion |
