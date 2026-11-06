import json
from typing import Any

from assistant.agent import Agent
from assistant.model import ModelReply, ToolCall
from assistant.session import Session
from assistant.tools import Tool, library_tools, object_schema
from shelf.loans import Library


class ScriptedModel:
    """Returns the given replies in order and records what it was sent."""

    def __init__(self, *replies: ModelReply) -> None:
        self.replies = list(replies)
        self.calls: list[list[dict[str, Any]]] = []

    def complete(self, system, messages, tools) -> ModelReply:
        self.calls.append(list(messages))
        return self.replies.pop(0)


def tool_results(result) -> list[dict[str, Any]]:
    return [m for m in result.messages if m["role"] == "tool"][0]["results"]


def test_answer_without_tools(library: Library) -> None:
    model = ScriptedModel(ModelReply(text="Hello!"))
    result = Agent(model, library_tools(library)).run(Session("m-001"), "hi")
    assert result.text == "Hello!"
    assert not result.stopped


def test_tool_result_goes_back_to_model(library: Library) -> None:
    model = ScriptedModel(
        ModelReply(tool_calls=[ToolCall("c1", "search_catalog", {"query": "dune"})]),
        ModelReply(text="Yes, we have Dune."),
    )
    result = Agent(model, library_tools(library)).run(Session("m-001"), "Dune?")
    assert result.text == "Yes, we have Dune."
    [found] = json.loads(tool_results(result)[0]["content"])
    assert found["title"] == "Dune"


def test_member_cannot_use_staff_tool(library: Library) -> None:
    model = ScriptedModel(
        ModelReply(tool_calls=[ToolCall("c1", "overdue_loans", {})]),
        ModelReply(text="Sorry."),
    )
    result = Agent(model, library_tools(library)).run(Session("m-001"), "late?")
    [error] = tool_results(result)
    assert error["is_error"]
    assert "staff" in error["content"]


def test_staff_can_use_staff_tool(library: Library) -> None:
    agent = Agent(ScriptedModel(), library_tools(library))
    result = agent.call_tool(
        Session("s-1", "staff"), ToolCall("c1", "overdue_loans", {})
    )
    assert result == {"tool_call_id": "c1", "content": "[]", "is_error": False}


def test_unknown_tool_and_tool_errors(library: Library) -> None:
    agent = Agent(ScriptedModel(), library_tools(library))
    session = Session("m-001")
    assert agent.call_tool(session, ToolCall("c1", "nope", {}))["is_error"]
    assert agent.call_tool(session, ToolCall("c2", "search_catalog", {}))["is_error"]


def test_confirmation_tools_are_not_run(library: Library) -> None:
    ran = []
    tools = {
        "wipe": Tool(
            "wipe",
            "dangerous",
            object_schema(),
            lambda session, args: ran.append(1),
            needs_confirmation=True,
        )
    }
    model = ScriptedModel(ModelReply(tool_calls=[ToolCall("c1", "wipe", {})]))
    result = Agent(model, tools).run(Session("s-1", "staff"), "wipe it")
    assert [call.name for call in result.pending] == ["wipe"]
    assert ran == []


def test_turn_limit(library: Library) -> None:
    replies = [
        ModelReply(tool_calls=[ToolCall(f"c{i}", "my_loans", {})]) for i in range(3)
    ]
    agent = Agent(ScriptedModel(*replies), library_tools(library), max_turns=3)
    result = agent.run(Session("m-001"), "loop")
    assert result.stopped
