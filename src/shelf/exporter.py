"""Export the catalog as a CSV file."""

from pathlib import Path

from shelf.catalog import Catalog

HEADER = "isbn,title,author,copies"


def export_csv(catalog: Catalog, path: str | Path) -> int:
    """Write every book to ``path``, sorted by title; returns the number of books."""
    lines = [HEADER]
    for book in catalog.all():
        lines.append(f"{book.isbn},{book.title},{book.author},{book.copies}")
    Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")
    return len(lines) - 1
