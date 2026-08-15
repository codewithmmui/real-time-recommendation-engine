from __future__ import annotations

import torch
from torch import nn


class TwoTower(nn.Module):
    def __init__(self, users: int, items: int, categories: int, embedding_dim: int = 32) -> None:
        super().__init__()
        self.user_embedding = nn.Embedding(users, embedding_dim)
        self.item_embedding = nn.Embedding(items, embedding_dim)
        self.category_embedding = nn.Embedding(categories, embedding_dim)
        self.user_projection = nn.Sequential(
            nn.Linear(embedding_dim, embedding_dim),
            nn.ReLU(),
            nn.Linear(embedding_dim, embedding_dim),
        )
        self.item_projection = nn.Sequential(
            nn.Linear(embedding_dim * 2, embedding_dim),
            nn.ReLU(),
            nn.Linear(embedding_dim, embedding_dim),
        )

    def encode_users(self, user_ids: torch.Tensor) -> torch.Tensor:
        return nn.functional.normalize(self.user_projection(self.user_embedding(user_ids)), dim=-1)

    def encode_items(self, item_ids: torch.Tensor, category_ids: torch.Tensor) -> torch.Tensor:
        values = torch.cat(
            [self.item_embedding(item_ids), self.category_embedding(category_ids)], dim=-1
        )
        return nn.functional.normalize(self.item_projection(values), dim=-1)

    def forward(
        self, users: torch.Tensor, items: torch.Tensor, categories: torch.Tensor
    ) -> torch.Tensor:
        return (self.encode_users(users) * self.encode_items(items, categories)).sum(-1)
