from datetime import date

from shelf.loans import Library
from shelf.notices import overdue_notices, render_notice


def test_notice_for_overdue_loan(library: Library) -> None:
    library.checkout("9780547928227", "m-001", on=date(2026, 3, 2))
    library.checkout("9780441013593", "m-002", on=date(2026, 3, 10))
    [notice] = overdue_notices(library, date(2026, 3, 19))
    assert notice.member.member_id == "m-001"
    assert [(i.title, i.days_overdue) for i in notice.items] == [("The Hobbit", 3)]


def test_notices_sorted_by_name(library: Library) -> None:
    library.checkout("9780547928227", "m-002", on=date(2026, 3, 1))
    library.checkout("9780441013593", "m-001", on=date(2026, 3, 1))
    notices = overdue_notices(library, date(2026, 3, 20))
    assert [n.member.name for n in notices] == ["Ada Lovelace", "Grace Hopper"]


def test_render_notice(library: Library) -> None:
    library.checkout("9780547928227", "m-001", on=date(2026, 3, 2))
    [notice] = overdue_notices(library, date(2026, 3, 17))
    text = render_notice(notice, signature="The Desk")
    assert text.startswith("Dear Ada Lovelace,\n")
    assert "- The Hobbit (1 day)\n" in text
    assert text.endswith("The Desk\n")


def test_one_notice_lists_every_book(library: Library) -> None:
    library.checkout("9780547928227", "m-001", on=date(2026, 3, 1))
    library.checkout("9780441013593", "m-001", on=date(2026, 3, 1))
    [notice] = overdue_notices(library, date(2026, 3, 20))
    assert sorted(i.title for i in notice.items) == ["Dune", "The Hobbit"]


def test_due_today_is_not_overdue(library: Library) -> None:
    loan = library.checkout("9780547928227", "m-001", on=date(2026, 3, 2))
    assert overdue_notices(library, loan.due_on) == []
