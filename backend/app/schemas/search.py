from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, Field, model_validator


class SearchParams(BaseModel):
    q: str | None = None
    date_from: date | None = None
    date_to: date | None = None
    pickup_borough: str | None = None
    pickup_zone_id: int | None = None
    dropoff_borough: str | None = None
    dropoff_zone_id: int | None = None
    payment_type: int | None = None
    min_fare: Decimal | None = Field(default=None, ge=0)
    max_fare: Decimal | None = Field(default=None, ge=0)
    min_distance: Decimal | None = Field(default=None, ge=0)
    max_distance: Decimal | None = Field(default=None, ge=0)
    min_passengers: int | None = Field(default=None, ge=0)
    max_passengers: int | None = Field(default=None, ge=0)
    is_airport_trip: bool | None = None
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=50, ge=1, le=100)
    sort: str = "pickup_at_desc"

    @model_validator(mode="after")
    def validate_ranges(self) -> "SearchParams":
        if self.date_from and self.date_to and self.date_to < self.date_from:
            raise ValueError("date_to must be on or after date_from")
        if self.min_fare is not None and self.max_fare is not None and self.max_fare < self.min_fare:
            raise ValueError("max_fare must be greater than or equal to min_fare")
        if self.min_distance is not None and self.max_distance is not None and self.max_distance < self.min_distance:
            raise ValueError("max_distance must be greater than or equal to min_distance")
        if self.min_passengers is not None and self.max_passengers is not None and self.max_passengers < self.min_passengers:
            raise ValueError("max_passengers must be greater than or equal to min_passengers")
        return self


class SearchItem(BaseModel):
    id: int
    pickup_at: datetime
    dropoff_at: datetime
    pickup_zone: str
    pickup_borough: str
    dropoff_zone: str
    dropoff_borough: str
    passenger_count: int | None
    trip_distance: Decimal | None
    trip_duration_seconds: int | None
    total_amount: Decimal | None
    payment_type: str | None


class SearchResponse(BaseModel):
    items: list[SearchItem]
    page: int
    page_size: int
    total: int

