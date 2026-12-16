# TODO 4: run each tool call and answer it

**Task:** for each call, parse the JSON arguments, run `execute_tool(name, args)`, and append `{"role": "tool", "tool_call_id": call.id, "content": result}`.

## Solution: the loop

```python
for call in message.tool_calls:
    name, raw_arguments = call.function.name, call.function.arguments
    result = run_tool_call(name, raw_arguments)
    messages.append({"role": "tool", "tool_call_id": call.id, "content": result})
```

- **One reply per call, matched by `id`.** A model may ask for several tools at once, and the API rejects the next request if any of them is unanswered.
- **A separate function.** Parsing and running can be tested directly, without a model.

## Solution: `run_tool_call`

```python
try:
    args = json.loads(raw_arguments or "{}")
except json.JSONDecodeError as exc:
    return f"Error: arguments for {name} are not valid JSON ({exc}). Send a JSON object."
return execute_tool(name, args)
```

| Case | Choice | Why |
| --- | --- | --- |
| Broken JSON | Return an `Error:` message with the parser's position | Crashing would waste the requests already spent |
| Empty string | Treat as `{}` | It is how some models call a tool with no arguments |
| Unknown tool, wrong argument names | Nothing extra | `execute_tool` already reports them |
| Marking file contents as untrusted | Not here | It belongs to Milestone 3, as its own change |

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
| `test_an_empty_argument_string_does_not_crash` | `""` returns text |
