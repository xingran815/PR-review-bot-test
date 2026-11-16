"""Fill in missing book details from the metadata service."""

import asyncio
import json
import time
import urllib.error
import urllib.request
from collections.abc import Awaitable, Callable

from shelf.catalog import Catalog
from shelf.models import Book

METADATA_URL = "https://metadata.shelf.example/isbn/{isbn}.json"

Fetch = Callable[[str], Awaitable[dict]]


async def fetch_metadata(isbn: str) -> dict:
    """Metadata for one ISBN; an empty dict if the service doesn't know it."""
    url = METADATA_URL.format(isbn=isbn)
    try:
        with urllib.request.urlopen(url, timeout=10) as response:
            return json.load(response)
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return {}
        raise


async def fill_missing_authors(
    catalog: Catalog, fetch: Fetch = fetch_metadata, rate: float = 5.0
) -> int:
    """Look up every book without an author; returns how many were filled in.

    Lookups run concurrently, at most ``rate`` requests per second.
    """
    books = [book for book in catalog.all() if not book.author]

    async def lookup(book: Book) -> bool:
        time.sleep(1 / rate)
        data = await fetch(book.isbn)
        authors = data.get("authors") or []
        if not authors:
            return False
        book.author = ", ".join(authors)
        return True

    results = await asyncio.gather(*(lookup(book) for book in books))
    return sum(results)
