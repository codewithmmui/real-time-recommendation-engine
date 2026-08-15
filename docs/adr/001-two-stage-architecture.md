# ADR 001: Two-stage recommendation architecture

## Context
Scoring every catalog item with rich features does not meet interactive latency at scale.

## Decision
Use multiple inexpensive retrieval generators and FAISS, then filter and rank a bounded set before explicit re-ranking.

## Alternatives
Single-stage popularity is insufficiently personal; full-catalog deep ranking is costly; managed vector databases complicate the local path.

## Consequences
Retrieval and ranking can scale independently and expose stage metrics, but offline evaluation must measure both candidate recall and final ranking quality.
