from datetime import date

from shelf.fees import MAX_FEE_CENTS, loan_fee, member_fees
from shelf.loans import Library

HOBBIT = "9780547928227"


def test_no_fee_until_due(library: Library) -> None:
    loan = library.checkout(HOBBIT, "m-001", on=date(2026, 3, 2))
    assert loan_fee(loan, loan.due_on) == 0


def test_fee_per_day(library: Library) -> None:
    loan = library.checkout(HOBBIT, "m-001", on=date(2026, 3, 2))
    assert loan_fee(loan, date(2026, 3, 19)) == 75


def test_fee_is_capped(library: Library) -> None:
    loan = library.checkout(HOBBIT, "m-001", on=date(2026, 1, 1))
    assert loan_fee(loan, date(2026, 6, 1)) == MAX_FEE_CENTS


def test_member_fees(library: Library) -> None:
    library.checkout(HOBBIT, "m-001", on=date(2026, 3, 2))
    assert member_fees(library, "m-001", date(2026, 3, 18)) == 50
    assert member_fees(library, "m-002", date(2026, 3, 18)) == 0


def test_returned_loan_stops_accruing(library: Library) -> None:
    library.checkout(HOBBIT, "m-001", on=date(2026, 3, 2))
    loan = library.return_book(HOBBIT, "m-001", on=date(2026, 3, 18))
    assert loan_fee(loan, date(2026, 4, 30)) == 50


def test_returned_on_time_is_free(library: Library) -> None:
    library.checkout(HOBBIT, "m-001", on=date(2026, 3, 2))
    loan = library.return_book(HOBBIT, "m-001", on=date(2026, 3, 10))
    assert loan_fee(loan, date(2026, 4, 30)) == 0


def test_cap_is_per_loan(library: Library) -> None:
    library.checkout(HOBBIT, "m-001", on=date(2026, 1, 1))
    library.checkout("9780441013593", "m-001", on=date(2026, 1, 1))
    assert member_fees(library, "m-001", date(2026, 6, 1)) == 2 * MAX_FEE_CENTS
