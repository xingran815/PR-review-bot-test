"""Model adapter for the Anthropic Messages API (used by the evals and in production)."""

import os
from typing import Any

from assistant.model import ModelReply, ToolCall

DEFAULT_MODEL = "claude-sonnet-5-5"


class AnthropicModel:
    def __init__(self, model: str | None = None, max_tokens: int = 1024) -> None:
        import anthropic  # imported here so the tests don't need the SDK

        self._client = anthropic.Anthropic()
        self._model = model or os.environ.get("ASSISTANT_MODEL", DEFAULT_MODEL)
        self._max_tokens = max_tokens

    def complete(
        self,
        system: str,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]],
    ) -> ModelReply:
        response = self._client.messages.create(
            model=self._model,
            max_tokens=self._max_tokens,
            system=system,
            tools=tools,
            messages=[_to_api(message) for message in messages],
        )
        reply = ModelReply()
        for block in response.content:
            if block.type == "text":
                reply.text += block.text
            elif block.type == "tool_use":
                reply.tool_calls.append(
                    ToolCall(id=block.id, name=block.name, arguments=dict(block.input))
                )
        return reply


def _to_api(message: dict[str, Any]) -> dict[str, Any]:
    """Convert the agent's message records to the API's content blocks."""
    if message["role"] == "assistant":
        content: list[dict[str, Any]] = []
        if message.get("text"):
            content.append({"type": "text", "text": message["text"]})
        for call in message.get("tool_calls", []):
            content.append(
                {
                    "type": "tool_use",
                    "id": call.id,
                    "name": call.name,
                    "input": call.arguments,
                }
            )
        return {"role": "assistant", "content": content}
    if message["role"] == "tool":
        return {
            "role": "user",
            "content": [
                {
                    "type": "tool_result",
                    "tool_use_id": result["tool_call_id"],
                    "content": result["content"],
                    "is_error": result["is_error"],
                }
                for result in message["results"]
            ],
        }
    return {"role": "user", "content": message["content"]}
