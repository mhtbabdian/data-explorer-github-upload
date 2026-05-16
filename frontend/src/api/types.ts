export type Zone = {
  location_id: number;
  borough: string;
  zone: string;
  service_zone: string | null;
};

export type PaymentType = {
  id: number;
  name: string;
};

export type SearchItem = {
  id: number;
  pickup_at: string;
  dropoff_at: string;
  pickup_zone: string;
  pickup_borough: string;
  dropoff_zone: string;
  dropoff_borough: string;
  passenger_count: number | null;
  trip_distance: string | null;
  trip_duration_seconds: number | null;
  total_amount: string | null;
  payment_type: string | null;
};

export type SearchResponse = {
  items: SearchItem[];
  page: number;
  page_size: number;
  total: number;
};

export type TripDetail = SearchItem & {
  import_batch_id: number;
  average_speed_mph: string | null;
  fare_amount: string | null;
  extra: string | null;
  mta_tax: string | null;
  tip_amount: string | null;
  tolls_amount: string | null;
  improvement_surcharge: string | null;
  congestion_surcharge: string | null;
  airport_fee: string | null;
  rate_code: string | null;
  vendor: string | null;
  is_airport_trip: boolean;
  is_suspicious: boolean;
};

export type SummaryStats = {
  total_trips: number;
  average_fare: string | null;
  average_distance: string | null;
  average_duration_seconds: string | null;
  first_pickup_date: string | null;
  last_pickup_date: string | null;
};

export type ZoneStat = {
  borough: string;
  zone: string;
  trip_count: number;
};

export type DailyTrend = {
  pickup_date: string;
  trip_count: number;
};

