
"""Role-related response schema."""

from pydantic import BaseModel


class RoleResponse(BaseModel):
    """Simple response wrapper for a role value."""

    role: str
