import asyncio

from shelf.catalog import Catalog
from shelf.enrich import fill_missing_authors
from shelf.models import Book


def test_fill_missing_authors() -> None:
    catalog = Catalog()
    catalog.add(Book("1", "Known", "Someone"))
    catalog.add(Book("2", "Two authors", ""))
    catalog.add(Book("3", "Unknown to the service", ""))
    answers = {"2": {"authors": ["A. Writer", "B. Writer"]}, "3": {}}
    asked = []

    async def fake_fetch(isbn: str) -> dict:
        asked.append(isbn)
        return answers[isbn]

    filled = asyncio.run(fill_missing_authors(catalog, fetch=fake_fetch, rate=1000))
    assert filled == 1
    assert catalog.get("2").author == "A. Writer, B. Writer"
    assert catalog.get("3").author == ""
    assert sorted(asked) == ["2", "3"]
