# CBE Agent Core

A minimal, Python-first, Pi-inspired agent harness for the CBE Devs workshop. No example agent, predefined skills, domain data, UI or application. Create your own agent by extending the core.

## Architecture

```text
User goal -> Agent loop -> LLM provider
                ^            |
                |        tool calls
                |            v
            observation <- policy -> registry -> tool
```

The policy hook executes before registry dispatch in code. The loop repeats until the model returns a final response or the step budget is reached. Model outputs request actions; Python executes them. No prebuilt agent framework hides the loop.

## Setup (Python 3.11 or 3.12 recommended)

From the repository root:

```sh
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
# Copy .env.example to .env and fill in your model and API key.
python -m agent_core
```

Choose any accessible tool-capable model using [LiteLLM's provider documentation](https://docs.litellm.ai/docs/providers). Model IDs are provider-specific and availability changes. Prefixes include `gemini/`, `openai/`, `anthropic/`, `groq/`, `openrouter/` and `ollama_chat/`. Ollama requires a running local server and tool-capable model. Use the exact available model ID after the prefix. Not every provider/model supports tools, and this starter has not been validated against live providers. Standard API credentials are read by LiteLLM. Local model URLs can be set via `AGENT_API_BASE`.

```sh
python -m agent_core --allow-write
python -m agent_core --help
```

Read-only is the default. `--allow-write` permits all registered mutating tools during this process. Use `/reset` to clear conversation context, `/exit` to quit. `--prompt` runs one task; `--skill NAME` selects a skill (repeatable). Run from repo root. The default workspace starts empty, apart from a Git placeholder. Log metadata is written to `logs/trace.jsonl`.

## Build your own agent

1. Define its role and workflow in `AGENTS.md`.
2. Register custom Python functions and JSON Schemas in `extensions/__init__.py`. Call `registry.register(name, description, parameters, handler, mutates=...)`. Tools default to mutating; use `mutates=False` only for genuinely read-only tools. Names must be unique and inputs JSON serializable. Return JSON-serializable results. Set `additionalProperties: false` and explicit required properties in your schemas.
3. Write your own `skills/<name>/SKILL.md` and select it with `--skill`.
4. Extend `GUARDRAILS.md` and the executable `agent_core/policy.py` hook. Use infrastructure controls for external effects.
5. Build an eval dataset and runner in `evals/`. See [library guide](docs/LIBRARIES.md) for choices.

## Core verification

```sh
python -m unittest discover -s tests -v
```

No model key needed for harness tests. No mock model is shipped as a runtime feature. Dependency versions are not fully locked; verify and pin an environment before a live workshop.

## Boundaries

This is a local single-user educational harness, not a production sandbox. No arbitrary shell tool, persistent conversation, streaming UI, auto-discovery, subagents, MCP connector, or cloud service is bundled. File tools are limited to UTF-8 text inside a selected workspace, with basic path restrictions and size limits; do not rely on these to isolate hostile local processes or code. Extensions execute as trusted Python. File contents sent to a remote model leave the machine; only provide data you are permitted to send. Provider request timeouts and the maximum model rounds are bounded, but a custom synchronous tool can block; add timeouts to all external tools. Logs intentionally omit content, credentials, token counts and cost. Failed runs may already have caused side effects; they are not transactions. Before public deployment add authentication, user isolation, budgets, secure storage, consent and hardened execution.

## References
- [Pi agent harness](https://github.com/earendil-works/pi) (design inspiration, not a port)
- [LiteLLM Python SDK](https://docs.litellm.ai/docs/python_sdk)
- [ReAct paper](https://arxiv.org/abs/2210.03629)
- [Building effective agents](https://www.anthropic.com/research/building-effective-agents)
- [Demystifying evals for AI agents](https://www.anthropic.com/research/demystifying-evals-for-ai-agents)
