from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.schemas.search import SearchParams

SORT_FIELDS = {
    "pickup_at_desc": "t.pickup_at DESC",
    "pickup_at_asc": "t.pickup_at ASC",
    "fare_desc": "t.total_amount DESC NULLS LAST",
    "distance_desc": "t.trip_distance DESC NULLS LAST",
}


def _build_filters(params: SearchParams) -> tuple[list[str], dict[str, object]]:
    filters: list[str] = []
    values: dict[str, object] = {}

    if params.q:
        filters.append("(pz.zone ILIKE :q OR dz.zone ILIKE :q OR pz.borough ILIKE :q OR dz.borough ILIKE :q)")
        values["q"] = f"%{params.q}%"
    if params.date_from:
        filters.append("t.pickup_date >= :date_from")
        values["date_from"] = params.date_from
    if params.date_to:
        filters.append("t.pickup_date <= :date_to")
        values["date_to"] = params.date_to
    if params.pickup_borough:
        filters.append("pz.borough = :pickup_borough")
        values["pickup_borough"] = params.pickup_borough
    if params.pickup_zone_id:
        filters.append("t.pickup_location_id = :pickup_zone_id")
        values["pickup_zone_id"] = params.pickup_zone_id
    if params.dropoff_borough:
        filters.append("dz.borough = :dropoff_borough")
        values["dropoff_borough"] = params.dropoff_borough
    if params.dropoff_zone_id:
        filters.append("t.dropoff_location_id = :dropoff_zone_id")
        values["dropoff_zone_id"] = params.dropoff_zone_id
    if params.payment_type:
        filters.append("t.payment_type_id = :payment_type")
        values["payment_type"] = params.payment_type
    if params.min_fare is not None:
        filters.append("t.total_amount >= :min_fare")
        values["min_fare"] = params.min_fare
    if params.max_fare is not None:
        filters.append("t.total_amount <= :max_fare")
        values["max_fare"] = params.max_fare
    if params.min_distance is not None:
        filters.append("t.trip_distance >= :min_distance")
        values["min_distance"] = params.min_distance
    if params.max_distance is not None:
        filters.append("t.trip_distance <= :max_distance")
        values["max_distance"] = params.max_distance
    if params.min_passengers is not None:
        filters.append("t.passenger_count >= :min_passengers")
        values["min_passengers"] = params.min_passengers
    if params.max_passengers is not None:
        filters.append("t.passenger_count <= :max_passengers")
        values["max_passengers"] = params.max_passengers
    if params.is_airport_trip is not None:
        filters.append("t.is_airport_trip = :is_airport_trip")
        values["is_airport_trip"] = params.is_airport_trip

    return filters, values


async def search_trips(session: AsyncSession, params: SearchParams) -> dict[str, object]:
    if params.sort not in SORT_FIELDS:
        raise ValueError("Unsupported sort value")

    filters, values = _build_filters(params)
    where_clause = f"WHERE {' AND '.join(filters)}" if filters else ""
    offset = (params.page - 1) * params.page_size
    values.update({"limit": params.page_size, "offset": offset})

    base_from = f"""
        FROM fact_taxi_trip t
        JOIN dim_taxi_zone pz ON pz.location_id = t.pickup_location_id
        JOIN dim_taxi_zone dz ON dz.location_id = t.dropoff_location_id
        LEFT JOIN dim_payment_type pay ON pay.id = t.payment_type_id
        {where_clause}
    """

    total_result = await session.execute(text(f"SELECT COUNT(*) {base_from}"), values)
    total = total_result.scalar_one()

    rows_result = await session.execute(
        text(
            f"""
            SELECT
                t.id,
                t.pickup_at,
                t.dropoff_at,
                pz.zone AS pickup_zone,
                pz.borough AS pickup_borough,
                dz.zone AS dropoff_zone,
                dz.borough AS dropoff_borough,
                t.passenger_count,
                t.trip_distance,
                t.trip_duration_seconds,
                t.total_amount,
                pay.name AS payment_type
            {base_from}
            ORDER BY {SORT_FIELDS[params.sort]}
            LIMIT :limit OFFSET :offset
            """
        ),
        values,
    )

    return {"items": rows_result.mappings().all(), "total": total}

