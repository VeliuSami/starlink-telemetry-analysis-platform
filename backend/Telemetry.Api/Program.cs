using Npgsql;
using Telemetry.Api.Models;
using Telemetry.Api.Services;

var builder = WebApplication.CreateBuilder(args);

builder.Services.AddCors(options =>
{
    options.AddDefaultPolicy(policy =>
        policy.AllowAnyHeader()
            .AllowAnyMethod()
            .AllowAnyOrigin());
});

var connectionString = builder.Configuration.GetConnectionString("TelemetryDb")
    ?? throw new InvalidOperationException("Missing TelemetryDb connection string.");

builder.Services.AddSingleton(NpgsqlDataSource.Create(connectionString));
builder.Services.AddScoped<TelemetryRepository>();
builder.Services.AddEndpointsApiExplorer();

var app = builder.Build();

app.UseCors();

app.MapGet("/health", async (TelemetryRepository repository, CancellationToken cancellationToken) =>
{
    var canConnect = await repository.CanConnectAsync(cancellationToken);
    return canConnect
        ? Results.Ok(new HealthResponse("healthy", DateTimeOffset.UtcNow))
        : Results.StatusCode(StatusCodes.Status503ServiceUnavailable);
});

app.MapGet("/api/satellites", async (TelemetryRepository repository, CancellationToken cancellationToken) =>
    Results.Ok(await repository.GetSatelliteSummariesAsync(cancellationToken)));

app.MapGet("/api/telemetry", async (
    string satelliteId,
    int? hours,
    TelemetryRepository repository,
    CancellationToken cancellationToken) =>
{
    var lookbackHours = Math.Clamp(hours ?? 24, 1, 168);
    return Results.Ok(await repository.GetTelemetryAsync(satelliteId, lookbackHours, cancellationToken));
});

app.MapGet("/api/anomalies", async (
    int? limit,
    TelemetryRepository repository,
    CancellationToken cancellationToken) =>
{
    var rowLimit = Math.Clamp(limit ?? 50, 1, 500);
    return Results.Ok(await repository.GetAnomaliesAsync(rowLimit, cancellationToken));
});

app.MapPost("/api/predictions", async (
    PredictionRequest request,
    TelemetryRepository repository,
    CancellationToken cancellationToken) =>
{
    await repository.SavePredictionAsync(request, cancellationToken);
    return Results.Accepted(value: request);
});

app.Run();
