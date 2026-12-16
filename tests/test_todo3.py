"""[TODO 3] A reply without tool calls is printed and ends the run."""

from conftest import final_answer, tool_request

import agent


def test_final_answer_is_printed_and_ends_the_run(fake_model, capsys):
    requests = fake_model(final_answer("Patched and verified."))
    agent.main()
    assert len(requests) == 1
    assert "Patched and verified." in capsys.readouterr().out


def test_a_tool_call_does_not_end_the_run(fake_model):
    requests = fake_model(tool_request(), final_answer())
    agent.main()
    assert len(requests) == 2
