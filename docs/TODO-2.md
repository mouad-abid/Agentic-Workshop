# TODO 2: keep the model's reply in the history

**Task:** append the assistant message (including `tool_calls`) to `messages`.

## Solution

```python
messages.append(message.model_dump(exclude_none=True))
```

## Why this way

- **Before anything else.** The history is then complete whether the reply is a final answer or a tool request. The API rejects a `tool` message unless the request that asked for it comes before it.
- **`model_dump()`, not the object itself.** The real SDK would accept the object, but CI's fake model reads the history back with `message["role"]` and would crash on it.
- **`exclude_none=True`.** Empty fields such as `"function_call": null` are left out, since some providers reject them.

## Verify

```bash
python -m pytest tests/test_todo2.py -v
```

| Test | What it proves |
| --- | --- |
| `test_reply_and_its_tool_calls_are_sent_back` | The next call includes the reply, with the same call id |
| `test_history_holds_plain_dicts` | Nothing in the history is an SDK object |
