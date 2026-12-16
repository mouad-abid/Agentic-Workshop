"""[TODO 1] The loop sends the history and tool schema, at most MAX_STEPS times."""

from conftest import tool_request

import agent


def test_first_call_sends_history_and_tool_schema(fake_model):
    requests = fake_model(tool_request())
    agent.main()
    assert [message["role"] for message in requests[0].messages] == ["system", "user"]
    assert requests[0].tools == agent.TOOLS_SCHEMA


def test_a_model_that_never_finishes_is_cut_off(fake_model):
    requests = fake_model(tool_request())
    agent.main()
    assert len(requests) == agent.MAX_STEPS
