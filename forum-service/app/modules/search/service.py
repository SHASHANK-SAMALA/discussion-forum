
"""Search service orchestration for forum-service.

The service selects a search strategy, runs it against the repository, and
returns the matching posts to the router layer.
"""

from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.posts.models import Post
from app.modules.search.repository import SearchRepository
from app.modules.search.strategies import SearchStrategy


class SearchContext:
    """Run a search strategy against the repository.

The context object keeps the strategy pattern explicit while hiding the call
signature from the router layer.
"""

    def __init__(self, strategy: SearchStrategy):
        """Store the active search strategy."""
        self.strategy = strategy

    async def execute(self, repository: SearchRepository, db: AsyncSession) -> list[Post]:
        """Execute the active strategy against the repository."""
        return await self.strategy.search(repository, db)


class SearchService:
    """Expose search execution for the configured repository.

The service is intentionally thin because the interesting behavior lives in
the strategy implementations.
"""

    def __init__(self, repository: SearchRepository):
        """Store the repository used for all search strategies."""
        self.repository = repository

    async def run(self, context: SearchContext, db: AsyncSession) -> list[Post]:
        """Run the supplied search context and return the matching posts."""
        return await context.execute(self.repository, db)
