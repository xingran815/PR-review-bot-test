import asyncio
import time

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


def test_lookups_overlap_and_respect_rate() -> None:
    catalog = Catalog()
    for n in range(5):
        catalog.add(Book(str(n), f"Book {n}", ""))

    async def slow_fetch(isbn: str) -> dict:
        await asyncio.sleep(0.3)
        return {"authors": ["X"]}

    async def main() -> tuple[int, float]:
        ticks = 0

        async def ticker() -> None:
            nonlocal ticks
            while True:
                await asyncio.sleep(0.01)
                ticks += 1

        task = asyncio.create_task(ticker())
        start = time.perf_counter()
        filled = await fill_missing_authors(catalog, fetch=slow_fetch, rate=20)
        elapsed = time.perf_counter() - start
        task.cancel()
        return filled, elapsed if ticks > 10 else -1.0

    filled, elapsed = asyncio.run(main())
    assert filled == 5
    # 5 starts at 20/s take >= 0.2 s; overlapping fetches finish well before 1 s.
    assert 0.2 <= elapsed < 1.0
