from __future__ import annotations

from typing import Any

import numpy as np
from numpy.typing import NDArray


def sample_negatives(
    user: int,
    positives: dict[int, set[int]],
    item_count: int,
    count: int,
    rng: np.random.Generator,
    probabilities: NDArray[Any] | None = None,
) -> list[int]:
    available = np.array(sorted(set(range(item_count)) - positives.get(user, set())))
    if not len(available):
        return []
    p = None if probabilities is None else probabilities[available] / probabilities[available].sum()
    chosen = rng.choice(available, size=min(count, len(available)), replace=False, p=p)
    return [int(value) for value in chosen]
