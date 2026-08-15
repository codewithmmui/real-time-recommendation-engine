# Security

Pydantic rejects unknown fields, invalid enums, malformed timestamps, oversized identifiers, and invalid bounds. Production ingress should add authentication, rate limiting, body limits, TLS, and an API gateway. Secrets belong in Kubernetes Secrets backed by a cloud secret manager—not Git or images. Kafka, Redis, PostgreSQL, MLflow, and Grafana require private networking, authentication, encryption in transit, and rotated credentials.

Containers run non-root, use pinned major/minor images and packages, and receive resource limits. CI uses pip-audit, Gitleaks, and Trivy. Logs use request IDs and salted user hashes; raw user IDs, preference profiles, tokens, and request bodies are excluded. Prometheus labels never contain user/item IDs. Apply least-privilege database roles and distinct service accounts for API, consumer, and training workloads.
