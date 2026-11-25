"""Lending: members, loans and availability."""

from collections.abc import Callable
from datetime import date, timedelta

from shelf.catalog import Catalog
from shelf.models import Loan, Member

LOAN_DAYS = 14
MAX_LOANS = 3


class LoanError(Exception):
    """A loan operation is not allowed."""


class MemberNotFound(KeyError):
    """Raised when a member ID is unknown."""


class Library:
    def __init__(
        self, catalog: Catalog, today: Callable[[], date] = date.today
    ) -> None:
        self.catalog = catalog
        self.today = today
        self._members: dict[str, Member] = {}
        self._loans: list[Loan] = []

    def add_member(self, member: Member) -> None:
        if member.member_id in self._members:
            raise ValueError(f"duplicate member {member.member_id}")
        self._members[member.member_id] = member

    def member(self, member_id: str) -> Member:
        try:
            return self._members[member_id]
        except KeyError:
            raise MemberNotFound(member_id) from None

    def members(self) -> list[Member]:
        return sorted(self._members.values(), key=lambda member: member.member_id)

    def loans(self, member_id: str | None = None) -> list[Loan]:
        """All loans, open and returned, in the order they were made."""
        return [
            loan
            for loan in self._loans
            if member_id is None or loan.member_id == member_id
        ]

    def open_loans(self, member_id: str | None = None) -> list[Loan]:
        return [loan for loan in self.loans(member_id) if loan.is_open]

    def available_copies(self, isbn: str) -> int:
        book = self.catalog.get(isbn)
        on_loan = sum(1 for loan in self.open_loans() if loan.isbn == isbn)
        return book.copies - on_loan

    def checkout(self, isbn: str, member_id: str, on: date | None = None) -> Loan:
        on = on or self.today()
        self.member(member_id)
        if self.available_copies(isbn) < 1:
            raise LoanError(f"no copies of {isbn} are available")
        if len(self.open_loans(member_id)) >= MAX_LOANS:
            raise LoanError(f"member {member_id} already has {MAX_LOANS} books")
        loan = Loan(
            isbn=isbn,
            member_id=member_id,
            borrowed_on=on,
            due_on=on + timedelta(days=LOAN_DAYS),
        )
        self._loans.append(loan)
        return loan

    def return_book(self, isbn: str, member_id: str, on: date | None = None) -> Loan:
        on = on or self.today()
        for loan in self.open_loans(member_id):
            if loan.isbn == isbn:
                loan.returned_on = on
                return loan
        raise LoanError(f"member {member_id} has no open loan for {isbn}")

    def renew(self, isbn: str, member_id: str, on: date | None = None) -> Loan:
        """Extend the member's open loan of ``isbn`` by LOAN_DAYS from its due date."""
        on = on or self.today()
        for loan in self.open_loans(member_id):
            if loan.isbn == isbn:
                break
        else:
            raise LoanError(f"member {member_id} has no open loan for {isbn}")
        if loan.due_on < on:
            raise LoanError("overdue loans cannot be renewed")
        if loan.renewed:
            raise LoanError("a loan can only be renewed once")
        loan.due_on += timedelta(days=LOAN_DAYS)
        loan.renewed = True
        return loan

    def overdue(self, on: date | None = None) -> list[Loan]:
        """Open loans whose due date has passed."""
        on = on or self.today()
        return [loan for loan in self.open_loans() if loan.due_on < on]

    def restore_loan(self, loan: Loan) -> None:
        """Add a loan read back from storage, without availability checks."""
        self._loans.append(loan)
