# 06 · Multi-agent: a team that drafts, and code that decides

## Concept
One **orchestrator** agent hands parts of a job to **subagents**, each with its own
instructions and tools. A subagent starts with a blank context and returns only its final
report. That keeps roles focused and narrows what each one can do. It also costs more, so
compare it with a single agent before choosing it.

## Customer scenario (fictional)
See [CUSTOMER_BRIEF.md](CUSTOMER_BRIEF.md). The data is synthetic.

## Architecture
```mermaid
flowchart TD
    topic[topic] --> lead[Orchestrator]
    lead -->|1| res[researcher<br/>search only]
    lead -->|2 notes| build[builder<br/>no tools]
    lead -->|3 notes + draft| rev[reviewer<br/>no tools]
    rev -.->|REVISE, once| build
    res --> docs[(handbook<br/>from module 05)]
    lead --> check{code: real quote,<br/>current document,<br/>review passed?}
    check --> out[outputs/faq.md]
```

## SDK features used
`claude-agent-sdk` **0.2.198** (bundled CLI 2.1.351), model set in `shared/config.py`.

| Feature | Why |
|---|---|
| `agents` + `AgentDefinition` | The three roles, each with its own prompt, tools, model and `maxTurns` |
| `tools=["Agent"]`, `allowed_tools=["Agent(researcher)", …]` | The orchestrator can delegate, and nothing else runs unasked |
| `PreToolUse` hook with `agent_type`, `on_failure="block"` | Only the researcher may search |
| Message stream, `TaskNotificationMessage.usage` | Code reads what the team really did, and tokens per role |
| `output_format`, `max_turns`, `max_budget_usd` | Typed result; the budget covers subagents too |
| `env` settings | No nested, built-in, forked or background subagents |

Docs (read 2026-12-17):
- https://code.claude.com/docs/en/agent-sdk/subagents
- https://code.claude.com/docs/en/agent-sdk/hooks
- https://code.claude.com/docs/en/env-vars
- https://code.claude.com/docs/en/agent-sdk/structured-outputs

## How to run
```
uv run --env-file .env python -m 06_multi_agent.src.team "booking business travel and staying in hotels"
```
Output from one run (wording and path differ between runs):
```
  -> researcher
  -> builder
  -> reviewer
  -> builder
  -> reviewer
  estimated cost: $0.1107
  subagent tokens (total): {'researcher': 5634, 'builder': 4977, 'reviewer': 5557}
## How far ahead do I need to book business travel?
Book through the travel desk at least 10 days ahead.
- travel-booking.md: "Book through the travel desk at least 10 days ahead."
...
Dropped, no checkable current quote: ['What about hotel cancellation or receipts?']
```

One agent against the team, one run each:
```
uv run --env-file .env python -m 06_multi_agent.src.compare
```
| Setup | Entries kept | Dropped | Review | Seconds | Estimated cost |
|---|---|---|---|---|---|
| One agent | 5 | 0 | none | 9 | $0.018 |
| Team | 6 | 0 | passed | 39 | $0.091 |

**Here the team was not worth it:** about five times the cost and four times the wait for a
similar page. One run each proves nothing about quality; module 08 measures that properly.

Tests: `uv run pytest` (offline). Live: `uv run --env-file .env pytest 06_multi_agent -m live`.

## Exercises
1. **Easy.** Put the dropped questions in the saved file.
2. **Medium.** Catch an answer whose number is not in its quote.
3. **Hard.** Enforce "one revision" in code.

Details: [exercises/](exercises/README.md). Answers: [solutions/](solutions/README.md).

## Field questions
**"Is more agents more accurate?"**
Not by itself. It gives separate roles and permissions. Whether answers improve has to be
measured on your own examples.

**"Can the reviewer replace our sign-off?"**
No. It is the same model reading the same notes. It can share the builder's mistake and it
never sees the handbook.

**"What stops it running up a bill?"**
A spend cap for the whole run, subagents included, a turn limit, and no subagents of
subagents. The cap is checked against the SDK's estimate, not your invoice.

## Gotchas and trade-offs
Seen while building this, with the versions above:
- Subagents ran in the background even with `background=False`, and the session started
  again as each reported. `CLAUDE_CODE_DISABLE_BACKGROUND_TASKS=1` gave one session.
- A custom tool server is shared, so the orchestrator saw the search tool too. Hence the hook.
- `tools=[]` gives a subagent no tools. Leaving `tools` out gives it every tool.
- A little `claude-haiku-5-5` use appears in the cost lines although every role is set to
  Sonnet. We have not confirmed what makes those calls.
- A subagent knows only what the orchestrator puts in its prompt. A shortened hand-over
  silently loses facts.
