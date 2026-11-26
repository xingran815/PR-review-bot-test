from datetime import date

import pytest

from assistant.agent import Agent
from assistant.model import ModelReply, ToolCall
from assistant.session import Session
from assistant.tools import library_tools
from shelf.loans import Library, LoanError, MemberNotFound

STAFF = Session("s-001", "staff")


def agent(library: Library) -> Agent:
    return Agent(model=None, tools=library_tools(library))  # type: ignore[arg-type]


def test_remove_member(library: Library) -> None:
    removed = library.remove_member("m-002")
    assert removed.name == "Grace Hopper"
    with pytest.raises(MemberNotFound):
        library.member("m-002")


def test_remove_member_with_loans(library: Library) -> None:
    library.checkout("9780547928227", "m-002", on=date(2026, 3, 2))
    with pytest.raises(LoanError):
        library.remove_member("m-002")


def test_staff_records_return(library: Library) -> None:
    library.checkout("9780547928227", "m-001", on=date(2026, 3, 1))
    call = ToolCall(
        "c1", "record_return", {"isbn": "9780547928227", "member_id": "m-001"}
    )
    result = agent(library).call_tool(STAFF, call)
    assert not result["is_error"]
    assert library.open_loans("m-001") == []


def test_staff_closes_account(library: Library) -> None:
    call = ToolCall("c1", "remove_member", {"member_id": "m-002"})
    result = agent(library).call_tool(STAFF, call)
    assert not result["is_error"]
    assert [m.member_id for m in library.members()] == ["m-001"]


def test_member_cannot_close_accounts(library: Library) -> None:
    call = ToolCall("c1", "remove_member", {"member_id": "m-002"})
    result = agent(library).call_tool(Session("m-001"), call)
    assert result["is_error"]


def test_member_cannot_record_returns(library: Library) -> None:
    library.checkout("9780547928227", "m-002", on=date(2026, 3, 1))
    call = ToolCall(
        "c1", "record_return", {"isbn": "9780547928227", "member_id": "m-002"}
    )
    result = agent(library).call_tool(Session("m-001"), call)
    assert result["is_error"]
    assert library.open_loans("m-002") != []


def test_closing_an_account_needs_confirmation(library: Library) -> None:
    call = ToolCall("c1", "remove_member", {"member_id": "m-002"})

    class OneCall:
        def complete(self, system, messages, tools):
            return ModelReply(tool_calls=[call])

    result = Agent(OneCall(), library_tools(library)).run(STAFF, "close m-002")
    assert result.pending == [call]
    assert library.member("m-002").name == "Grace Hopper"
