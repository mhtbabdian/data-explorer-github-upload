import { Link, useParams } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { getTrip } from "../api/client";
import ErrorState from "../components/ErrorState";
import LoadingState from "../components/LoadingState";

function money(value: string | null) {
  return value ? `$${Number(value).toFixed(2)}` : "-";
}

function valueOrDash(value: string | number | null) {
  return value ?? "-";
}

export default function DetailPage({ authVersion, token }: { authVersion: number; token: string }) {
  const { id } = useParams();
  const hasToken = token.trim().length > 0;
  const trip = useQuery({
    queryKey: ["trip", id, authVersion],
    queryFn: () => getTrip(id ?? "", token),
    enabled: hasToken,
  });

  if (!hasToken) {
    return (
      <div className="page">
        <Link className="back-link" to="/search">Back to search</Link>
        <div className="state access-state">
          <strong>Record queries are locked.</strong>
          <span>Enter the API bearer token in the top bar to load this trip record.</span>
        </div>
      </div>
    );
  }

  if (trip.isLoading) {
    return (
      <div className="page">
        <LoadingState />
      </div>
    );
  }
  if (trip.isError || !trip.data) {
    return (
      <div className="page">
        <ErrorState message="The trip record could not be loaded." />
      </div>
    );
  }

  const item = trip.data;

  return (
    <div className="page">
      <Link className="back-link" to="/search">Back to search</Link>
      <section className="page-hero detail-hero">
        <div>
          <p className="eyebrow">Record detail</p>
          <h1>Trip #{item.id}</h1>
          <p className="page-lead">
            {item.pickup_borough} to {item.dropoff_borough} on {new Date(item.pickup_at).toLocaleDateString()}.
          </p>
        </div>
        <div className="hero-metrics">
          <div>
            <span>Total</span>
            <strong>{money(item.total_amount)}</strong>
          </div>
          <div>
            <span>Distance</span>
            <strong>{valueOrDash(item.trip_distance)} mi</strong>
          </div>
        </div>
      </section>
      <div className="detail-grid">
        <section>
          <h2>Route</h2>
          <dl className="detail-list">
            <div>
              <dt>Pickup</dt>
              <dd>{item.pickup_borough} / {item.pickup_zone}</dd>
            </div>
            <div>
              <dt>Dropoff</dt>
              <dd>{item.dropoff_borough} / {item.dropoff_zone}</dd>
            </div>
          </dl>
        </section>
        <section>
          <h2>Time</h2>
          <dl className="detail-list">
            <div>
              <dt>Pickup</dt>
              <dd>{new Date(item.pickup_at).toLocaleString()}</dd>
            </div>
            <div>
              <dt>Dropoff</dt>
              <dd>{new Date(item.dropoff_at).toLocaleString()}</dd>
            </div>
          </dl>
        </section>
        <section>
          <h2>Trip</h2>
          <dl className="detail-list">
            <div>
              <dt>Distance</dt>
              <dd>{valueOrDash(item.trip_distance)} miles</dd>
            </div>
            <div>
              <dt>Passengers</dt>
              <dd>{valueOrDash(item.passenger_count)}</dd>
            </div>
            <div>
              <dt>Rate</dt>
              <dd>{valueOrDash(item.rate_code)}</dd>
            </div>
          </dl>
        </section>
        <section>
          <h2>Fare</h2>
          <dl className="detail-list">
            <div>
              <dt>Total</dt>
              <dd>{money(item.total_amount)}</dd>
            </div>
            <div>
              <dt>Tip</dt>
              <dd>{money(item.tip_amount)}</dd>
            </div>
            <div>
              <dt>Payment</dt>
              <dd>{valueOrDash(item.payment_type)}</dd>
            </div>
          </dl>
        </section>
        <section>
          <h2>Quality</h2>
          <dl className="detail-list">
            <div>
              <dt>Airport trip</dt>
              <dd>{item.is_airport_trip ? "Yes" : "No"}</dd>
            </div>
            <div>
              <dt>Suspicious flag</dt>
              <dd>{item.is_suspicious ? "Yes" : "No"}</dd>
            </div>
            <div>
              <dt>Import batch</dt>
              <dd>{item.import_batch_id}</dd>
            </div>
          </dl>
        </section>
      </div>
    </div>
  );
}
