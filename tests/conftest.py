"""A scripted stand-in for the model, so these tests need no API key or quota."""

import copy
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import agent  # noqa: E402


class FakeMessage(SimpleNamespace):
    """The parts of the SDK's message object that the loop uses."""

    def model_dump(self, exclude_none=True):
        data = {"role": "assistant", "content": self.content}
        if self.tool_calls:
            data["tool_calls"] = [
                {"id": c.id, "type": "function",
                 "function": {"name": c.function.name, "arguments": c.function.arguments}}
                for c in self.tool_calls
            ]
        return {key: value for key, value in data.items() if value is not None}


def tool_request(*call_ids):
    """A reply that asks to run list_files once per id (one call by default)."""
    calls = [
        SimpleNamespace(id=call_id, function=SimpleNamespace(name="list_files", arguments="{}"))
        for call_id in call_ids or ("call-1",)
    ]
    return FakeMessage(content=None, tool_calls=calls)


def final_answer(text="Done."):
    return FakeMessage(content=text, tool_calls=None)


@pytest.fixture
def fake_model(monkeypatch):
    """fake_model(reply, ...) scripts the replies; the last one repeats.

    Returns a list recording what the loop sent on each call.
    """

    def install(*replies):
        requests = []

        def chat_completion(messages, tools):
            requests.append(SimpleNamespace(messages=copy.deepcopy(messages), tools=tools))
            reply = replies[min(len(requests), len(replies)) - 1]
            return SimpleNamespace(choices=[SimpleNamespace(message=reply)])

        monkeypatch.setattr(agent, "chat_completion", chat_completion)
        # Keeps the loop tests independent of TODO 4's function.
        monkeypatch.setattr(agent, "run_tool_call", lambda name, raw: "stub result", raising=False)
        return requests

    return install
