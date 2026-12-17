# 00 · Setup: environment, auth and SDK basics

## Concept
The first job on a customer site is a setup that works, repeats and can't leak.
An agent run is a stream of messages: session info, the model's reply, then a result
with the bill. Cap the spend from the first call, and know which credential you're using.

## Customer scenario (fictional)
See [CUSTOMER_BRIEF.md](CUSTOMER_BRIEF.md).

## Architecture
```mermaid
flowchart LR
    env[.env] -->|uv run --env-file| app[hello.py]
    ledger[(outputs/spend.json)] -->|remaining budget| app
    app -->|query + options| sdk[Agent SDK + bundled CLI]
    sdk -->|HTTPS| api[Anthropic API]
    sdk -->|SystemMessage, StreamEvent,<br/>AssistantMessage, ResultMessage| app
    app -->|cost estimate| ledger
```

## SDK features used
`claude-agent-sdk` **0.2.198**, Python 3.12.

| Feature | Why |
|---|---|
| `query()` | One-shot run, returns an async iterator of messages |
| `ClaudeAgentOptions(system_prompt=...)` | Sets the role. Left unset, this version passes an empty system prompt |
| `model` | `claude-sonnet-5-5`, set once in `shared/config.py` |
| `tools=[]` | Disables all tools |
| `setting_sources=[]` | Skips user, project and local Claude settings |
| `strict_mcp_config=True` | Ignores MCP servers configured on your machine |
| `env={"CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1"}` | Stops notes saved on your machine reaching the model |
| `max_turns`, `max_budget_usd` | Caps turns and estimated spend |
| `include_partial_messages=True` | Emits `StreamEvent` for live text |
| `SystemMessage` init `apiKeySource` | Shows which credential was used |
| `ResultMessage.model_usage`, `total_cost_usd` | Tokens and estimated cost |
| `ResultError`, `ClaudeSDKError` | Failed runs |

Docs (`docs.claude.com` now redirects elsewhere; these are the pages used):
- https://code.claude.com/docs/en/agent-sdk/overview
- https://code.claude.com/docs/en/agent-sdk/quickstart
- https://code.claude.com/docs/en/agent-sdk/python
- https://code.claude.com/docs/en/agent-sdk/streaming-output
- https://code.claude.com/docs/en/agent-sdk/cost-tracking

Some behaviour was confirmed by reading the installed package (`types.py`,
`_internal/transport/subprocess_cli.py`), not only the docs.

The options shared by all modules and the loop over `query()` are in `shared/agent.py`.

## How to run
Once: install [uv](https://docs.astral.sh/uv/), run `uv sync`, then copy `.env.example`
to `.env` and add your API key.

```
uv run --env-file .env python -m 00_setup.src.hello
```

Shape of the output (values differ on every run):
```
[SystemMessage:init] model=claude-sonnet-5-5 apiKeySource=ANTHROPIC_API_KEY tools=0 mcp_servers=0 non_builtin_plugins=0
[SystemMessage:status]

<reply text, appearing piece by piece>
[AssistantMessage] blocks: TextBlock
[ResultMessage] subtype=success turns=1
  <model>: input=<n> output=<n> cache_read=<n> cache_write=<n>
  estimated cost: $<amount>
```
You may also see other message types printed by name, such as a thinking block on some
models. If you have a claude.ai login on the machine, a warning that "claude.ai connectors are
disabled" is expected: it shows the API key took precedence.

Tests: `uv run pytest` (offline, free). Live: `uv run --env-file .env pytest -m live`.

## Exercises
1. **Easy.** Change the system prompt so the agent answers for a non-technical executive.
   Compare input and output tokens before and after.
2. **Medium.** Print the time to the first text delta and the total `duration_ms`.
3. **Hard.** Run with `max_budget_usd=0.0001`. Catch the failure and print a message a
   customer could understand. Check what the ledger recorded.

Tasks: [exercises/](exercises/README.md). Answers: [solutions/](solutions/README.md).

## Field questions
**"How do we know it isn't using someone's personal account?"**
The run refuses to start without `ANTHROPIC_API_KEY`, and the init message reports
`apiKeySource`. Settings, saved memory notes and MCP servers from the machine are switched
off, and the live test checks that no plugin from the machine loaded. Managed policy settings
and the global Claude config file are still read.

**"What stops a runaway bill?"**
A per-run cap (`max_budget_usd`) and a daily ledger. Both work on client-side estimates,
and a run can overshoot slightly, so the real backstop is a limit on the API account.

**"Can we use our own cloud provider?"**
The SDK docs describe Amazon Bedrock and Google Vertex AI, selected by environment
variables. This module has only been built for an Anthropic API key, and its key check
would need to change.

## Gotchas and trade-offs
- `setting_sources=[]` is not full isolation. An earlier build of this module still passed
  saved memory notes to the model. See
  [what it does not control](https://code.claude.com/docs/en/agent-sdk/claude-code-features).
- `.env` is **not** loaded by the SDK. `uv run --env-file` does it here.
- Leaving `setting_sources` unset loads your own Claude settings into the run.
- `allowed_tools` auto-approves tools; it does not restrict them. Use `tools` for that.
- The bundled CLI still loads its own built-in plugins, and `ResultMessage` may list a
  second, smaller model used in the background. Its cost is included in the estimate.
- Run from inside a Claude Code session, the agent inherits that session's `CLAUDE*`
  environment variables. Use a plain terminal.
- A failed run yields a `ResultMessage` and then raises, so record cost on the message.
- The daily ledger is a local file with no lock. Deleting it resets the day's total.
- The bundled CLI may keep session transcripts in your home folder. They are outside this
  repo; never copy them in.
