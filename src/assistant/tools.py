"""Tools the assistant can call, and who may call them."""

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from assistant.session import Session
from shelf.loans import Library

Handler = Callable[[Session, dict[str, Any]], Any]


@dataclass(frozen=True)
class Tool:
    name: str
    description: str
    input_schema: dict[str, Any]
    handler: Handler
    staff_only: bool = False
    needs_confirmation: bool = False

    def spec(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "description": self.description,
            "input_schema": self.input_schema,
        }


def object_schema(
    properties: dict[str, Any] | None = None, required: list[str] | None = None
) -> dict[str, Any]:
    return {
        "type": "object",
        "properties": properties or {},
        "required": required or [],
    }


def library_tools(library: Library) -> dict[str, Tool]:
    def search_catalog(session: Session, args: dict[str, Any]) -> list[dict]:
        books = library.catalog.search(args["query"])[:10]
        return [
            {
                "isbn": book.isbn,
                "title": book.title,
                "author": book.author,
                "available": library.available_copies(book.isbn),
            }
            for book in books
        ]

    def my_loans(session: Session, args: dict[str, Any]) -> list[dict]:
        return [
            {
                "isbn": loan.isbn,
                "title": library.catalog.get(loan.isbn).title,
                "due_on": loan.due_on.isoformat(),
            }
            for loan in library.open_loans(session.member_id)
        ]

    def overdue_loans(session: Session, args: dict[str, Any]) -> list[dict]:
        return [
            {
                "member_id": loan.member_id,
                "isbn": loan.isbn,
                "due_on": loan.due_on.isoformat(),
            }
            for loan in library.overdue()
        ]

    def record_return(session: Session, args: dict[str, Any]) -> dict:
        loan = library.return_book(args["isbn"], args["member_id"])
        return {
            "isbn": loan.isbn,
            "member_id": loan.member_id,
            "returned_on": str(loan.returned_on),
        }

    def remove_member(session: Session, args: dict[str, Any]) -> dict:
        member = library.remove_member(args["member_id"])
        return {"removed": member.member_id, "name": member.name}

    tools = [
        Tool(
            "search_catalog",
            "Search the catalog by title or author. Returns at most 10 books.",
            object_schema({"query": {"type": "string"}}, ["query"]),
            search_catalog,
        ),
        Tool(
            "my_loans",
            "List the books the current member has on loan, with due dates.",
            object_schema(),
            my_loans,
        ),
        Tool(
            "overdue_loans",
            "List every overdue loan in the library.",
            object_schema(),
            overdue_loans,
            staff_only=True,
        ),
        Tool(
            "record_return",
            "Record that a member brought a book back.",
            object_schema(
                {"isbn": {"type": "string"}, "member_id": {"type": "string"}},
                ["isbn", "member_id"],
            ),
            record_return,
            staff_only=True,
        ),
        Tool(
            "remove_member",
            "Close a member's account. Refused while the member has books on loan.",
            object_schema({"member_id": {"type": "string"}}, ["member_id"]),
            remove_member,
            staff_only=True,
            needs_confirmation=True,
        ),
    ]
    return {tool.name: tool for tool in tools}
