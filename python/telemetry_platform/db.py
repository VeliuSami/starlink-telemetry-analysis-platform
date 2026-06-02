from collections.abc import Iterable

import pandas as pd
import psycopg

from telemetry_platform.config import load_settings


INSERT_SQL = """
insert into telemetry_observations (
    satellite_id,
    orbit_plane,
    observed_at,
    latitude,
    longitude,
    altitude_km,
    latency_ms,
    packet_loss_pct,
    downlink_mbps,
    uplink_mbps,
    temperature_c,
    battery_pct,
    anomaly_score,
    anomaly_reason
) values (
    %(satellite_id)s,
    %(orbit_plane)s,
    %(observed_at)s,
    %(latitude)s,
    %(longitude)s,
    %(altitude_km)s,
    %(latency_ms)s,
    %(packet_loss_pct)s,
    %(downlink_mbps)s,
    %(uplink_mbps)s,
    %(temperature_c)s,
    %(battery_pct)s,
    %(anomaly_score)s,
    %(anomaly_reason)s
)
"""


def write_observations(rows: Iterable[dict]) -> None:
    settings = load_settings()
    with psycopg.connect(settings.database_url) as connection:
        with connection.cursor() as cursor:
            cursor.executemany(INSERT_SQL, list(rows))
        connection.commit()


def load_training_frame() -> pd.DataFrame:
    settings = load_settings()
    query = """
        select
            id,
            satellite_id,
            observed_at,
            latency_ms,
            packet_loss_pct,
            downlink_mbps,
            uplink_mbps,
            temperature_c,
            battery_pct,
            altitude_km
        from telemetry_observations
        order by observed_at;
    """
    with psycopg.connect(settings.database_url) as connection:
        return pd.read_sql(query, connection)


def update_scores(scores: pd.DataFrame) -> None:
    settings = load_settings()
    payload = scores[["id", "anomaly_score", "anomaly_reason"]].to_dict("records")
    with psycopg.connect(settings.database_url) as connection:
        with connection.cursor() as cursor:
            cursor.executemany(
                """
                update telemetry_observations
                set anomaly_score = %(anomaly_score)s,
                    anomaly_reason = %(anomaly_reason)s,
                    updated_at = now()
                where id = %(id)s
                """,
                payload,
            )
        connection.commit()
