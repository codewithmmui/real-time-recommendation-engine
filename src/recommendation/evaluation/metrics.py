from __future__ import annotations

import math


def precision_at_k(actual: set[str], predicted: list[str], k: int) -> float:
    return len(actual.intersection(predicted[:k])) / k if k else 0.0


def recall_at_k(actual: set[str], predicted: list[str], k: int) -> float:
    return len(actual.intersection(predicted[:k])) / len(actual) if actual else 0.0


def ndcg_at_k(actual: set[str], predicted: list[str], k: int) -> float:
    dcg = sum((1 / math.log2(i + 2)) for i, item in enumerate(predicted[:k]) if item in actual)
    ideal = sum(1 / math.log2(i + 2) for i in range(min(len(actual), k)))
    return dcg / ideal if ideal else 0.0


def average_precision_at_k(actual: set[str], predicted: list[str], k: int) -> float:
    hits = 0
    total = 0.0
    for i, item in enumerate(predicted[:k], 1):
        if item in actual:
            hits += 1
            total += hits / i
    return total / min(len(actual), k) if actual else 0.0


def reciprocal_rank(actual: set[str], predicted: list[str]) -> float:
    return next((1 / i for i, item in enumerate(predicted, 1) if item in actual), 0.0)
