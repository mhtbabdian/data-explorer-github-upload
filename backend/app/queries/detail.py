from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession


async def get_trip_detail(session: AsyncSession, trip_id: int):
    result = await session.execute(
        text(
            """
            SELECT
                t.id,
                t.import_batch_id,
                t.pickup_at,
                t.dropoff_at,
                pz.borough AS pickup_borough,
                pz.zone AS pickup_zone,
                dz.borough AS dropoff_borough,
                dz.zone AS dropoff_zone,
                t.passenger_count,
                t.trip_distance,
                t.trip_duration_seconds,
                t.average_speed_mph,
                t.fare_amount,
                t.extra,
                t.mta_tax,
                t.tip_amount,
                t.tolls_amount,
                t.improvement_surcharge,
                t.congestion_surcharge,
                t.airport_fee,
                t.total_amount,
                pay.name AS payment_type,
                rate.name AS rate_code,
                vendor.name AS vendor,
                t.is_airport_trip,
                t.is_suspicious
            FROM fact_taxi_trip t
            JOIN dim_taxi_zone pz ON pz.location_id = t.pickup_location_id
            JOIN dim_taxi_zone dz ON dz.location_id = t.dropoff_location_id
            LEFT JOIN dim_payment_type pay ON pay.id = t.payment_type_id
            LEFT JOIN dim_rate_code rate ON rate.id = t.rate_code_id
            LEFT JOIN dim_vendor vendor ON vendor.id = t.vendor_id
            WHERE t.id = :trip_id
            """
        ),
        {"trip_id": trip_id},
    )
    return result.mappings().one_or_none()

