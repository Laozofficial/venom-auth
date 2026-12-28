"""The time, as stored dates have it: the app's timezone, without a zone, the way VenomORM writes them."""

from __future__ import annotations

from datetime import datetime
from typing import Any

DATE = "%Y-%m-%d %H:%M:%S"


def currentTime() -> datetime:
    """Now, by the clock VenomORM uses for timestamps. Without VenomORM, the machine's."""
    try:
        from venomorm.casts import now
    except ImportError:
        return datetime.now()
    return now()


def storedTime(value: Any) -> datetime:
    """A date to compare with currentTime(): one read from a table, or one with a timezone of its own."""
    if not isinstance(value, datetime):
        value = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    if value.tzinfo is None:
        return value
    try:
        from venomorm.casts import inAppZone
    except ImportError:
        return value.astimezone().replace(tzinfo=None)
    return inAppZone(value).replace(tzinfo=None)
