from pathlib import Path

import pytest

from shelf.catalog import Catalog
from shelf.importer import import_csv


def write(tmp_path: Path, text: str) -> Path:
    path = tmp_path / "stock.csv"
    path.write_text(text, encoding="utf-8")
    return path


def test_import_new_and_existing(catalog: Catalog, tmp_path: Path) -> None:
    path = write(
        tmp_path,
        "isbn,title,author,copies\n"
        "9780441013593,Dune,Frank Herbert,3\n"
        "9780156012195,The Little Prince,Antoine de Saint-Exupery,\n"
        ",No ISBN,Someone,1\n",
    )
    assert import_csv(catalog, path) == 2
    assert catalog.get("9780441013593").copies == 5
    prince = catalog.get("9780156012195")
    assert (prince.title, prince.copies) == ("The Little Prince", 1)


def test_missing_isbn_column(catalog: Catalog, tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="isbn"):
        import_csv(catalog, write(tmp_path, "title,author\nDune,Frank Herbert\n"))


def test_bad_copies_changes_nothing(catalog: Catalog, tmp_path: Path) -> None:
    path = write(
        tmp_path,
        "isbn,title,author,copies\n"
        "9780156012195,The Little Prince,Antoine de Saint-Exupery,1\n"
        "9780441013593,Dune,Frank Herbert,two\n",
    )
    with pytest.raises(ValueError, match="line 3"):
        import_csv(catalog, path)
    assert "9780156012195" not in catalog
    assert catalog.get("9780441013593").copies == 2
