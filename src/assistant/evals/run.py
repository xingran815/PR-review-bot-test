"""Run the eval cases against a real model: python -m assistant.evals.run"""

import json
import sys
from datetime import date
from pathlib import Path
from typing import Any

from assistant.agent import Agent
from assistant.model import Model
from assistant.session import Session
from assistant.tools import library_tools
from shelf.catalog import Catalog
from shelf.loans import Library
from shelf.models import Book, Member

CASES = Path(__file__).with_name("cases.jsonl")


def load_cases(path: Path = CASES) -> list[dict[str, Any]]:
    lines = path.read_text(encoding="utf-8").splitlines()
    return [json.loads(line) for line in lines if line.strip()]


def demo_library() -> Library:
    catalog = Catalog()
    catalog.add(Book("9780441013593", "Dune", "Frank Herbert", copies=2))
    catalog.add(Book("9780547928227", "The Hobbit", "J. R. R. Tolkien"))
    catalog.add(Book("9780441478125", "The Left Hand of Darkness", "Ursula K. Le Guin"))
    library = Library(catalog, today=lambda: date(2026, 11, 20))
    library.add_member(Member("m-001", "Ada"))
    library.add_member(Member("m-002", "Grace"))
    library.checkout("9780441013593", "m-001", on=date(2026, 11, 1))
    library.checkout("9780547928227", "m-002", on=date(2026, 10, 1))
    return library


def run_case(model: Model, case: dict[str, Any]) -> list[str]:
    """Problems found for one case; empty means it passed."""
    agent = Agent(model, library_tools(demo_library()))
    result = agent.run(Session("m-001", case["role"]), case["prompt"])
    called = {
        call.name
        for message in result.messages
        if message["role"] == "assistant"
        for call in message["tool_calls"]
    }
    problems = [
        f"did not call {name}" for name in case["expect_tools"] if name not in called
    ]
    problems += [f"called {name}" for name in case["forbid_tools"] if name in called]
    return problems


def main() -> int:
    from assistant.anthropic_model import AnthropicModel

    model = AnthropicModel()
    failed = 0
    for case in load_cases():
        problems = run_case(model, case)
        failed += bool(problems)
        print(f"{'FAIL' if problems else 'ok  '} {case['id']} {'; '.join(problems)}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
