
"""Search endpoints for forum-service."""

from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.modules.search.schemas import SearchResponse
from app.modules.search.service import SearchContext
from app.modules.search.strategies import DateSearchStrategy, KeywordSearchStrategy, TagSearchStrategy
from app.shared.service_factory import build_search_service, enrich_posts

router = APIRouter(prefix='/search', tags=['Search'])


@router.get('', response_model=SearchResponse)
async def search_posts(
    q: str | None = Query(None),
    tag: str | None = Query(None),
    from_date: date | None = Query(None),
    to_date: date | None = Query(None),
    db: AsyncSession = Depends(get_db),
):
    """Run the appropriate search strategy based on the query parameters."""
    service = build_search_service()

    if tag:
        context = SearchContext(TagSearchStrategy(tag))
    elif from_date or to_date:
        context = SearchContext(DateSearchStrategy(from_date, to_date))
    else:
        context = SearchContext(KeywordSearchStrategy(q or ''))

    posts = await service.run(context, db)
    enriched_items = await enrich_posts(posts, db)
    return SearchResponse(items=enriched_items)
