"""The book catalog: what the library owns."""

from shelf.models import Book


class BookNotFound(KeyError):
    """Raised when an ISBN is not in the catalog."""


class Catalog:
    def __init__(self) -> None:
        self._books: dict[str, Book] = {}

    def __contains__(self, isbn: object) -> bool:
        return isbn in self._books

    def __len__(self) -> int:
        return len(self._books)

    def add(self, book: Book) -> None:
        if book.isbn in self._books:
            raise ValueError(f"duplicate ISBN {book.isbn}")
        if book.copies < 1:
            raise ValueError("a book needs at least one copy")
        self._books[book.isbn] = book

    def get(self, isbn: str) -> Book:
        try:
            return self._books[isbn]
        except KeyError:
            raise BookNotFound(isbn) from None

    def all(self) -> list[Book]:
        """All books, sorted by title (case-insensitive)."""
        return sorted(self._books.values(), key=lambda book: book.title.lower())

    def search(self, text: str, limit: int | None = None) -> list[Book]:
        """Books whose title or author contains ``text``, ignoring case."""
        if limit is not None and limit < 1:
            raise ValueError("limit must be at least 1")
        needle = text.strip().lower()
        matches = [book for book in self.all() if needle in book.title.lower()]
        return matches if limit is None else matches[:limit]
