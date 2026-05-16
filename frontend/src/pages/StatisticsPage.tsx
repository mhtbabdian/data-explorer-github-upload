import { useQuery } from "@tanstack/react-query";
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { getDailyTrends, getSummary, getTopZones } from "../api/client";
import ErrorState from "../components/ErrorState";
import LoadingState from "../components/LoadingState";
import StatCards from "../components/StatCards";

export default function StatisticsPage({ authVersion, token }: { authVersion: number; token: string }) {
  const hasToken = token.trim().length > 0;
  const summary = useQuery({ queryKey: ["summary", authVersion], queryFn: () => getSummary(token), enabled: hasToken });
  const pickup = useQuery({
    queryKey: ["top-pickup", authVersion],
    queryFn: () => getTopZones("pickup", token),
    enabled: hasToken,
  });
  const daily = useQuery({ queryKey: ["daily", authVersion], queryFn: () => getDailyTrends(token), enabled: hasToken });

  if (!hasToken) {
    return (
      <div className="page">
        <section className="page-hero">
          <div>
            <p className="eyebrow">Analytics</p>
            <h1>Trip statistics</h1>
            <p className="page-lead">
              The dashboard shell is visible. Statistics are loaded only after a valid API token is entered.
            </p>
          </div>
        </section>
        <div className="state access-state">
          <strong>Statistics are locked.</strong>
          <span>Enter the API bearer token in the top bar to query summary, trend, and hotspot data.</span>
        </div>
        <div className="stats-grid placeholder-stats" aria-label="Placeholder statistics">
          <section>
            <span>Placeholder</span>
            <strong>Lorem</strong>
            <small>Total clean records</small>
          </section>
          <section>
            <span>Average fare</span>
            <strong>$--.--</strong>
            <small>Token required</small>
          </section>
          <section>
            <span>Average distance</span>
            <strong>-- mi</strong>
            <small>Token required</small>
          </section>
          <section>
            <span>Date range</span>
            <strong>Pending</strong>
            <small>Placeholder data</small>
          </section>
        </div>
        <section className="panel placeholder-panel" aria-label="Placeholder chart">
          <div className="section-toolbar">
            <div>
              <p className="eyebrow">Placeholder</p>
              <h2>Paper chart preview</h2>
            </div>
            <span className="data-chip">No API query</span>
          </div>
          <div className="placeholder-bars" aria-hidden="true">
            <span style={{ height: "42%" }}></span>
            <span style={{ height: "68%" }}></span>
            <span style={{ height: "52%" }}></span>
            <span style={{ height: "84%" }}></span>
            <span style={{ height: "61%" }}></span>
            <span style={{ height: "74%" }}></span>
          </div>
        </section>
      </div>
    );
  }

  if (summary.isLoading) {
    return (
      <div className="page">
        <LoadingState />
      </div>
    );
  }
  if (summary.isError || !summary.data) {
    return (
      <div className="page">
        <ErrorState message="Statistics could not be loaded." />
      </div>
    );
  }

  return (
    <div className="page">
      <section className="page-hero">
        <div>
          <p className="eyebrow">Analytics</p>
          <h1>Trip statistics</h1>
          <p className="page-lead">
            Summary metrics, daily demand, and busiest pickup areas from the imported taxi data.
          </p>
        </div>
      </section>
      <StatCards summary={summary.data} />
      <section className="panel chart-panel">
        <div className="section-toolbar">
          <div>
            <p className="eyebrow">Trend</p>
            <h2>Daily trip volume</h2>
          </div>
        </div>
        <div className="chart">
          <ResponsiveContainer width="100%" height={280}>
            <BarChart data={daily.data ?? []} margin={{ top: 8, right: 12, bottom: 0, left: 0 }}>
              <CartesianGrid strokeDasharray="3 3" vertical={false} />
              <XAxis dataKey="pickup_date" />
              <YAxis />
              <Tooltip />
              <Bar dataKey="trip_count" fill="#6d28d9" radius={[6, 6, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </section>
      <section className="panel">
        <div className="section-toolbar">
          <div>
            <p className="eyebrow">Hotspots</p>
            <h2>Top pickup zones</h2>
          </div>
          <span className="data-chip">{(pickup.data ?? []).length} zones</span>
        </div>
        <ol className="rank-list">
          {(pickup.data ?? []).map((zone) => (
            <li key={`${zone.borough}-${zone.zone}`}>
              <span>
                <strong>{zone.zone}</strong>
                <small>{zone.borough}</small>
              </span>
              <strong>{zone.trip_count.toLocaleString()}</strong>
            </li>
          ))}
        </ol>
      </section>
    </div>
  );
}
