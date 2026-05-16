from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.db.session import get_session
from backend.app.queries.statistics import get_daily_trends, get_summary, get_top_zones
from backend.app.schemas.statistics import DailyTrend, SummaryStats, ZoneStat

router = APIRouter(prefix="/statistics", tags=["statistics"])


@router.get("/summary", response_model=SummaryStats)
async def summary(session: AsyncSession = Depends(get_session)):
    return await get_summary(session)


@router.get("/top-zones", response_model=list[ZoneStat])
async def top_zones(
    zone_type: str = Query(default="pickup", pattern="^(pickup|dropoff)$"),
    limit: int = Query(default=10, ge=1, le=50),
    session: AsyncSession = Depends(get_session),
):
    return await get_top_zones(session, zone_type=zone_type, limit=limit)


@router.get("/daily-trends", response_model=list[DailyTrend])
async def daily_trends(session: AsyncSession = Depends(get_session)):
    return await get_daily_trends(session)

