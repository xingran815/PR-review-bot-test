from datetime import date
from pathlib import Path

from shelf import storage
from shelf.loans import Library
from shelf.models import Member


def test_round_trip(library: Library, tmp_path: Path) -> None:
    library.checkout("9780441013593", "m-001", on=date(2026, 3, 1))
    returned = library.checkout("9780547928227", "m-002", on=date(2026, 3, 1))
    library.return_book(returned.isbn, "m-002", on=date(2026, 3, 4))
    path = tmp_path / "library.json"

    storage.save(library, path)
    loaded = storage.load(path, today=library.today)

    assert loaded.catalog.all() == library.catalog.all()
    assert loaded.members() == library.members()
    assert loaded.loans() == library.loans()
    assert loaded.available_copies("9780547928227") == 1


def test_round_trip_keeps_loan_limit(library: Library, tmp_path: Path) -> None:
    library.add_member(Member("s-001", "Staff", max_loans=10))
    path = tmp_path / "library.json"
    storage.save(library, path)
    assert storage.load(path).member("s-001").max_loans == 10


def test_save_replaces_file(library: Library, tmp_path: Path) -> None:
    path = tmp_path / "library.json"
    path.write_text("old")
    storage.save(library, path)
    assert storage.load(path).members() == library.members()
    assert [p.name for p in tmp_path.iterdir()] == ["library.json"]
