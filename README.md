# Real-Time Recommendation Engine

Production-grade real-time recommender system with streaming behavioral features, two-stage retrieval and ranking, FAISS vector search, Kafka event processing, Redis online features, deterministic experimentation, monitoring, and automated ML workflows.

This repository is an executable reference architecture for personalized e-commerce recommendations—not a notebook demo. It uses correlated synthetic data, temporal evaluation, explicit candidate provenance, point-in-time feature computation, idempotent event handling, cold-start fallbacks, and transparent business re-ranking.

## Architecture

```mermaid
flowchart LR
 U[User] --> API[FastAPI]
 API --> UF[(Redis online features)]
 API --> CG[Candidate generators]
 CG --> POP[Popularity / trending / category]
 CG --> EMB[Two-tower retrieval]
 EMB --> F[(FAISS)]
 POP --> M[Merge + provenance]
 F --> M
 M --> X[Inventory / policy filters]
 X --> R[ML ranker]
 R --> RR[MMR + business rules]
 RR --> API
 U --> E[Behavior events]
 E --> K[Kafka]
 K --> SP[Idempotent stream processor]
 SP --> UF
 K --> PG[(PostgreSQL / Parquet)]
 PG --> T[Temporal training]
 T --> ML[MLflow]
 T --> F
 API --> I[Impressions and feedback]
 I --> K
```

The online path targets bounded work: generators retrieve hundreds of candidates, filters remove ineligible products, the ranker scores the remainder, and MMR returns a diverse top-K. Redis/Kafka failures degrade to deterministic catalog popularity. The offline path uses chronological splits so training never sees future behavior.

## Engineering highlights

- Six retrieval concepts are represented by pluggable generators: global/regional popularity, trending, category affinity, user history, item-to-item, and two-tower user-to-item retrieval. The local API activates the first three without requiring trained artifacts; the training command produces the neural/FAISS artifacts.
- PyTorch two-tower retrieval uses normalized embeddings, sampled negatives that exclude known positives, deterministic seeds, Recall/NDCG/MRR evaluation, and a persisted FAISS ID mapping.
- HistGradientBoosting ranking provides a dependency-light baseline with exposure-aware labels and temporal train/test ordering.
- Kafka events are Pydantic-validated and atomically deduplicated by event ID before Redis counters change. Feature hashes expire after 30 days; dedup keys after 7 days.
- Stable SHA-256 experiment assignment, candidate provenance, explicit inventory/policy filtering, brand caps, and MMR diversity keep policy outside the model.
- Prometheus avoids high-cardinality user/item labels. Docker runs as UID 10001; Kubernetes adds probes, limits, HPA, and default-deny policy.

## Fastest local demo

Python 3.12 is required.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
make install
make generate-data
make train-retrieval
make train-ranker
make serve
```

Then call:

```bash
curl http://localhost:8000/health
curl 'http://localhost:8000/recommendations/user-42?k=20&device=mobile&region=north'
curl -X POST http://localhost:8000/events -H 'content-type: application/json' -d '{"event_id":"evt-live-1","user_id":"user-42","item_id":"item-10","event_type":"product_view","timestamp":"2026-08-15T12:00:00Z","session_id":"session-22"}'
```

For the complete local platform, generate demo data first and run `docker compose up --build`. Services include the API, Kafka consumer, Redis, PostgreSQL, Kafka (KRaft), MLflow, Prometheus, and Grafana.

## Data, models, and evaluation

`recommendation.data.generate` creates users, products, and realistic timestamped events with category preference and long-tail popularity correlations. `--drift-mode category_shift` changes recent preferences for drift tests. Critical schema, reference, timestamp, price, inventory, and duplicate checks fail with typed exceptions.

Two-tower training treats engagement-weighted events as positives, samples non-interacted products, embeds item metadata, builds a cosine/IP FAISS index, and evaluates on the newest 20% of events. The ranker uses retrieval, popularity, price, rating, position, and activity features. Metrics are written to `artifacts/*_metrics.json`; no benchmark or model score is claimed until a run produces it.

## API and operations

Endpoints: `/`, `/health`, `/ready`, `/metrics`, `POST /events`, `/recommendations/{user_id}`, `/similar/{item_id}`, `/trending`, and `/models/info`. Unknown users automatically receive popularity/trending candidates. Readiness fails if catalog data is absent; liveness remains independent of models.

Common commands are exposed through `make`: `lint`, `format`, `typecheck`, `test`, `coverage`, `generate-data`, `train-retrieval`, `build-index`, `train-ranker`, `serve`, `simulate-events`, `docker-up`, `docker-down`, `smoke-test`, `benchmark`, and `security`.

## Monitoring, security, and deployment

Prometheus collects request/error/latency/event/fallback metrics and Grafana is provisioned with Prometheus. Structured PII policy is documented in [security](docs/security.md), failure response in the [runbook](docs/runbook.md), and component choices in [architecture](docs/architecture.md). CI runs Ruff, mypy, tests, coverage, and Docker validation; separate workflows scan dependencies, secrets, filesystem, and images.

Kubernetes examples are under `kubernetes/`. Secrets are templates only; use an external secrets manager in production. The Docker Compose credentials are explicitly local-development defaults.

## Testing

Tests cover deterministic data, validation, leakage, candidate merge/filter/diversity, negative sampling, tower dimensions, FAISS persistence, known metric examples, stable experimentation, event validation, idempotency, and API behavior.

## Limitations and roadmap

The included catalog is intentionally laptop-sized. FAISS is single-node, online durability needs production PostgreSQL wiring, impression persistence is in-process in the minimal API, and the baseline ranker is not a learning-to-rank objective. Production evolution should add Qdrant, schema registry, transactional outbox, Feast-compatible definitions, calibrated multi-task ranking, MLflow registry promotion automation, and online A/B analysis.

## License

MIT
