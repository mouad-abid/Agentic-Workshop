"""[TODO 4] Every tool call runs and is answered under its own id."""

from conftest import final_answer, tool_request

import agent


def test_each_tool_call_gets_its_own_reply(fake_model):
    requests = fake_model(tool_request("call-a", "call-b"), final_answer())
    agent.main()
    assert requests[1].messages[-2:] == [
        {"role": "tool", "tool_call_id": "call-a", "content": "stub result"},
        {"role": "tool", "tool_call_id": "call-b", "content": "stub result"},
    ]


# The tests below call run_tool_call itself, using only read-only tools.


def test_a_tool_without_arguments_runs():
    assert "app.py" in agent.run_tool_call("list_files", "{}")


def test_arguments_reach_the_tool():
    arguments = '{"filepath": "documents/welcome.txt"}'
    assert "Welcome" in agent.run_tool_call("read_file", arguments)


def test_broken_json_is_reported_not_raised():
    assert agent.run_tool_call("read_file", "{oops").startswith("Error")


def test_an_empty_argument_string_does_not_crash():
    assert isinstance(agent.run_tool_call("list_files", ""), str)
