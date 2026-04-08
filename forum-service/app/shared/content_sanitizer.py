
"""Content sanitization helpers for user-generated forum text."""

"""Sanitization helpers for forum user content."""

import bleach


def sanitize_user_content(value: str) -> str:
    """Strip unsafe markup from user-generated content."""
    cleaned = bleach.clean(value or "", tags=[], attributes={}, strip=True)
    return cleaned.strip()
