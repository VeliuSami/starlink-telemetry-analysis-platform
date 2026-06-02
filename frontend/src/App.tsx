import { useEffect, useMemo, useState } from "react";
import {
  Area,
  AreaChart,
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { AnomalyPoint, SatelliteSummary, TelemetryPoint, api } from "./api";

type LoadState = "idle" | "loading" | "ready" | "error";

export function App() {
  const [satellites, setSatellites] = useState<SatelliteSummary[]>([]);
  const [telemetry, setTelemetry] = useState<TelemetryPoint[]>([]);
  const [anomalies, setAnomalies] = useState<AnomalyPoint[]>([]);
  const [selectedSatellite, setSelectedSatellite] = useState<string>("");
  const [state, setState] = useState<LoadState>("idle");

  useEffect(() => {
    setState("loading");
    Promise.all([api.satellites(), api.anomalies()])
      .then(([satelliteRows, anomalyRows]) => {
        setSatellites(satelliteRows);
        setAnomalies(anomalyRows);
        setSelectedSatellite(satelliteRows[0]?.satelliteId ?? "");
        setState("ready");
      })
      .catch(() => setState("error"));
  }, []);

  useEffect(() => {
    if (!selectedSatellite) {
      return;
    }
    api.telemetry(selectedSatellite).then(setTelemetry).catch(() => setTelemetry([]));
  }, [selectedSatellite]);

  const chartData = useMemo(
    () =>
      telemetry.map((point) => ({
        time: new Date(point.observedAt).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }),
        latency: Math.round(point.latencyMs),
        packetLoss: Number(point.packetLossPct.toFixed(2)),
        anomalyScore: Number(point.anomalyScore.toFixed(2)),
        temperature: Math.round(point.temperatureC),
      })),
    [telemetry],
  );

  const fleetHealth = useMemo(() => {
    if (satellites.length === 0) {
      return 0;
    }
    const total = satellites.reduce((sum, satellite) => sum + satellite.healthScore, 0);
    return Math.round(total / satellites.length);
  }, [satellites]);

  return (
    <main className="app-shell">
      <section className="hero">
        <div>
          <p className="eyebrow">Satellite Telemetry Analysis Platform</p>
          <h1>Always-on fleet intelligence for Starlink-style constellations.</h1>
          <p className="lede">
            Ingest telemetry, score anomalies with PyTorch, expose predictions through .NET APIs, and monitor the
            fleet from React and Grafana.
          </p>
        </div>
        <div className="status-card">
          <span>Fleet Health</span>
          <strong>{fleetHealth}%</strong>
          <small>{state === "error" ? "API unavailable" : `${satellites.length} satellites tracked`}</small>
        </div>
      </section>

      <section className="metric-grid">
        <Metric label="Satellites" value={satellites.length.toString()} />
        <Metric label="Critical Signals" value={anomalies.filter((item) => item.severity === "critical").length.toString()} />
        <Metric label="Selected Asset" value={selectedSatellite || "Waiting"} />
        <Metric label="Telemetry Points" value={telemetry.length.toString()} />
      </section>

      <section className="panel-grid">
        <article className="panel wide">
          <div className="panel-header">
            <div>
              <p className="eyebrow">Historical Analysis</p>
              <h2>Latency and packet loss</h2>
            </div>
            <select value={selectedSatellite} onChange={(event) => setSelectedSatellite(event.target.value)}>
              {satellites.map((satellite) => (
                <option key={satellite.satelliteId} value={satellite.satelliteId}>
                  {satellite.satelliteId}
                </option>
              ))}
            </select>
          </div>
          <ResponsiveContainer width="100%" height={320}>
            <LineChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#243244" />
              <XAxis dataKey="time" stroke="#94a3b8" />
              <YAxis stroke="#94a3b8" />
              <Tooltip contentStyle={{ background: "#0f172a", border: "1px solid #334155" }} />
              <Line type="monotone" dataKey="latency" stroke="#38bdf8" strokeWidth={2} dot={false} />
              <Line type="monotone" dataKey="packetLoss" stroke="#f97316" strokeWidth={2} dot={false} />
            </LineChart>
          </ResponsiveContainer>
        </article>

        <article className="panel">
          <p className="eyebrow">ML Prediction</p>
          <h2>Anomaly score</h2>
          <ResponsiveContainer width="100%" height={320}>
            <AreaChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#243244" />
              <XAxis dataKey="time" stroke="#94a3b8" />
              <YAxis stroke="#94a3b8" />
              <Tooltip contentStyle={{ background: "#0f172a", border: "1px solid #334155" }} />
              <Area type="monotone" dataKey="anomalyScore" stroke="#a78bfa" fill="#7c3aed55" />
            </AreaChart>
          </ResponsiveContainer>
        </article>
      </section>

      <section className="panel">
        <p className="eyebrow">Operational Queue</p>
        <h2>Recent anomalies</h2>
        <div className="anomaly-list">
          {anomalies.map((anomaly) => (
            <div className="anomaly-row" key={anomaly.telemetryId}>
              <span className={`severity ${anomaly.severity}`}>{anomaly.severity}</span>
              <strong>{anomaly.satelliteId}</strong>
              <span>{anomaly.explanation}</span>
              <small>{new Date(anomaly.observedAt).toLocaleString()}</small>
            </div>
          ))}
        </div>
      </section>
    </main>
  );
}

function Metric({ label, value }: { label: string; value: string }) {
  return (
    <article className="metric">
      <span>{label}</span>
      <strong>{value}</strong>
    </article>
  );
}
