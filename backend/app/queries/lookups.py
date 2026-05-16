from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession


async def get_zones(session: AsyncSession):
    result = await session.execute(
        text(
            """
            SELECT location_id, borough, zone, service_zone
            FROM dim_taxi_zone
            ORDER BY borough, zone
            """
        )
    )
    return result.mappings().all()


async def get_payment_types(session: AsyncSession):
    result = await session.execute(
        text(
            """
            SELECT id, name
            FROM dim_payment_type
            ORDER BY id
            """
        )
    )
    return result.mappings().all()

