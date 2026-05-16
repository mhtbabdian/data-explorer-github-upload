from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.db.session import get_session
from backend.app.queries.lookups import get_payment_types, get_zones

router = APIRouter(prefix="/lookups", tags=["lookups"])


@router.get("/zones")
async def zones(session: AsyncSession = Depends(get_session)):
    return await get_zones(session)


@router.get("/payment-types")
async def payment_types(session: AsyncSession = Depends(get_session)):
    return await get_payment_types(session)

