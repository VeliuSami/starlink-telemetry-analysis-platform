create table if not exists telemetry_observations (
    id bigserial primary key,
    satellite_id text not null,
    orbit_plane text not null,
    observed_at timestamptz not null,
    latitude double precision not null,
    longitude double precision not null,
    altitude_km double precision not null,
    latency_ms double precision not null,
    packet_loss_pct double precision not null,
    downlink_mbps double precision not null,
    uplink_mbps double precision not null,
    temperature_c double precision not null,
    battery_pct double precision not null,
    anomaly_score double precision not null default 0,
    anomaly_reason text not null default 'normal operations',
    updated_at timestamptz not null default now()
);

create index if not exists ix_telemetry_satellite_observed_at
    on telemetry_observations (satellite_id, observed_at desc);

create index if not exists ix_telemetry_anomaly_score
    on telemetry_observations (anomaly_score desc, observed_at desc);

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
)
select
    'STARLINK-' || (1000 + satellite_idx)::text,
    'plane-' || ((satellite_idx % 6) + 1)::text,
    now() - (sample_idx * interval '15 minutes'),
    -55 + random() * 110,
    -180 + random() * 360,
    535 + random() * 30,
    25 + random() * 45 + case when sample_idx % 37 = 0 then 90 else 0 end,
    random() * 1.8 + case when sample_idx % 41 = 0 then 5 else 0 end,
    80 + random() * 140,
    12 + random() * 55,
    -5 + random() * 55 + case when sample_idx % 53 = 0 then 35 else 0 end,
    55 + random() * 45,
    case when sample_idx % 37 = 0 or sample_idx % 41 = 0 or sample_idx % 53 = 0 then 0.82 else random() * 0.35 end,
    case
        when sample_idx % 37 = 0 then 'latency spike against orbital baseline'
        when sample_idx % 41 = 0 then 'packet loss outside expected distribution'
        when sample_idx % 53 = 0 then 'thermal reading exceeds modeled envelope'
        else 'normal operations'
    end
from generate_series(1, 12) as satellite_idx
cross join generate_series(0, 96) as sample_idx
on conflict do nothing;
