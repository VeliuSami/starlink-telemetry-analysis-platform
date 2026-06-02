using Dapper;
using Npgsql;
using Telemetry.Api.Models;

namespace Telemetry.Api.Services;

public sealed class TelemetryRepository(NpgsqlDataSource dataSource)
{
    public async Task<bool> CanConnectAsync(CancellationToken cancellationToken)
    {
        await using var connection = await dataSource.OpenConnectionAsync(cancellationToken);
        var result = await connection.ExecuteScalarAsync<int>(new CommandDefinition("select 1", cancellationToken: cancellationToken));
        return result == 1;
    }

    public async Task<IReadOnlyList<SatelliteSummary>> GetSatelliteSummariesAsync(CancellationToken cancellationToken)
    {
        const string sql = """
            with latest as (
                select distinct on (satellite_id)
                    satellite_id,
                    orbit_plane,
                    observed_at,
                    latency_ms,
                    packet_loss_pct,
                    anomaly_score,
                    greatest(0, 100 - (latency_ms / 2) - (packet_loss_pct * 10) - (anomaly_score * 25)) as health_score
                from telemetry_observations
                order by satellite_id, observed_at desc
            )
            select
                satellite_id as SatelliteId,
                orbit_plane as OrbitPlane,
                observed_at as LastSeenAt,
                health_score as HealthScore,
                latency_ms as LatestLatencyMs,
                packet_loss_pct as LatestPacketLossPct,
                anomaly_score as LatestAnomalyScore
            from latest
            order by health_score asc, satellite_id;
            """;

        await using var connection = await dataSource.OpenConnectionAsync(cancellationToken);
        var rows = await connection.QueryAsync<SatelliteSummary>(new CommandDefinition(sql, cancellationToken: cancellationToken));
        return rows.AsList();
    }

    public async Task<IReadOnlyList<TelemetryPoint>> GetTelemetryAsync(string satelliteId, int hours, CancellationToken cancellationToken)
    {
        const string sql = """
            select
                id as Id,
                satellite_id as SatelliteId,
                observed_at as ObservedAt,
                latitude as Latitude,
                longitude as Longitude,
                altitude_km as AltitudeKm,
                latency_ms as LatencyMs,
                packet_loss_pct as PacketLossPct,
                downlink_mbps as DownlinkMbps,
                uplink_mbps as UplinkMbps,
                temperature_c as TemperatureC,
                battery_pct as BatteryPct,
                anomaly_score as AnomalyScore
            from telemetry_observations
            where satellite_id = @SatelliteId
              and observed_at >= now() - (@Hours * interval '1 hour')
            order by observed_at;
            """;

        await using var connection = await dataSource.OpenConnectionAsync(cancellationToken);
        var rows = await connection.QueryAsync<TelemetryPoint>(
            new CommandDefinition(sql, new { SatelliteId = satelliteId, Hours = hours }, cancellationToken: cancellationToken)
        );
        return rows.AsList();
    }

    public async Task<IReadOnlyList<AnomalyPoint>> GetAnomaliesAsync(int limit, CancellationToken cancellationToken)
    {
        const string sql = """
            select
                id as TelemetryId,
                satellite_id as SatelliteId,
                observed_at as ObservedAt,
                anomaly_score as AnomalyScore,
                case
                    when anomaly_score >= 0.85 then 'critical'
                    when anomaly_score >= 0.65 then 'warning'
                    else 'watch'
                end as Severity,
                anomaly_reason as Explanation
            from telemetry_observations
            where anomaly_score >= 0.5
            order by anomaly_score desc, observed_at desc
            limit @Limit;
            """;

        await using var connection = await dataSource.OpenConnectionAsync(cancellationToken);
        var rows = await connection.QueryAsync<AnomalyPoint>(
            new CommandDefinition(sql, new { Limit = limit }, cancellationToken: cancellationToken)
        );
        return rows.AsList();
    }

    public async Task SavePredictionAsync(PredictionRequest request, CancellationToken cancellationToken)
    {
        const string sql = """
            update telemetry_observations
            set anomaly_score = @AnomalyScore,
                anomaly_reason = @Explanation,
                updated_at = now()
            where id = @TelemetryId;
            """;

        await using var connection = await dataSource.OpenConnectionAsync(cancellationToken);
        await connection.ExecuteAsync(new CommandDefinition(sql, request, cancellationToken: cancellationToken));
    }
}
