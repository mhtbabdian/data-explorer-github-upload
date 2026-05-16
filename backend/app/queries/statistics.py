from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession


async def get_summary(session: AsyncSession):
    result = await session.execute(
        text(
            """
            SELECT
                COUNT(*) AS total_trips,
                AVG(total_amount) AS average_fare,
                AVG(trip_distance) AS average_distance,
                AVG(trip_duration_seconds) AS average_duration_seconds,
                MIN(pickup_date) AS first_pickup_date,
                MAX(pickup_date) AS last_pickup_date
            FROM fact_taxi_trip
            """
        )
    )
    return result.mappings().one()


async def get_top_zones(session: AsyncSession, zone_type: str = "pickup", limit: int = 10):
    if zone_type == "dropoff":
        location_column = "t.dropoff_location_id"
    else:
        location_column = "t.pickup_location_id"

    result = await session.execute(
        text(
            f"""
            SELECT z.borough, z.zone, COUNT(*) AS trip_count
            FROM fact_taxi_trip t
            JOIN dim_taxi_zone z ON z.location_id = {location_column}
            GROUP BY z.borough, z.zone
            ORDER BY trip_count DESC
            LIMIT :limit
            """
        ),
        {"limit": limit},
    )
    return result.mappings().all()


async def get_daily_trends(session: AsyncSession):
    result = await session.execute(
        text(
            """
            SELECT pickup_date, COUNT(*) AS trip_count
            FROM fact_taxi_trip
            GROUP BY pickup_date
            ORDER BY pickup_date
            """
        )
    )
    return result.mappings().all()

