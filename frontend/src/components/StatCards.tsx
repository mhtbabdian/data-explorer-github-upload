import type { SummaryStats } from "../api/types";

function money(value: string | null) {
  return value ? `$${Number(value).toFixed(2)}` : "-";
}

export default function StatCards({ summary }: { summary: SummaryStats }) {
  return (
    <div className="stats-grid">
      <section>
        <span>Trips imported</span>
        <strong>{summary.total_trips.toLocaleString()}</strong>
        <small>Total clean records</small>
      </section>
      <section>
        <span>Average fare</span>
        <strong>{money(summary.average_fare)}</strong>
        <small>Mean total amount</small>
      </section>
      <section>
        <span>Average distance</span>
        <strong>{summary.average_distance ? `${Number(summary.average_distance).toFixed(2)} mi` : "-"}</strong>
        <small>Mean trip length</small>
      </section>
      <section>
        <span>Date range</span>
        <strong>{summary.first_pickup_date ?? "-"} to {summary.last_pickup_date ?? "-"}</strong>
        <small>Pickup window</small>
      </section>
    </div>
  );
}
