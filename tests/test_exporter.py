from pathlib import Path

from shelf.catalog import Catalog
from shelf.exporter import export_csv


def test_export(catalog: Catalog, tmp_path: Path) -> None:
    path = tmp_path / "catalog.csv"
    assert export_csv(catalog, path) == 4
    lines = path.read_text(encoding="utf-8").splitlines()
    assert lines[0] == "isbn,title,author,copies"
    assert lines[1] == "9780441013593,Dune,Frank Herbert,2"
    assert len(lines) == 5
