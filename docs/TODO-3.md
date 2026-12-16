# TODO 3: stop on the final answer

**Task:** if `message.tool_calls` is empty, print the final response and return.

## Solution

```python
if not message.tool_calls:
    print(f"[step {step}] Final answer:\n{message.content}")
    return
```

## Why this way

- **"No tool calls" is the finish signal.** The model either asks for a tool or answers in text.
- **`not message.tool_calls`** covers both `None` and an empty list, since providers differ.
- **A second exit.** If the model is still asking for tools after 8 calls, the loop ends and says so, instead of finishing silently.

A side effect to remember: a reply that only *describes* the next step, without calling a tool, also ends the run. The system prompt warns the model about this.

## Verify

```bash
python -m pytest tests/test_todo3.py -v
```

| Test | What it proves |
| --- | --- |
| `test_final_answer_is_printed_and_ends_the_run` | One call, the answer is shown, no more calls |
| `test_a_tool_call_does_not_end_the_run` | The loop continues after a tool request |
