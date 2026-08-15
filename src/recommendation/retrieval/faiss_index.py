from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import faiss
import numpy as np
from numpy.typing import NDArray

# FAISS and PyTorch may load different OpenMP runtimes on macOS. A single FAISS
# thread avoids the native runtime conflict and is sufficient for the local index.
faiss.omp_set_num_threads(1)


class FaissItemIndex:
    def __init__(self, dimension: int) -> None:
        self.dimension = dimension
        self.index = faiss.IndexFlatIP(dimension)
        self.item_ids: list[str] = []

    def build(self, embeddings: NDArray[Any], item_ids: list[str]) -> None:
        values = np.asarray(embeddings, dtype="float32")
        if values.ndim != 2 or values.shape[1] != self.dimension or len(values) != len(item_ids):
            raise ValueError("invalid index dimensions or mapping")
        faiss.normalize_L2(values)
        self.index.reset()
        self.index.add(values)
        self.item_ids = item_ids

    def search(self, query: NDArray[Any], k: int) -> list[tuple[str, float]]:
        value = np.asarray(query, dtype="float32").reshape(1, -1)
        if value.shape[1] != self.dimension:
            raise ValueError("query dimension mismatch")
        faiss.normalize_L2(value)
        scores, ids = self.index.search(value, min(k, self.index.ntotal))
        return [
            (self.item_ids[i], float(score))
            for i, score in zip(ids[0], scores[0], strict=True)
            if i >= 0
        ]

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        faiss.write_index(self.index, str(path))
        path.with_suffix(".json").write_text(json.dumps(self.item_ids))

    @classmethod
    def load(cls, path: Path) -> FaissItemIndex:
        index = faiss.read_index(str(path))
        result = cls(index.d)
        result.index = index
        result.item_ids = json.loads(path.with_suffix(".json").read_text())
        return result
