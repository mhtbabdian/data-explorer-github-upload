from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.db.session import get_session
from backend.app.queries.search import search_trips
from backend.app.schemas.search import SearchParams, SearchResponse

router = APIRouter(tags=["search"])


@router.get("/search", response_model=SearchResponse)
async def search(
    params: Annotated[SearchParams, Query()],
    session: AsyncSession = Depends(get_session),
):
    try:
        result = await search_trips(session, params)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return {
        "items": result["items"],
        "page": params.page,
        "page_size": params.page_size,
        "total": result["total"],
    }
