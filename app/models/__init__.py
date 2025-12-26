"""SQLModel table definitions."""

from app.models.user import User
from app.models.id_allocation import IDAllocation

__all__ = [
    "User",
    "IDAllocation",
]