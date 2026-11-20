"""Save and load a library as a JSON file."""

import json
import os
import tempfile
from collections.abc import Callable
from dataclasses import asdict
from datetime import date
from pathlib import Path

from shelf.catalog import Catalog
from shelf.loans import Library
from shelf.models import DEFAULT_MAX_LOANS, Book, Loan, Member


def _to_json(value: object) -> object:
    if isinstance(value, date):
        return value.isoformat()
    return value


def _parse_date(value: str | None) -> date | None:
    return date.fromisoformat(value) if value else None


def save(library: Library, path: str | Path) -> None:
    """Write ``library`` to ``path``, replacing the old file atomically."""
    data = {
        "books": [asdict(book) for book in library.catalog.all()],
        "members": [asdict(member) for member in library.members()],
        "loans": [
            {key: _to_json(value) for key, value in asdict(loan).items()}
            for loan in library.loans()
        ],
    }
    path = Path(path)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(data, fh, indent=2)
        os.replace(tmp, path)
    except BaseException:
        os.unlink(tmp)
        raise


def load(path: str | Path, today: Callable[[], date] = date.today) -> Library:
    """Read a library written by :func:`save`."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    catalog = Catalog()
    for item in data["books"]:
        catalog.add(
            Book(
                isbn=item["isbn"],
                title=item["title"],
                author=item["author"],
                copies=item["copies"],
            )
        )
    library = Library(catalog, today=today)
    for item in data["members"]:
        library.add_member(
            Member(
                member_id=item["member_id"],
                name=item["name"],
                max_loans=item.get("max_loans", DEFAULT_MAX_LOANS),
            )
        )
    for item in data["loans"]:
        library.restore_loan(
            Loan(
                isbn=item["isbn"],
                member_id=item["member_id"],
                borrowed_on=date.fromisoformat(item["borrowed_on"]),
                due_on=date.fromisoformat(item["due_on"]),
                returned_on=_parse_date(item["returned_on"]),
            )
        )
    return library
