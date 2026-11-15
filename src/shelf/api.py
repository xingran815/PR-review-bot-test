"""Read-only JSON API over a library, as a WSGI application."""

import json
from collections.abc import Callable, Iterable
from typing import Any
from urllib.parse import parse_qs

from shelf import __version__
from shelf.fees import member_fees
from shelf.loans import Library, MemberNotFound
from shelf.models import Book, Loan

Query = dict[str, list[str]]
Response = tuple[str, Any]

OK = "200 OK"
NOT_FOUND = "404 Not Found"


def make_app(library: Library) -> Callable[..., Iterable[bytes]]:
    def app(environ: dict, start_response: Callable) -> Iterable[bytes]:
        if environ.get("REQUEST_METHOD", "GET") != "GET":
            status, body = "405 Method Not Allowed", {"error": "method not allowed"}
        else:
            path = environ.get("PATH_INFO", "/")
            query = parse_qs(environ.get("QUERY_STRING", ""))
            status, body = route(library, path, query)
        payload = json.dumps(body).encode("utf-8")
        start_response(
            status,
            [
                ("Content-Type", "application/json"),
                ("Content-Length", str(len(payload))),
            ],
        )
        return [payload]

    return app


def route(library: Library, path: str, query: Query) -> Response:
    parts = [part for part in path.split("/") if part]
    if parts == ["health"]:
        return OK, {"status": "ok"}
    if parts == ["version"]:
        return OK, {"version": __version__}
    if parts == ["books"]:
        return list_books(library, query)
    if len(parts) == 3 and parts[0] == "members" and parts[2] == "loans":
        return member_loans(library, parts[1])
    if len(parts) == 3 and parts[0] == "members" and parts[2] == "fees":
        return member_fees_json(library, parts[1])
    return NOT_FOUND, {"error": "not found"}


def book_json(library: Library, book: Book) -> dict[str, Any]:
    return {
        "isbn": book.isbn,
        "title": book.title,
        "author": book.author,
        "copies": book.copies,
        "available": library.available_copies(book.isbn),
    }


def loan_json(library: Library, loan: Loan) -> dict[str, Any]:
    return {
        "isbn": loan.isbn,
        "title": library.catalog.get(loan.isbn).title,
        "borrowed_on": loan.borrowed_on.isoformat(),
        "due_on": loan.due_on.isoformat(),
        "returned_on": loan.returned_on.isoformat() if loan.returned_on else None,
    }


def list_books(library: Library, query: Query) -> Response:
    text = query.get("q", [""])[0]
    books = library.catalog.search(text) if text else library.catalog.all()
    return OK, [book_json(library, book) for book in books]


def member_fees_json(library: Library, member_id: str) -> Response:
    try:
        library.member(member_id)
    except MemberNotFound:
        return NOT_FOUND, {"error": "not found"}
    fees = member_fees(library, member_id, library.today())
    return OK, {"member_id": member_id, "fees_cents": fees}


def member_loans(library: Library, member_id: str) -> Response:
    try:
        library.member(member_id)
    except MemberNotFound:
        return NOT_FOUND, {"error": "not found"}
    return OK, [loan_json(library, loan) for loan in library.open_loans(member_id)]
