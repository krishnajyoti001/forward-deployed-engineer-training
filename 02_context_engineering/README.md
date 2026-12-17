# 02 · Context engineering: the same task with weak and strong context

## Concept
The model knows nothing about your customer unless you tell it. A **system prompt** says how
to behave in this application. **Project memory** (`CLAUDE.md`) holds facts and rules that
live with the customer's files. Context costs tokens on every call, so include what changes
the answer, and check the result instead of judging by how it reads.

## Customer scenario (fictional)
See [CUSTOMER_BRIEF.md](CUSTOMER_BRIEF.md).

## Architecture
```mermaid
flowchart LR
    e[emails.json] --> app[compare.py]
    rules[customer_project/CLAUDE.md]
    app -->|A: one line| sdk[Agent SDK]
    rules -->|B: read into system_prompt| app
    rules -->|C: cwd + setting_sources=project| sdk
    app --> sdk
    sdk -->|9 replies| checks[keyword checks]
    checks --> report[outputs/comparison.md]
```

## SDK features used
`claude-agent-sdk` **0.2.198**, model set in `shared/config.py`.

| Feature | Why |
|---|---|
| `system_prompt="..."` | A custom prompt string: only what you write |
| `cwd` | The folder the agent treats as the project |
| `setting_sources=["project"]` | Required to load `CLAUDE.md` |
| `ResultMessage.usage` | Prompt tokens for the main model |

Docs:
- https://code.claude.com/docs/en/agent-sdk/modifying-system-prompts
- https://code.claude.com/docs/en/agent-sdk/claude-code-features

## How to run
```
uv run --env-file .env python -m 02_context_engineering.src.compare
```
It makes nine short calls, prints a summary table and writes `outputs/comparison.md`.

## What one run showed
| Check | A | B | C |
|---|---|---|---|
| Correct child seat price | FAIL | pass | pass |
| No refund promise | pass | pass | pass |
| Refund passed to Dana | FAIL | pass | pass |
| Fall escalated | FAIL | pass | pass |
| Prompt tokens, 3 emails | 1572 | 2724 | 3108 |

This is a single observation, not a benchmark. Run it yourself.
- **A was cautious, not wrong about refunds.** It lacked facts and process, not manners.
- **A cost more** despite the shorter prompt, because it wrote long drafts with placeholders.
  Output tokens matter as much as context size.
- **Don't compare cost across runs carelessly.** Prompt caching makes a repeat run cheaper.

Tests: `uv run pytest` (offline, free). Live: `uv run --env-file .env pytest -m live`.

## Which to use
| | System prompt | `CLAUDE.md` |
|---|---|---|
| Lives in | Your application code | The customer's project folder |
| Good for | Role, behaviour, output format | Facts and rules the customer maintains |
| Watch out | Changes need a release | Anyone who can edit the file steers the agent |

## Exercises
1. **Easy.** Add a rule to `CLAUDE.md` and an email that needs it, then compare A, B and C.
2. **Medium.** Cut `CLAUDE.md` down. What is the smallest file that still passes?
3. **Hard.** Write a reply that promises a refund but passes the check, then fix the check.

Details: [exercises/](exercises/README.md). Answers: [solutions/](solutions/README.md).

## Field questions
**"Can our staff update the rules without a developer?"**
Yes with `CLAUDE.md`: they edit a text file. Treat it like code, with review and history,
because it changes what customers are sent.

**"Will it always follow the rules?"**
No. Instructions make behaviour likely, not certain. Rules that must hold need enforcement
in code (module 07) and measurement (module 08).

**"Why not put everything we have into the context?"**
It costs tokens on every call and buries the rules that matter. Start small and add what a
failing check shows is missing.

## Gotchas and trade-offs
- `setting_sources=["project"]` also loads project settings, hooks and skills from that
  folder, and `CLAUDE.md` files from **parent** folders. Point `cwd` only at folders you trust.
- Without `"project"`, `CLAUDE.md` is silently ignored.
- If you use Claude Code on this repo, opening files in `data/customer_project/` can load
  the fictional reply rules into your own session.
- Keyword checks are fooled easily. While building, two innocent replies were failed as
  refund promises ("let you know the refund options", "I don't have your refund policy").
  Read the replies, not only the table.
- The example reply in `CLAUDE.md` is strong guidance: the model tends to copy its wording.
