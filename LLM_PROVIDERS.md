# Choose an LLM backend

The lab uses an OpenAI-compatible chat endpoint, so switching providers only requires changing `.env`. Copy `.env.example` first and leave only one preset active. Model availability, pricing, and quotas change; check your provider dashboard before class.

| Backend | Cost and practical limit | Setup |
| --- | --- | --- |
| OpenRouter `openrouter/free` or a `:free` model | $0 model price; currently 20 requests/minute and 50 requests/day per unfunded account. An eight-step run typically allows about 6 complete runs/day. | Create your own OpenRouter key and use Preset A. |
| Local Ollama | $0 API cost; no hosted quota and works offline. Your laptop's speed is the limit. | Use Preset B and pull a model locally. |
| Google AI Studio or Groq free tiers | $0 entry option with provider-specific quotas and fast tool-capable models. | Use Preset C or D and check the current quota and model list. |
| STACKIT AI Model Serving | Usage and limits depend on the selected shared model and account. | Use Preset F with a Model Serving auth token and a tool-capable chat model. |
| Instructor-managed OpenRouter keys | A $10–$15 classroom top-up can raise free-model usage to 1,000 requests/day for a funded account. For paid models, issue separate keys with a $0.50 cap each. | Instructor creates isolated keys and distributes them privately. |

OpenRouter's [free-model page](https://openrouter.ai/collections/free-models/) lists the current 20 RPM, 50 RPD, and funded-account 1,000 RPD limits. Failed requests may count toward the daily quota. A shared free key means the class shares its quota: **each student should use an individual free account and key**. The client spaces requests by 3.2 seconds and retries 429, 502, and 503 responses with 4, 8, 16, and 32 second waits. It also suggests another preset if 429 persists.

## OpenRouter free models

The default `openrouter/free` [router](https://openrouter.ai/openrouter/free) chooses a free model compatible with requested features, including tool calls. For a fixed `:free` model, visit the [model directory](https://openrouter.ai/models), filter for **Tools**, and copy its exact ID into `LLM_MODEL`. Free model availability can shift during a workshop.

## Local Ollama: unlimited practice

Install [Ollama](https://ollama.com/download) and start it. On a laptop with roughly 8–16 GB of RAM or more, try:

```bash
ollama pull qwen2.5-coder:7b
# Alternative: ollama pull llama3.1:8b
```

Uncomment Preset B in `.env` and comment out Preset A. Use `LLM_API_KEY=ollama` as the local endpoint's placeholder key. Ollama must be running when you execute `python agent.py`. A smaller model may be needed on a lower-memory laptop; choose one that supports tool calling.

## Other free tiers

Groq and Google AI Studio expose OpenAI-compatible endpoints shown in `.env.example`. Obtain an individual key, select a model that supports function/tool calling, and check its current limits in your account. Their quotas differ by model and account, so the OpenRouter estimates above do not apply. Keep pacing enabled if you see bursts of 429s.

## STACKIT AI Model Serving

Preset F uses STACKIT's [OpenAI-compatible chat endpoint](https://docs.stackit.cloud/products/data-and-ai/ai-model-serving/tutorials/integrate-stackit-ai-model-serving-with-other-applications/). Set `STACKIT_API_TOKEN` to a **Model Serving auth token**, not a general STACKIT access token. `STACKIT_BASE_URL` and `STACKIT_MODEL` select the endpoint and chat model. The lab automatically uses these `STACKIT_*` values when no `LLM_API_KEY` is set; `LLM_PROVIDER=stackit` selects them explicitly if another preset is also present. `STACKIT_PROJECT_ID` is optional context for your account and is not sent by this client. The example Llama 3.3 model appears in STACKIT's [shared model list](https://docs.stackit.cloud/products/data-and-ai/ai-model-serving/basics/available-shared-models/) with tool calling enabled.

## Instructor-managed keys

An instructor can fund OpenRouter with $10–$15, then create 20 or more separate keys with a $0.50 spending limit each; [OpenRouter supports per-key credit caps](https://openrouter.ai/docs/api/api-reference/api-keys/create-keys). An inexpensive paid model such as `google/gemini-2.5-flash` or `openai/gpt-4o-mini` may cost around $0.01 for a short lab run, but this is an estimate, not a price guarantee. Set a cap and review the current model prices before distributing keys. Keep each key private and revoke it after the workshop.

## Save requests while developing

1. Test `list_files`, `read_file`, `patch_file`, and `run_verify` locally before asking the LLM to use them.
2. Keep `MAX_STEPS = 8` until the loop is stable.
3. Print each step and tool call. Fix a bad first call before spending the rest of the run's requests.
