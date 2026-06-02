import numpy as np
import pandas as pd
from scipy import stats
import torch
from torch import nn

from telemetry_platform.db import load_training_frame, update_scores
from telemetry_platform.model import TelemetryAutoencoder, normalize


FEATURE_COLUMNS = [
    "latency_ms",
    "packet_loss_pct",
    "downlink_mbps",
    "uplink_mbps",
    "temperature_c",
    "battery_pct",
    "altitude_km",
]


def reason_from_row(row: pd.Series) -> str:
    if row["latency_ms_z"] > 2.5:
        return "latency spike against statistical baseline"
    if row["packet_loss_pct_z"] > 2.5:
        return "packet loss outside expected distribution"
    if row["temperature_c_z"] > 2.5:
        return "thermal reading exceeds modeled envelope"
    if row["reconstruction_error_z"] > 2.5:
        return "multi-signal drift detected by PyTorch autoencoder"
    return "normal operations"


def train_autoencoder(frame: pd.DataFrame) -> pd.DataFrame:
    features = torch.tensor(frame[FEATURE_COLUMNS].to_numpy(dtype=np.float32))
    normalized, _, _ = normalize(features)

    model = TelemetryAutoencoder(feature_count=len(FEATURE_COLUMNS))
    optimizer = torch.optim.Adam(model.parameters(), lr=0.01)
    loss_fn = nn.MSELoss()

    for _ in range(125):
        optimizer.zero_grad()
        reconstructed = model(normalized)
        loss = loss_fn(reconstructed, normalized)
        loss.backward()
        optimizer.step()

    with torch.no_grad():
        reconstruction_error = torch.mean((model(normalized) - normalized) ** 2, dim=1).numpy()

    scored = frame.copy()
    scored["reconstruction_error"] = reconstruction_error
    for column in ["latency_ms", "packet_loss_pct", "temperature_c", "reconstruction_error"]:
        scored[f"{column}_z"] = np.abs(stats.zscore(scored[column], nan_policy="omit"))

    max_signal = scored[
        ["latency_ms_z", "packet_loss_pct_z", "temperature_c_z", "reconstruction_error_z"]
    ].max(axis=1)
    scored["anomaly_score"] = np.clip(max_signal / 4.0, 0, 1).round(4)
    scored["anomaly_reason"] = scored.apply(reason_from_row, axis=1)
    return scored[["id", "anomaly_score", "anomaly_reason"]]


def main() -> None:
    frame = load_training_frame()
    if frame.empty:
        raise SystemExit("No telemetry observations found. Run telemetry_platform.simulate first.")

    scores = train_autoencoder(frame)
    update_scores(scores)
    print(f"Updated anomaly scores for {len(scores)} telemetry observations.")


if __name__ == "__main__":
    main()
