from datetime import date

import pytest

from shelf.catalog import Catalog
from shelf.loans import Library
from shelf.models import Book, Member

TODAY = date(2026, 3, 2)


@pytest.fixture
def catalog() -> Catalog:
    catalog = Catalog()
    catalog.add(Book("9780441013593", "Dune", "Frank Herbert", copies=2))
    catalog.add(Book("9780547928227", "The Hobbit", "J. R. R. Tolkien"))
    catalog.add(Book("9780441478125", "The Left Hand of Darkness", "Ursula K. Le Guin"))
    catalog.add(Book("9780765326355", "The Way of Kings", "Brandon Sanderson"))
    return catalog


@pytest.fixture
def library(catalog: Catalog) -> Library:
    library = Library(catalog, today=lambda: TODAY)
    library.add_member(Member("m-001", "Ada Lovelace"))
    library.add_member(Member("m-002", "Grace Hopper"))
    return library
