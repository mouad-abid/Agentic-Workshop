"""[TODO 2] The model's reply, tool calls included, stays in the history."""

from conftest import final_answer, tool_request

import agent


def test_reply_and_its_tool_calls_are_sent_back(fake_model):
    requests = fake_model(tool_request("call-7"), final_answer())
    agent.main()
    reply = requests[1].messages[2]
    assert reply["role"] == "assistant"
    assert reply["tool_calls"][0]["id"] == "call-7"


def test_history_holds_plain_dicts(fake_model):
    requests = fake_model(tool_request(), final_answer())
    agent.main()
    assert all(type(message) is dict for message in requests[1].messages)
