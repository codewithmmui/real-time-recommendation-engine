from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from recommendation.retrieval.faiss_index import FaissItemIndex


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--artifacts", type=Path, default=Path("artifacts"))
    args = parser.parse_args()
    embeddings = np.load(args.artifacts / "item_embeddings.npy")
    item_ids = json.loads((args.artifacts / "item_ids.json").read_text())
    index = FaissItemIndex(embeddings.shape[1])
    index.build(embeddings, item_ids)
    index.save(args.artifacts / "items.faiss")
    print(json.dumps({"items": len(item_ids), "dimension": embeddings.shape[1]}))


if __name__ == "__main__":
    main()
