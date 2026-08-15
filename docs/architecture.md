# Architecture

## Online flow

Events enter Kafka and are validated before an atomic Redis `SET NX` deduplication key protects feature counters. A recommendation request loads context, fans out to bounded candidate generators, merges duplicate item IDs while retaining every source score, applies eligibility filters, scores candidates, and applies explicit diversity and brand rules. Missing personalized state yields popularity/trending candidates; optional dependency failures must increment fallback metrics.

## Offline flow and consistency

Parquet is the reproducible local lake and PostgreSQL is the durable production event store. Feature functions accept an `as_of` timestamp and use only records strictly earlier than it. Chronological splits mirror deployment and prevent future purchases from altering historical examples. Shared event weights and definitions are imported by both paths.

## Scaling and failure modes

API replicas are stateless. Redis provides millisecond feature lookup and short recommendation caching. Kafka partitions by user to preserve per-user order; consumers commit only after feature processing. FAISS indexes are immutable, versioned model artifacts loaded at startup. At larger scale replace local FAISS with sharded Qdrant/Milvus, keep the retrieval adapter contract, and autoscale APIs independently from consumers.

Redis unavailability removes personalization but not catalog fallback. Kafka unavailability makes event acceptance fail or buffer through an outbox; it must never claim durable acceptance. A missing ranker uses retrieval scores. A missing index uses popularity. Empty or entirely unavailable catalogs produce an explicit 503, not a misleading empty success.
