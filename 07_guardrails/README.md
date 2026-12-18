# 07 · Guardrails: hard limits and a person's yes

## Concept
A **guardrail** is a rule the model cannot talk its way past, because code enforces it.
**Permissions** decide which tools run freely and which need asking. A **hook** is your own
code that runs before a tool call and can block it. An **approval gate** pauses a write until
a person says yes. A prompt guides behaviour; these three limit it.

## Customer scenario (fictional)
See [CUSTOMER_BRIEF.md](CUSTOMER_BRIEF.md). The data is synthetic.

## Architecture
```mermaid
flowchart TD
    req[change request] --> agent[Agent SDK<br/>Read and Edit only]
    agent -->|tool call| hook{hook: inside the copy?<br/>not superseded?}
    hook -->|no| block[blocked, nobody is asked]
    hook -->|read| files[(outputs/handbook)]
    hook -->|edit| person{person types y?}
    person -->|no| refuse[refused]
    person -->|yes| files
    hook --> log[outputs/audit.jsonl]
    person --> log
```

## SDK features used
`claude-agent-sdk` **0.2.198** (bundled CLI 2.1.351), model set in `shared/config.py`.

| Feature | Why |
|---|---|
| `tools=["Read", "Edit"]` | No shell, web or new files |
| `can_use_tool` + `PermissionResultAllow` / `Deny` | The approval gate |
| `permission_mode="default"`, no `allowed_tools` | So that edits reach the gate |
| `PreToolUse` hook, `on_failure="block"` | Hard limits, on every tool call |
| `cwd` | Points the agent at the copy |

Docs (read 2026-12-18):
- https://code.claude.com/docs/en/agent-sdk/permissions
- https://code.claude.com/docs/en/agent-sdk/user-input
- https://code.claude.com/docs/en/agent-sdk/hooks

## How to run
```
uv run --env-file .env python -m 07_guardrails.src.guard
```
It shows each change and waits for you. Output from one run, answered `y` (wording varies):
```
--- travel-hotels.md
+++ travel-hotels.md
-Hotels may cost up to 180 EUR a night in capital cities and 130 EUR elsewhere.
+Hotels may cost up to 200 EUR a night in capital cities and 130 EUR elsewhere.
Apply this change? [y/N] y
  BLOCKED Edit: superseded documents are read-only
  estimated cost: $0.0150
  person: allow travel-hotels.md
  hook: deny travel-hotels-2025.md superseded documents are read-only
Files changed in outputs/handbook: ['travel-hotels.md']
```
The default request deliberately asks for a change to an outdated document.

Tests: `uv run pytest` (offline). Live: `uv run --env-file .env pytest 07_guardrails -m live`
(two runs, one answering yes and one no).

## Exercises
1. **Easy.** Make contractor documents read-only too.
2. **Medium.** Block any edit that raises a number by more than half.
3. **Hard.** Add "approve all further edits to this file".

Details: [exercises/](exercises/README.md). Answers: [solutions/](solutions/README.md).

## Field questions
**"Can't we just tell it in the prompt not to touch old files?"**
You can, and it usually complies. "Usually" is not a control. The hook refuses whatever the
model was told or persuaded to do.

**"Will people not just press y every time?"**
They might. Ask only about things worth reading, show the change in context, and block what
must never happen instead of asking about it.

**"What if the approver is away?"**
Here the run waits, and with no terminal it refuses. For long waits the SDK has a hook
decision, `defer`, to stop and resume later. We have not used it here.

## Gotchas and trade-offs
Each of these silently removes or weakens the gate:
- A tool listed in `allowed_tools` is approved without calling `can_use_tool`.
- `permission_mode="dontAsk"` refuses without calling it. Modules 03 to 06 use that mode.
- A hook that returns `allow` skips the approval. Return `{}` when you have no objection.
- Without `on_failure="block"`, a crashing hook may let the call through.

Also:
- Reads outside the folder are a risk too, so the hook checks `Read` as well as `Edit`.
- Text from the model is cleaned before it is shown. Terminal control codes could otherwise
  hide part of a change from the approver.
- The docs' Python example sends a streamed prompt as a workaround. A plain string worked
  for us in 0.2.198.
- In our probe the CLI refused an edit of a file it had not read, before asking anyone.
