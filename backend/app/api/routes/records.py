from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.db.session import get_session
from backend.app.queries.detail import get_trip_detail
from backend.app.schemas.records import TripDetail

router = APIRouter(tags=["records"])


@router.get("/records/{trip_id}", response_model=TripDetail)
async def record_detail(trip_id: int, session: AsyncSession = Depends(get_session)):
    row = await get_trip_detail(session, trip_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Trip not found")
    return row

