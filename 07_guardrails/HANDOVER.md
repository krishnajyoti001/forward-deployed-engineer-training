# Handover: handbook editing with approval

## What it does
Copies the handbook to `outputs/handbook`, lets the agent propose edits to the copy, asks
you about each one, and lists what really changed.

## Run
`uv run --env-file .env python -m 07_guardrails.src.guard "what to change"`

## Looking after it
- Hard limits are in `Guard.blocked`; the question you are asked is in `Guard.approve`.
- Decisions are appended to `outputs/audit.jsonl`.
- Each run starts from a fresh copy, so **earlier approved edits are discarded**.

## Known limits
- The audit log is a plain local file. It does not say which person answered, and anyone
  with access can change it.
- Publishing the edited copy back to the real documents is not built.
- One person at one terminal. Approvals by web or chat need a different front end.
- The preview is worked out by our code. The final list of changed files is the fact.

## Open with the customer
Who may approve, who publishes the result, and how long the record is kept.
