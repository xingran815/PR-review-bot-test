from datetime import date

from shelf.closures import next_open_day
from shelf.loans import Library


def test_open_day_is_kept() -> None:
    assert next_open_day(date(2026, 12, 23)) == date(2026, 12, 23)


def test_closed_days_move_to_next_open_day() -> None:
    assert next_open_day(date(2026, 12, 24)) == date(2026, 12, 27)


def test_checkout_skips_closed_days(library: Library) -> None:
    loan = library.checkout("9780547928227", "m-001", on=date(2026, 12, 11))
    assert loan.due_on == date(2026, 12, 27)


def test_closed_day_at_month_end() -> None:
    assert next_open_day(date(2026, 12, 31)) == date(2027, 1, 2)
