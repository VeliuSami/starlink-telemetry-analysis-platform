namespace Telemetry.Api.Models;

public sealed record SatelliteSummary(
    string SatelliteId,
    string OrbitPlane,
    DateTimeOffset LastSeenAt,
    double HealthScore,
    double LatestLatencyMs,
    double LatestPacketLossPct,
    double LatestAnomalyScore
);

public sealed record TelemetryPoint(
    long Id,
    string SatelliteId,
    DateTimeOffset ObservedAt,
    double Latitude,
    double Longitude,
    double AltitudeKm,
    double LatencyMs,
    double PacketLossPct,
    double DownlinkMbps,
    double UplinkMbps,
    double TemperatureC,
    double BatteryPct,
    double AnomalyScore
);

public sealed record AnomalyPoint(
    long TelemetryId,
    string SatelliteId,
    DateTimeOffset ObservedAt,
    double AnomalyScore,
    string Severity,
    string Explanation
);

public sealed record PredictionRequest(
    long TelemetryId,
    double AnomalyScore,
    string Severity,
    string Explanation
);

public sealed record HealthResponse(string Status, DateTimeOffset CheckedAt);
