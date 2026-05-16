import { Link } from "react-router-dom";
import type { SearchItem } from "../api/types";

function minutes(seconds: number | null) {
  if (seconds === null) return "-";
  return `${Math.round(seconds / 60)} min`;
}

function money(value: string | null) {
  return value ? `$${Number(value).toFixed(2)}` : "-";
}

export default function ResultsTable({ items }: { items: SearchItem[] }) {
  if (items.length === 0) {
    return (
      <div className="state empty-state">
        <strong>No trips matched these filters.</strong>
        <span>Adjust the dates, locations, or fare range and run the search again.</span>
      </div>
    );
  }

  return (
    <div className="table-wrap">
      <table>
        <thead>
          <tr>
            <th>Pickup time</th>
            <th>Pickup zone</th>
            <th>Dropoff zone</th>
            <th>Distance</th>
            <th>Duration</th>
            <th>Passengers</th>
            <th>Payment</th>
            <th>Total</th>
            <th></th>
          </tr>
        </thead>
        <tbody>
          {items.map((item) => (
            <tr key={item.id}>
              <td className="nowrap">{new Date(item.pickup_at).toLocaleString()}</td>
              <td>
                <span className="zone-cell">
                  <strong>{item.pickup_zone}</strong>
                  <small>{item.pickup_borough}</small>
                </span>
              </td>
              <td>
                <span className="zone-cell">
                  <strong>{item.dropoff_zone}</strong>
                  <small>{item.dropoff_borough}</small>
                </span>
              </td>
              <td className="numeric">{item.trip_distance ?? "-"} mi</td>
              <td>{minutes(item.trip_duration_seconds)}</td>
              <td>{item.passenger_count ?? "-"}</td>
              <td>{item.payment_type ?? "-"}</td>
              <td className="numeric">{money(item.total_amount)}</td>
              <td>
                <Link className="table-action" to={`/records/${item.id}`}>Open</Link>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
