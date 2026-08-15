from __future__ import annotations

import argparse
import json
import random
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from torch import nn

from recommendation.core.constants import EVENT_WEIGHTS
from recommendation.evaluation.metrics import ndcg_at_k, recall_at_k, reciprocal_rank
from recommendation.models.sampling import sample_negatives
from recommendation.models.two_tower import TwoTower


def train(
    data_dir: Path, output: Path, epochs: int = 3, embedding_dim: int = 32, seed: int = 42
) -> dict[str, float]:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)
    users = pd.read_parquet(data_dir / "users.parquet")
    items = pd.read_parquet(data_dir / "items.parquet")
    events = pd.read_parquet(data_dir / "events.parquet")
    events = events[events.event_type.map(EVENT_WEIGHTS) >= 1].sort_values("timestamp")
    split = events.timestamp.quantile(0.8)
    train_events = events[events.timestamp < split]
    test_events = events[events.timestamp >= split]
    user_map = {v: i for i, v in enumerate(users.user_id)}
    item_map = {v: i for i, v in enumerate(items.item_id)}
    categories = {v: i for i, v in enumerate(sorted(items.category.unique()))}
    item_categories = torch.tensor([categories[c] for c in items.category])
    positives: dict[int, set[int]] = {}
    pairs: list[tuple[int, int, float]] = []
    for row in train_events.itertuples():
        u, i = user_map[row.user_id], item_map[row.item_id]
        positives.setdefault(u, set()).add(i)
        pairs.append((u, i, 1.0))
    for u, known in positives.items():
        for i in sample_negatives(u, positives, len(items), min(len(known) * 2, 30), rng):
            pairs.append((u, i, 0.0))
    rng.shuffle(pairs)
    model = TwoTower(len(users), len(items), len(categories), embedding_dim)
    optimizer = torch.optim.Adam(model.parameters(), lr=0.005)
    loss_fn = nn.BCEWithLogitsLoss()
    tensor = torch.tensor(pairs)
    batch = 512
    final_loss = 0.0
    for _ in range(epochs):
        for start in range(0, len(tensor), batch):
            b = tensor[start : start + batch]
            logits = model(b[:, 0].long(), b[:, 1].long(), item_categories[b[:, 1].long()])
            loss = loss_fn(logits, b[:, 2].float())
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()
            final_loss = float(loss)
    model.eval()
    with torch.no_grad():
        item_embeddings = model.encode_items(torch.arange(len(items)), item_categories).numpy()
        user_embeddings = model.encode_users(torch.arange(len(users))).numpy()
    output.mkdir(parents=True, exist_ok=True)
    np.save(output / "item_embeddings.npy", item_embeddings)
    (output / "item_ids.json").write_text(json.dumps(items.item_id.tolist()))
    torch.save(
        {
            "state_dict": model.state_dict(),
            "user_map": user_map,
            "item_map": item_map,
            "categories": categories,
            "embedding_dim": embedding_dim,
        },
        output / "retrieval.pt",
    )
    actual: dict[str, set[str]] = {u: set(g.item_id) for u, g in test_events.groupby("user_id")}
    scores = []
    for user_id, truth in list(actual.items())[:500]:
        nearest = np.argsort(-(item_embeddings @ user_embeddings[user_map[user_id]]))[:20]
        pred = [items.item_id.iloc[i] for i in nearest]
        scores.append(
            (recall_at_k(truth, pred, 20), ndcg_at_k(truth, pred, 10), reciprocal_rank(truth, pred))
        )
    metrics = {
        "training_loss": final_loss,
        "recall_at_20": float(np.mean([x[0] for x in scores])),
        "ndcg_at_10": float(np.mean([x[1] for x in scores])),
        "mrr": float(np.mean([x[2] for x in scores])),
        "catalog_coverage": len(
            {
                i
                for u in list(actual)[:500]
                for i in [
                    items.item_id.iloc[j]
                    for j in np.argsort(-(item_embeddings @ user_embeddings[user_map[u]]))[:20]
                ]
            }
        )
        / len(items),
    }
    (output / "retrieval_metrics.json").write_text(json.dumps(metrics, indent=2))
    return metrics


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--data", type=Path, default=Path("data/raw"))
    p.add_argument("--output", type=Path, default=Path("artifacts"))
    p.add_argument("--epochs", type=int, default=3)
    p.add_argument("--embedding-dim", type=int, default=32)
    a = p.parse_args()
    print(json.dumps(train(a.data, a.output, a.epochs, a.embedding_dim), indent=2))


if __name__ == "__main__":
    main()
