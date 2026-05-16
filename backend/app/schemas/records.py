from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel


class TripDetail(BaseModel):
    id: int
    import_batch_id: int
    pickup_at: datetime
    dropoff_at: datetime
    pickup_borough: str
    pickup_zone: str
    dropoff_borough: str
    dropoff_zone: str
    passenger_count: int | None
    trip_distance: Decimal | None
    trip_duration_seconds: int | None
    average_speed_mph: Decimal | None
    fare_amount: Decimal | None
    extra: Decimal | None
    mta_tax: Decimal | None
    tip_amount: Decimal | None
    tolls_amount: Decimal | None
    improvement_surcharge: Decimal | None
    congestion_surcharge: Decimal | None
    airport_fee: Decimal | None
    total_amount: Decimal | None
    payment_type: str | None
    rate_code: str | None
    vendor: str | None
    is_airport_trip: bool
    is_suspicious: bool

