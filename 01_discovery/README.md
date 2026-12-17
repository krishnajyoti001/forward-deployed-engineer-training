# 01 · Discovery: from a messy call to a scoped problem

## Concept
Customers describe symptoms and wishes, not requirements. Discovery turns that talk into
things you can build and test. Every requirement should trace back to something the customer
said, what is unclear stays an open question, and disagreements are findings to raise early.

## Customer scenario (fictional)
See [CUSTOMER_BRIEF.md](CUSTOMER_BRIEF.md).

## Architecture
```mermaid
flowchart LR
    t[data/call_01.txt] --> app[discovery.py]
    schema[Pydantic models] -->|JSON schema| app
    app -->|query, output_format| sdk[Agent SDK]
    sdk -->|structured_output| check[validate + quote check]
    check --> report[outputs/discovery.md]
```

## SDK features used
`claude-agent-sdk` **0.2.198**, model set in `shared/config.py`.

| Feature | Why |
|---|---|
| `output_format={"type": "json_schema", "schema": ...}` | Asks for data in a fixed shape |
| `ResultMessage.structured_output` | The validated result |
| `max_turns=4` | Structured output arrives through a tool call; live runs took 2 to 3 turns |
| `ResultError` | Includes runs where no valid output was produced |

Docs: https://code.claude.com/docs/en/agent-sdk/structured-outputs

The SDK checks the **shape** of the output, not whether it is true. `unsupported()` in
`src/discovery.py` is custom code for that reason: it confirms each quote is really in the
transcript.

## How to run
```
uv run --env-file .env python -m 01_discovery.src.discovery
```
Add a file path to analyse a different transcript, such as `01_discovery/data/call_02.txt`.

Expected output (counts and cost vary between runs):
```
[ResultMessage] subtype=success turns=<n>
  <model>: input=<n> output=<n> cache_read=<n> cache_write=<n>
  estimated cost: $<amount>
<n> requirements (<n> with an unsupported quote), <n> risks, <n> open questions
Report: outputs/discovery.md
```
While building, single runs cost between about $0.016 and $0.041 by the SDK's estimate.
That is a handful of observations, not a benchmark.

Tests: `uv run pytest` (offline, free). Live: `uv run --env-file .env pytest -m live`.

## Exercises
1. **Easy.** Add an effort estimate (`S`, `M`, `L`) to each requirement and show it.
2. **Medium.** List disagreements between speakers in their own report section.
3. **Hard.** Run `call_02.txt`. Which open questions would you ask first, and what did the
   model miss? Improve the system prompt and compare.

Tasks: [exercises/](exercises/README.md). Answers: [solutions/](solutions/README.md).

## Field questions
**"How do we know it didn't make this up?"**
Each requirement carries a quote, and code checks the quote is in the transcript. That
proves the words were said, not that they mean what the statement claims. A person reviews
the report before it goes to the customer.

**"Can we feed it our real call recordings?"**
Not in this training repo, which uses synthetic data only. In a real engagement, agree first
on consent, what personal data is in the transcript, and where it may be sent.

**"Will it give the same answer twice?"**
No. Counts, wording and even which items appear can differ between runs. The schema keeps
the shape stable. Measuring quality across runs is module 08.

## Gotchas and trade-offs
- The model sometimes edits inside a quote. In one build run it wrote "it shouldn't be
  keeping those" where the transcript says "whatever this is shouldn't be keeping those".
  The check flagged it. A stricter prompt helps but cannot guarantee exact copying, so expect
  an occasional flag. The reviewer then fixes or removes that requirement.
- Quotes under three words are flagged even when real, because they are weak evidence.
- Quotes must come from a single line of the transcript.
- A requirement the model **missed** is invisible to this check.
- The transcript is untrusted input. The agent has no tools, which limits what a malicious
  line could do.
- A structured request costs more output tokens than a short chat reply.
