import pytest

from shelf.catalog import BookNotFound, Catalog
from shelf.models import Book


def test_add_and_get(catalog: Catalog) -> None:
    assert catalog.get("9780441013593").title == "Dune"
    assert "9780441013593" in catalog
    assert len(catalog) == 4


def test_duplicate_isbn_is_rejected(catalog: Catalog) -> None:
    with pytest.raises(ValueError):
        catalog.add(Book("9780441013593", "Dune (again)", "Frank Herbert"))


def test_book_needs_a_copy() -> None:
    with pytest.raises(ValueError):
        Catalog().add(Book("1", "Nothing", "Nobody", copies=0))


def test_unknown_isbn(catalog: Catalog) -> None:
    with pytest.raises(BookNotFound):
        catalog.get("0000000000")


def test_all_is_sorted_by_title(catalog: Catalog) -> None:
    titles = [book.title for book in catalog.all()]
    assert titles == sorted(titles, key=str.lower)


def test_search_trims_query(catalog: Catalog) -> None:
    assert [book.title for book in catalog.search("  dune ")] == ["Dune"]


def test_search_limit(catalog: Catalog) -> None:
    assert len(catalog.search("the", limit=2)) == 2
    with pytest.raises(ValueError):
        catalog.search("the", limit=0)


def test_search_matches_title_ignoring_case(catalog: Catalog) -> None:
    assert [book.title for book in catalog.search("hobbit")] == ["The Hobbit"]
    assert catalog.search("no such book") == []
