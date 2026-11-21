"""Fill in missing book details from the metadata service."""

import asyncio
import json
import urllib.error
import urllib.request
from collections.abc import Awaitable, Callable

from shelf.catalog import Catalog
from shelf.models import Book

METADATA_URL = "https://metadata.shelf.example/isbn/{isbn}.json"

Fetch = Callable[[str], Awaitable[dict]]


def _get_json(url: str) -> dict:
    try:
        with urllib.request.urlopen(url, timeout=10) as response:
            return json.load(response)
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return {}
        raise


async def fetch_metadata(isbn: str) -> dict:
    """Metadata for one ISBN; an empty dict if the service doesn't know it."""
    return await asyncio.to_thread(_get_json, METADATA_URL.format(isbn=isbn))


class RateLimiter:
    """Spaces out the starts of requests to at most ``rate`` per second."""

    def __init__(self, rate: float) -> None:
        self._interval = 1 / rate
        self._next = 0.0
        self._lock = asyncio.Lock()

    async def wait(self) -> None:
        async with self._lock:
            loop = asyncio.get_running_loop()
            delay = self._next - loop.time()
            if delay > 0:
                await asyncio.sleep(delay)
            self._next = max(loop.time(), self._next) + self._interval


async def fill_missing_authors(
    catalog: Catalog, fetch: Fetch = fetch_metadata, rate: float = 5.0
) -> int:
    """Look up every book without an author; returns how many were filled in.

    Lookups run concurrently, at most ``rate`` requests per second.
    """
    books = [book for book in catalog.all() if not book.author]
    limiter = RateLimiter(rate)

    async def lookup(book: Book) -> bool:
        await limiter.wait()
        data = await fetch(book.isbn)
        authors = data.get("authors") or []
        if not authors:
            return False
        book.author = ", ".join(authors)
        return True

    results = await asyncio.gather(*(lookup(book) for book in books))
    return sum(results)
