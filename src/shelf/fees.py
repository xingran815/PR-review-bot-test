"""Late fees for overdue loans, in cents."""

from datetime import date

from shelf.loans import Library
from shelf.models import Loan

FEE_PER_DAY_CENTS = 25
MAX_FEE_CENTS = 1000


def loan_fee(loan: Loan, on: date) -> int:
    """The late fee of ``loan`` in cents, as of ``on``."""
    end = on if loan.returned_on is None else min(loan.returned_on, on)
    days_late = (end - loan.due_on).days
    if days_late <= 0:
        return 0
    return min(days_late * FEE_PER_DAY_CENTS, MAX_FEE_CENTS)


def member_fees(library: Library, member_id: str, on: date) -> int:
    """The total late fees of one member in cents, as of ``on``."""
    total = sum(loan_fee(loan, on) for loan in library.loans(member_id))
    return min(total, MAX_FEE_CENTS)
