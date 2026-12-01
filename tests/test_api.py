import json
from datetime import date
from typing import Any

from shelf import __version__
from shelf.api import make_app
from shelf.loans import Library


def call(library: Library, path: str, query: str = "", method: str = "GET"):
    captured: dict[str, Any] = {}

    def start_response(status: str, headers: list) -> None:
        captured["status"] = status
        captured["headers"] = dict(headers)

    environ = {"REQUEST_METHOD": method, "PATH_INFO": path, "QUERY_STRING": query}
    body = b"".join(make_app(library)(environ, start_response))
    return captured["status"], json.loads(body)


def test_health_and_version(library: Library) -> None:
    assert call(library, "/health") == ("200 OK", {"status": "ok"})
    assert call(library, "/version") == ("200 OK", {"version": __version__})


def test_list_books(library: Library) -> None:
    status, body = call(library, "/books")
    assert status == "200 OK"
    assert [book["title"] for book in body][:2] == ["Dune", "The Hobbit"]
    assert body[0]["available"] == 2


def test_search_books(library: Library) -> None:
    status, body = call(library, "/books", "q=kings")
    assert status == "200 OK"
    assert [book["isbn"] for book in body] == ["9780765326355"]


def test_book_details(library: Library) -> None:
    library.checkout("9780441013593", "m-001", on=date(2026, 3, 2))
    assert call(library, "/books/9780441013593") == (
        "200 OK",
        {
            "isbn": "9780441013593",
            "title": "Dune",
            "author": "Frank Herbert",
            "copies": 2,
            "available": 1,
        },
    )


def test_book_details_unknown_isbn(library: Library) -> None:
    assert call(library, "/books/0000000000") == (
        "404 Not Found",
        {"error": "not found"},
    )


def test_member_loans(library: Library) -> None:
    library.checkout("9780547928227", "m-001", on=date(2026, 3, 2))
    status, body = call(library, "/members/m-001/loans")
    assert status == "200 OK"
    assert body == [
        {
            "isbn": "9780547928227",
            "title": "The Hobbit",
            "borrowed_on": "2026-03-02",
            "due_on": "2026-03-16",
            "returned_on": None,
        }
    ]


def test_unknown_member_and_path(library: Library) -> None:
    assert call(library, "/members/m-999/loans")[0] == "404 Not Found"
    assert call(library, "/nothing")[0] == "404 Not Found"


def test_only_get(library: Library) -> None:
    assert call(library, "/books", method="POST")[0] == "405 Method Not Allowed"
