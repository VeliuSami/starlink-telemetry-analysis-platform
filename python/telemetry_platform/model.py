import torch
from torch import nn


class TelemetryAutoencoder(nn.Module):
    def __init__(self, feature_count: int) -> None:
        super().__init__()
        self.encoder = nn.Sequential(
            nn.Linear(feature_count, 16),
            nn.ReLU(),
            nn.Linear(16, 6),
            nn.ReLU(),
        )
        self.decoder = nn.Sequential(
            nn.Linear(6, 16),
            nn.ReLU(),
            nn.Linear(16, feature_count),
        )

    def forward(self, features: torch.Tensor) -> torch.Tensor:
        encoded = self.encoder(features)
        return self.decoder(encoded)


def normalize(features: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
    mean = features.mean(dim=0)
    std = features.std(dim=0).clamp_min(1e-6)
    return (features - mean) / std, mean, std
