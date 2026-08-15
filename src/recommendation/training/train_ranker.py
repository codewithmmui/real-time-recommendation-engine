from __future__ import annotations

import argparse
import json
from pathlib import Path

import joblib
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import average_precision_score, log_loss, roc_auc_score

from recommendation.core.constants import EVENT_WEIGHTS

FEATURES = ["retrieval_score", "item_popularity", "price", "rating", "position", "user_activity"]


def train(data_dir: Path, output: Path) -> dict[str, float]:
    events = pd.read_parquet(data_dir / "events.parquet").sort_values("timestamp")
    items = pd.read_parquet(data_dir / "items.parquet")
    frame = events.merge(items[["item_id", "popularity", "price", "rating"]], on="item_id")
    frame["retrieval_score"] = frame.event_type.map(EVENT_WEIGHTS)
    frame["item_popularity"] = frame.popularity
    frame["user_activity"] = frame.groupby("user_id").cumcount()
    frame["label"] = frame.event_type.isin(["recommendation_click", "purchase"]).astype(int)
    cutoff = int(len(frame) * 0.8)
    training, testing = frame.iloc[:cutoff], frame.iloc[cutoff:]
    model = HistGradientBoostingClassifier(
        max_iter=100, max_leaf_nodes=31, l2_regularization=1, random_state=42
    ).fit(training[FEATURES], training.label)
    probability = model.predict_proba(testing[FEATURES])[:, 1]
    metrics = {
        "roc_auc": roc_auc_score(testing.label, probability),
        "pr_auc": average_precision_score(testing.label, probability),
        "log_loss": log_loss(testing.label, probability),
    }
    output.mkdir(parents=True, exist_ok=True)
    joblib.dump({"model": model, "features": FEATURES}, output / "ranker.joblib")
    (output / "ranker_metrics.json").write_text(json.dumps(metrics, indent=2))
    return metrics


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--data", type=Path, default=Path("data/raw"))
    p.add_argument("--output", type=Path, default=Path("artifacts"))
    a = p.parse_args()
    print(json.dumps(train(a.data, a.output), indent=2))


if __name__ == "__main__":
    main()
