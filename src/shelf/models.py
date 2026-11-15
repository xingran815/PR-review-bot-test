"""Plain data types shared by the catalog, lending and storage modules."""

from dataclasses import dataclass
from datetime import date

DEFAULT_MAX_LOANS = 3


@dataclass
class Book:
    isbn: str
    title: str
    author: str
    copies: int = 1


@dataclass
class Member:
    member_id: str
    name: str
    max_loans: int = DEFAULT_MAX_LOANS


@dataclass
class Loan:
    isbn: str
    member_id: str
    borrowed_on: date
    due_on: date
    returned_on: date | None = None

    @property
    def is_open(self) -> bool:
        return self.returned_on is None
