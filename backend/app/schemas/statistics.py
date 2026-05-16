from datetime import date
from decimal import Decimal

from pydantic import BaseModel


class SummaryStats(BaseModel):
    total_trips: int
    average_fare: Decimal | None
    average_distance: Decimal | None
    average_duration_seconds: Decimal | None
    first_pickup_date: date | None
    last_pickup_date: date | None


class ZoneStat(BaseModel):
    borough: str
    zone: str
    trip_count: int


class DailyTrend(BaseModel):
    pickup_date: date
    trip_count: int

