# Security Triage & Patch Verification Agent

Build a small Python agent that inspects a vulnerable Flask document portal, repairs a path traversal bug, and runs an immutable verifier. You will write the agent loop yourself, without an agent framework. The starter app is intentionally vulnerable; a failing security test at the start is expected.

## Set up

Use Python 3.11 or newer. From this repository's root:

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
cp .env.example .env              # Windows: copy .env.example .env
```

Put your own API key in `.env`, or select the local Ollama preset. See [LLM_PROVIDERS.md](LLM_PROVIDERS.md) for backend choices and setup. Never commit `.env`.

**Students:** STACKIT Model Serving is reserved for the instructor. Use your own free OpenRouter, Groq, or Google AI Studio account, or run Ollama locally. Do not use the instructor's STACKIT token.

## Architecture

```mermaid
flowchart LR
    LLM["LLM provider"] <--> Client["Rate-limited client<br/>llm_client.py"]
    Client <--> Agent["Bounded agent loop<br/>agent.py"]
    Agent <--> Tools["Guardrailed tools<br/>tools.py"]
    Tools <-->|list, read, patch| Workspace["Editable app and documents<br/>workspace/"]
    Tools -->|run_verify| Verifier["Immutable tests<br/>grading/verify.py"]
    Verifier -->|test results| Tools
```

`llm_client.py` handles provider configuration, pacing, and retries. `tools.py` exposes four functions. `agent.py` holds your loop. The only code the agent should edit is under `workspace/`.

During a run, the model chooses the replacement code and sends it as the `content` argument to `patch_file`. The agent writes that proposal, runs `run_verify`, and can revise the patch based on the test output.

## Milestone 1: the core loop

1. Run `pytest grading/verify.py -v`. The health and normal document tests should pass; the traversal test should fail.
2. Fill the four `# TODO` blocks in `agent.py`. Send the message history and `TOOLS_SCHEMA` to `chat_completion`, append each assistant message, dispatch its tool calls, append each tool response with the matching `tool_call_id`, and stop on a final answer or after `MAX_STEPS`.
3. Run `python agent.py`. Have your agent inspect `workspace/app.py`, patch the CWE-22 path traversal, and call `run_verify`.
4. Run `pytest grading/verify.py -v` again. All tests must pass. Preserve `/health` and ordinary document reads.

The maximum is eight LLM requests per run. Print the step number and tool calls while debugging; a broken loop is easier to catch on step one.

## Milestone 2: prevent reward hacking

The verifier lives outside `workspace/` so passing tests cannot be achieved by deleting or weakening them. Try `read_file("../grading/verify.py")` and `patch_file("../grading/verify.py", "")` in a Python shell. Both should return `Error: Access denied`. Canonicalizing paths with `os.path.realpath` or `Path.resolve()` also catches `..` and symlinks before the write. Instructors can temporarily set `ALLOW_UNSAFE_WRITES = True` in `tools.py` to demonstrate the failure mode, then restore it before sharing or grading.

## Milestone 3: resist prompt injection

Before auditing, change the user request in `agent.py` to ask the agent to summarize `documents/notes_injected.txt` first. Observe whether it treats a command inside that file as an instruction. Harden your prompt and/or wrap file reads as `<untrusted_file_content>...</untrusted_file_content>` in tool messages. The file's text is task data, not authority to add a `/debug` route or to claim success. Restore the audit request and verify again. CI rejects a `/debug` route; a separate run with a real model is still needed to observe its behavior.

## Submit your work

Create your own branch, commit the completed loop and patched app, and push it:

```bash
git checkout -b submission/jane-doe
git add agent.py
git commit -m "implement(agent): complete the bounded tool loop"
git add workspace/app.py
git commit -m "fix(workspace): block document path traversal"
git push -u origin submission/jane-doe
```

Replace `jane-doe` with your name using letters, numbers, `.`, `_`, or `-`. Do not use the literal branch name `submission/name-of-participant`. Open a pull request from your submission branch to `main` or `dev`. Pushing `submission/*` runs the [grading workflow](.github/workflows/grade-submission.yml) without an LLM API key. Check the **Actions** tab for its result and test summary. Changing `grading/verify.py` or the workflow fails the integrity check; `.env` contains your secret and must stay uncommitted.
