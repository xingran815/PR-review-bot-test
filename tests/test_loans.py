from datetime import date

import pytest

from shelf.loans import LOAN_DAYS, MAX_LOANS, Library, LoanError, MemberNotFound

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
    for isbn in isbns[:MAX_LOANS]:
        library.checkout(isbn, "m-001")
    with pytest.raises(LoanError):
        library.checkout(isbns[MAX_LOANS], "m-001")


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


def test_renew_extends_due_date(library: Library) -> None:
    loan = library.checkout(HOBBIT, "m-001", on=date(2026, 3, 2))
    renewed = library.renew(HOBBIT, "m-001", on=date(2026, 3, 10))
    assert renewed is loan
    assert loan.due_on == date(2026, 3, 30)
    assert loan.renewed


def test_cannot_renew_overdue(library: Library) -> None:
    library.checkout(HOBBIT, "m-001", on=date(2026, 3, 2))
    with pytest.raises(LoanError):
        library.renew(HOBBIT, "m-001", on=date(2026, 3, 20))


def test_cannot_renew_without_loan(library: Library) -> None:
    with pytest.raises(LoanError):
        library.renew(HOBBIT, "m-001")


def test_renew_picks_the_right_loan(library: Library) -> None:
    dune = library.checkout(DUNE, "m-001", on=date(2026, 3, 2))
    hobbit = library.checkout(HOBBIT, "m-001", on=date(2026, 3, 2))
    library.renew(HOBBIT, "m-001", on=date(2026, 3, 10))
    assert hobbit.due_on == date(2026, 3, 30)
    assert dune.due_on == date(2026, 3, 16)


def test_renew_only_once(library: Library) -> None:
    library.checkout(HOBBIT, "m-001", on=date(2026, 3, 2))
    library.renew(HOBBIT, "m-001", on=date(2026, 3, 10))
    with pytest.raises(LoanError):
        library.renew(HOBBIT, "m-001", on=date(2026, 3, 20))


def test_overdue(library: Library) -> None:
    loan = library.checkout(HOBBIT, "m-001", on=date(2026, 3, 2))
    assert library.overdue(on=loan.due_on) == []
    assert library.overdue(on=date(2026, 3, 17)) == [loan]
