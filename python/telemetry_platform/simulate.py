import argparse
from datetime import UTC, datetime, timedelta
import random

import numpy as np

from telemetry_platform.db import write_observations


def build_rows(total_rows: int) -> list[dict]:
    rng = np.random.default_rng(seed=42)
    now = datetime.now(tz=UTC)
    satellites = [f"STARLINK-{1000 + idx}" for idx in range(1, 25)]
    rows: list[dict] = []

    for index in range(total_rows):
        satellite_index = index % len(satellites)
        is_anomaly = random.random() < 0.045
        latency = float(rng.normal(42, 9) + (rng.normal(110, 20) if is_anomaly else 0))
        packet_loss = float(max(0, rng.normal(0.8, 0.35) + (rng.normal(4.5, 1.2) if is_anomaly else 0)))
        temperature = float(rng.normal(22, 8) + (rng.normal(28, 8) if is_anomaly and random.random() < 0.5 else 0))

        rows.append(
            {
                "satellite_id": satellites[satellite_index],
                "orbit_plane": f"plane-{(satellite_index % 6) + 1}",
                "observed_at": now - timedelta(minutes=5 * index),
                "latitude": float(rng.uniform(-60, 60)),
                "longitude": float(rng.uniform(-180, 180)),
                "altitude_km": float(rng.normal(550, 8)),
                "latency_ms": max(1, latency),
                "packet_loss_pct": max(0, packet_loss),
                "downlink_mbps": float(max(1, rng.normal(145, 30) - (35 if is_anomaly else 0))),
                "uplink_mbps": float(max(1, rng.normal(35, 8) - (10 if is_anomaly else 0))),
                "temperature_c": temperature,
                "battery_pct": float(np.clip(rng.normal(82, 8), 5, 100)),
                "anomaly_score": 0.75 if is_anomaly else 0.05,
                "anomaly_reason": "simulated degraded link conditions" if is_anomaly else "normal operations",
            }
        )

    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate and ingest simulated satellite telemetry.")
    parser.add_argument("--rows", type=int, default=1000, help="Number of telemetry rows to generate.")
    args = parser.parse_args()

    rows = build_rows(args.rows)
    write_observations(rows)
    print(f"Inserted {len(rows)} telemetry observations.")


if __name__ == "__main__":
    main()
