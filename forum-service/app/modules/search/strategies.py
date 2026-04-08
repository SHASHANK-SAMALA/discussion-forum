
"""Search strategy implementations for forum-service.

Each strategy encapsulates one way of filtering or ordering posts so the
search service can switch behavior without branching on request details.
"""

from abc import ABC, abstractmethod
from datetime import date

from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.posts.models import Post
from app.modules.search.repository import SearchRepository


class SearchStrategy(ABC):
    """Define the interface all search strategies must implement."""

    @abstractmethod
    async def search(self, repository: SearchRepository, db: AsyncSession) -> list[Post]:
        """Return the posts that match the strategy-specific search rule."""
        raise NotImplementedError


class KeywordSearchStrategy(SearchStrategy):
    """Search posts by keyword across titles and content."""

    def __init__(self, query: str):
        """Store the keyword text used for the search."""
        self.query = query

    async def search(self, repository: SearchRepository, db: AsyncSession) -> list[Post]:
        """Run the keyword search against the repository."""
        return await repository.search_by_keyword(self.query, db)


class TagSearchStrategy(SearchStrategy):
    """Search posts by a single tag name."""

    def __init__(self, tag: str):
        """Store the tag name used for the search."""
        self.tag = tag

    async def search(self, repository: SearchRepository, db: AsyncSession) -> list[Post]:
        """Run the tag search against the repository."""
        return await repository.search_by_tag(self.tag, db)


class DateSearchStrategy(SearchStrategy):
    """Search posts within an optional date range."""

    def __init__(self, from_date: date | None, to_date: date | None):
        """Store the lower and upper date bounds used for the search."""
        self.from_date = from_date
        self.to_date = to_date

    async def search(self, repository: SearchRepository, db: AsyncSession) -> list[Post]:
        """Run the date-range search against the repository."""
        return await repository.search_by_date(self.from_date, self.to_date, db)
