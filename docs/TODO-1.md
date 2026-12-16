# TODO 1: the bounded request loop

**Task:** implement `for step in range(MAX_STEPS)` and call `chat_completion(messages, TOOLS_SCHEMA)`.

## Solution

```python
for step in range(1, MAX_STEPS + 1):
    message = chat_completion(messages, TOOLS_SCHEMA).choices[0].message
```

## Why this way

- **`for`, not `while`.** The range is the safety bound. A confused or hijacked model can make at most 8 calls, which matters on a free tier with a daily limit.
- **The whole history every time.** The chat API remembers nothing between calls.
- **The tool schema every time.** It is how the model knows which tools exist.
- Counting from 1 only makes the step numbers readable.

Pacing and retries already live in `llm_client.py`, so the loop has none of its own.

## Verify

```bash
python -m pytest tests/test_todo1.py -v
```

| Test | What it proves |
| --- | --- |
| `test_first_call_sends_history_and_tool_schema` | The model receives the two starting messages and the four tools |
| `test_a_model_that_never_finishes_is_cut_off` | The loop stops after `MAX_STEPS` calls |

The tests use a scripted fake model, so they cost no API quota.
