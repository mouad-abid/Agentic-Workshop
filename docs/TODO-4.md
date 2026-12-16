# TODO 4: run each tool call and answer it

**Status: half solved.** The loop part is written; `run_tool_call` is still open.

**Task:** for each call, parse the JSON arguments, run `execute_tool(name, args)`, and append `{"role": "tool", "tool_call_id": call.id, "content": result}`.

## The loop part (solved)

```python
for call in message.tool_calls:
    name, raw_arguments = call.function.name, call.function.arguments
    result = run_tool_call(name, raw_arguments)
    messages.append({"role": "tool", "tool_call_id": call.id, "content": result})
```

- **One reply per call, matched by `id`.** A model may ask for several tools at once, and the API rejects the next request if any of them is unanswered.
- **A separate function.** Parsing and running can be tested directly, without a model.

## `run_tool_call` (open)

It receives the tool name and the model's raw JSON text, and must return a string.

`execute_tool` already reports unknown tool names, arguments that aren't an object, and wrong argument names. That leaves these decisions:

| Case | Question |
| --- | --- |
| Broken JSON | What should the error say so the model can fix its next call? |
| Empty string, for a tool with no arguments | An error, or the same as `{}`? |
| File contents (Milestone 3) | Wrap them as untrusted data, now or after seeing how the model behaves? |

## Verify

```bash
python -m pytest tests/test_todo4.py -v
```

| Test | What it proves |
| --- | --- |
| `test_each_tool_call_gets_its_own_reply` | Two calls get two replies, each under its own id |
| `test_a_tool_without_arguments_runs` | A valid call reaches the tool |
| `test_arguments_reach_the_tool` | Parsed arguments are passed through |
| `test_broken_json_is_reported_not_raised` | Bad JSON returns an `Error...` message |
| `test_an_empty_argument_string_does_not_crash` | `""` returns text either way |

Until `run_tool_call` is written, the first test passes and the other four fail.
