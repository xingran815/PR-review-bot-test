"""Days the library is closed, and due dates that respect them."""

from datetime import date, timedelta

CLOSED_DAYS = frozenset(
    {
        date(2026, 12, 24),
        date(2026, 12, 25),
        date(2026, 12, 26),
        date(2026, 12, 31),
        date(2027, 1, 1),
    }
)


def next_open_day(day: date) -> date:
    """``day`` itself if the library is open then, otherwise the next open day."""
    while day in CLOSED_DAYS:
        day += timedelta(days=1)
    return day
