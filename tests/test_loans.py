from datetime import date

import pytest

from shelf.loans import LOAN_DAYS, Library, LoanError, MemberNotFound
from shelf.models import DEFAULT_MAX_LOANS, Book, Member

DUNE = "9780441013593"
HOBBIT = "9780547928227"


def test_checkout_sets_due_date(library: Library) -> None:
    loan = library.checkout(HOBBIT, "m-001", on=date(2026, 3, 2))
    assert loan.due_on == date(2026, 3, 2 + LOAN_DAYS)
    assert loan.is_open
    assert library.available_copies(HOBBIT) == 0


def test_checkout_uses_clock(library: Library) -> None:
    loan = library.checkout(HOBBIT, "m-001")
    assert loan.borrowed_on == library.today()


def test_no_copies_left(library: Library) -> None:
    library.checkout(HOBBIT, "m-001")
    with pytest.raises(LoanError):
        library.checkout(HOBBIT, "m-002")


def test_two_copies(library: Library) -> None:
    library.checkout(DUNE, "m-001")
    library.checkout(DUNE, "m-002")
    assert library.available_copies(DUNE) == 0


def test_unknown_member(library: Library) -> None:
    with pytest.raises(MemberNotFound):
        library.checkout(DUNE, "m-999")


def test_loan_limit(library: Library) -> None:
    isbns = [book.isbn for book in library.catalog.all()]
    for isbn in isbns[:DEFAULT_MAX_LOANS]:
        library.checkout(isbn, "m-001")
    with pytest.raises(LoanError):
        library.checkout(isbns[DEFAULT_MAX_LOANS], "m-001")


def test_staff_loan_limit(library: Library) -> None:
    library.add_member(Member("s-001", "Staff", max_loans=10))
    for n in range(10):
        isbn = f"97800000000{n:02d}"
        library.catalog.add(Book(isbn, f"Staff copy {n}", "Various"))
        library.checkout(isbn, "s-001")
    assert len(library.open_loans("s-001")) == 10
    library.catalog.add(Book("9780000000099", "One too many", "Various"))
    with pytest.raises(LoanError):
        library.checkout("9780000000099", "s-001")


def test_return_frees_the_copy(library: Library) -> None:
    library.checkout(HOBBIT, "m-001")
    loan = library.return_book(HOBBIT, "m-001", on=date(2026, 3, 5))
    assert loan.returned_on == date(2026, 3, 5)
    assert library.available_copies(HOBBIT) == 1
    assert library.open_loans("m-001") == []
    assert library.loans("m-001") == [loan]


def test_return_without_loan(library: Library) -> None:
    with pytest.raises(LoanError):
        library.return_book(HOBBIT, "m-001")


def test_overdue(library: Library) -> None:
    loan = library.checkout(HOBBIT, "m-001", on=date(2026, 3, 2))
    assert library.overdue(on=loan.due_on) == []
    assert library.overdue(on=date(2026, 3, 17)) == [loan]
