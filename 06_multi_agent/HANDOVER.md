# Handover: staff FAQ drafting team

## What it does
An orchestrator has a researcher search the handbook, a builder write the FAQ and a reviewer
check it. Code then drops any answer without a checkable quote from a current employee
document, and saves the rest to `outputs/faq.md`.

## Run
`uv run --env-file .env python -m 06_multi_agent.src.team "topic"`

## Looking after it
- The documents are module 05's `data/docs/`.
- Role instructions and permissions are all in `src/team.py`.

## Known limits
- **A person must read the draft.** A real quote does not prove the answer matches it.
- The reviewer sees only the notes, so it cannot catch what the researcher missed.
- "One revision" is a prompt instruction. Code limits turns and spend, not revisions.
- Nothing records who asked for a draft or what was changed afterwards.

## Open with the customer
Who reads drafts before publishing, and what happens to a draft that fails review.
