const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8080";

export type SatelliteSummary = {
  satelliteId: string;
  orbitPlane: string;
  lastSeenAt: string;
  healthScore: number;
  latestLatencyMs: number;
  latestPacketLossPct: number;
  latestAnomalyScore: number;
};

export type TelemetryPoint = {
  id: number;
  satelliteId: string;
  observedAt: string;
  latencyMs: number;
  packetLossPct: number;
  downlinkMbps: number;
  uplinkMbps: number;
  temperatureC: number;
  batteryPct: number;
  anomalyScore: number;
};

export type AnomalyPoint = {
  telemetryId: number;
  satelliteId: string;
  observedAt: string;
  anomalyScore: number;
  severity: string;
  explanation: string;
};

async function getJson<T>(path: string): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`);
  if (!response.ok) {
    throw new Error(`API request failed: ${response.status}`);
  }
  return response.json() as Promise<T>;
}

export const api = {
  satellites: () => getJson<SatelliteSummary[]>("/api/satellites"),
  telemetry: (satelliteId: string, hours = 24) =>
    getJson<TelemetryPoint[]>(`/api/telemetry?satelliteId=${encodeURIComponent(satelliteId)}&hours=${hours}`),
  anomalies: () => getJson<AnomalyPoint[]>("/api/anomalies?limit=10"),
};
