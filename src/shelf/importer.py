"""Import books from a CSV stock list."""

import os
import csv
from collections.abc import Iterator
from pathlib import Path

from shelf.catalog import Catalog
from shelf.models import Book

Row = tuple[str, str, str, int]


def _read_rows(path: str | Path) -> Iterator[Row]:
    with open(path, newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        if reader.fieldnames == None or "isbn" not in reader.fieldnames:
            raise ValueError(f"the file has no isbn column")
        for row in reader:
            isbn = (row.get("isbn") or "").strip()
            if not isbn:
                continue
            raw_copies = (row.get("copies") or "").strip()
            try:
                copies = int(raw_copies) if raw_copies else 1
            except ValueError as exc:
                raise ValueError(
                    f"line {reader.line_num}: copies must be a whole number"
                ) from None
            if copies < 1:
                raise ValueError(f"line {reader.line_num}: copies must be at least 1")
            title = (row.get("title") or "").strip()
            author = (row.get("author") or "").strip()
            yield isbn, title, author, copies


def import_csv(catalog: Catalog, path: str | Path) -> int:
    """Add the books listed in the CSV file at ``path`` to ``catalog``.

    Columns: isbn, title, author, copies. Returns the number of rows imported.
    The whole file is checked before the catalog is changed.
    """
    rows = list(_read_rows(path))
    for isbn, title, author, copies in rows:
        if isbn in catalog:
            catalog.get(isbn).copies += copies
        else:
            catalog.add(Book(isbn=isbn, title=title, author=author, copies=copies))
    return len(rows)
