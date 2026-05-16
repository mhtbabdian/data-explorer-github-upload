import type { PaymentType, Zone } from "../api/types";

export type FilterState = {
  q: string;
  date_from: string;
  date_to: string;
  pickup_borough: string;
  pickup_zone_id: string;
  dropoff_borough: string;
  dropoff_zone_id: string;
  payment_type: string;
  min_fare: string;
  max_fare: string;
  min_distance: string;
  max_distance: string;
  min_passengers: string;
  max_passengers: string;
  is_airport_trip: boolean;
  sort: string;
};

export const defaultFilters: FilterState = {
  q: "",
  date_from: "2024-01-01",
  date_to: "2024-01-31",
  pickup_borough: "",
  pickup_zone_id: "",
  dropoff_borough: "",
  dropoff_zone_id: "",
  payment_type: "",
  min_fare: "",
  max_fare: "",
  min_distance: "",
  max_distance: "",
  min_passengers: "",
  max_passengers: "",
  is_airport_trip: false,
  sort: "pickup_at_desc",
};

export default function SearchFilters({
  filters,
  zones,
  paymentTypes,
  onChange,
  onSubmit,
}: {
  filters: FilterState;
  zones: Zone[];
  paymentTypes: PaymentType[];
  onChange: (filters: FilterState) => void;
  onSubmit: () => void;
}) {
  const boroughs = Array.from(new Set(zones.map((zone) => zone.borough))).sort();

  function setField(name: keyof FilterState, value: string | boolean) {
    onChange({ ...filters, [name]: value });
  }

  return (
    <form
      className="filter-panel"
      onSubmit={(event) => {
        event.preventDefault();
        onSubmit();
      }}
    >
      <div className="filter-heading">
        <div>
          <p className="eyebrow">Filters</p>
          <h2>Refine the trip set</h2>
        </div>
        <button type="submit">Run search</button>
      </div>
      <div className="filters">
        <label className="wide-field">
          Search
          <input placeholder="Zone, borough, payment..." value={filters.q} onChange={(event) => setField("q", event.target.value)} />
        </label>
        <label>
          From
          <input type="date" value={filters.date_from} onChange={(event) => setField("date_from", event.target.value)} />
        </label>
        <label>
          To
          <input type="date" value={filters.date_to} onChange={(event) => setField("date_to", event.target.value)} />
        </label>
        <label>
          Pickup borough
          <select value={filters.pickup_borough} onChange={(event) => setField("pickup_borough", event.target.value)}>
            <option value="">Any</option>
            {boroughs.map((borough) => (
              <option key={borough}>{borough}</option>
            ))}
          </select>
        </label>
        <label>
          Pickup zone
          <select value={filters.pickup_zone_id} onChange={(event) => setField("pickup_zone_id", event.target.value)}>
            <option value="">Any</option>
            {zones.map((zone) => (
              <option key={zone.location_id} value={zone.location_id}>
                {zone.borough} - {zone.zone}
              </option>
            ))}
          </select>
        </label>
        <label>
          Dropoff borough
          <select value={filters.dropoff_borough} onChange={(event) => setField("dropoff_borough", event.target.value)}>
            <option value="">Any</option>
            {boroughs.map((borough) => (
              <option key={borough}>{borough}</option>
            ))}
          </select>
        </label>
        <label>
          Dropoff zone
          <select value={filters.dropoff_zone_id} onChange={(event) => setField("dropoff_zone_id", event.target.value)}>
            <option value="">Any</option>
            {zones.map((zone) => (
              <option key={zone.location_id} value={zone.location_id}>
                {zone.borough} - {zone.zone}
              </option>
            ))}
          </select>
        </label>
        <label>
          Payment
          <select value={filters.payment_type} onChange={(event) => setField("payment_type", event.target.value)}>
            <option value="">Any</option>
            {paymentTypes.map((payment) => (
              <option key={payment.id} value={payment.id}>
                {payment.name}
              </option>
            ))}
          </select>
        </label>
        <label>
          Min fare
          <input inputMode="decimal" placeholder="0.00" value={filters.min_fare} onChange={(event) => setField("min_fare", event.target.value)} />
        </label>
        <label>
          Max fare
          <input inputMode="decimal" placeholder="75.00" value={filters.max_fare} onChange={(event) => setField("max_fare", event.target.value)} />
        </label>
        <label>
          Min miles
          <input inputMode="decimal" placeholder="0" value={filters.min_distance} onChange={(event) => setField("min_distance", event.target.value)} />
        </label>
        <label>
          Max miles
          <input inputMode="decimal" placeholder="20" value={filters.max_distance} onChange={(event) => setField("max_distance", event.target.value)} />
        </label>
        <label>
          Sort
          <select value={filters.sort} onChange={(event) => setField("sort", event.target.value)}>
            <option value="pickup_at_desc">Newest pickup</option>
            <option value="pickup_at_asc">Oldest pickup</option>
            <option value="fare_desc">Highest fare</option>
            <option value="distance_desc">Longest distance</option>
          </select>
        </label>
        <label className="checkbox">
          <input
            type="checkbox"
            checked={filters.is_airport_trip}
            onChange={(event) => setField("is_airport_trip", event.target.checked)}
          />
          Airport trips only
        </label>
      </div>
    </form>
  );
}
