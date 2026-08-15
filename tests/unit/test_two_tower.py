import torch

from recommendation.models.two_tower import TwoTower


def test_two_tower_dimensions() -> None:
    model = TwoTower(5, 8, 3, 16)
    assert model(torch.tensor([0, 1]), torch.tensor([1, 2]), torch.tensor([0, 1])).shape == (2,)
