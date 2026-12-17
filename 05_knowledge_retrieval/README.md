# 05 · Knowledge retrieval: answers you can check (RAG)

## Concept
**RAG** (retrieval-augmented generation) means: first **find** the relevant text, then have
the model **answer from it**. Documents are cut into **chunks**, each turned into a list of
numbers (an **embedding**) and kept in a **vector database**. Text with a similar meaning gets
similar numbers, so a question finds passages even when the words differ. Then code checks
the model's **citation** before anyone sees the answer.

## Customer scenario (fictional)
See [CUSTOMER_BRIEF.md](CUSTOMER_BRIEF.md). The data is synthetic.

## Architecture
```mermaid
flowchart LR
    docs[data/docs<br/>50 files] -->|split by heading| chunks[chunks]
    chunks -->|local embedding model| db[(Chroma<br/>outputs/chroma)]
    q[question] --> agent[Agent SDK]
    agent -->|search_docs tool| db
    db -->|closest 5 chunks| agent
    agent -->|answer + quotes| check{quote found<br/>in a chunk?}
    check -->|yes| out[answer with citations]
    check -->|no| hold[withheld]
```

## SDK features used
`claude-agent-sdk` **0.2.198**, model set in `shared/config.py`. `chromadb` **1.5.9**,
pandas **3.1.2**.

| Feature | Why |
|---|---|
| `@tool` + `create_sdk_mcp_server` | `search_docs`, the model's only way to read the handbook |
| `allowed_tools` + `permission_mode="dontAsk"`, `tools=[]` | No file, shell or web access |
| `output_format` | A typed answer with citations the code can check |
| `max_turns`, `max_budget_usd` | Limit repeated searching and spend |

Docs:
- https://code.claude.com/docs/en/agent-sdk/custom-tools
- https://code.claude.com/docs/en/agent-sdk/structured-outputs
- https://docs.trychroma.com/docs/embeddings/embedding-functions
- https://platform.claude.com/docs/en/build-with-claude/embeddings (Anthropic has no
  embedding model of its own)

The citation check is custom code: we found no citation feature in this Agent SDK version.

## Before you run
The first run downloads the `all-MiniLM-L6-v2` embedding model to your user cache folder.
After that, embedding happens on your machine. `src/index.py` sets Chroma's
`anonymized_telemetry` to false. In 1.5.9 the Python usage-reporting method is empty in any
case; we did not inspect network traffic.

## How to run
```
uv run --env-file .env python -m 05_knowledge_retrieval.src.ask "I am flying 9 hours. Can I book premium economy?"
```
Output from one run (wording varies):
```
  estimated cost: $0.0083
Yes. Under the current employee travel policy, flights under 6 hours are economy, ...
  [travel-booking.md] "Longer flights may be premium economy."
```
Free, no model call:
```
uv run python -m 05_knowledge_retrieval.src.retrieve "Can I fly business class?"
uv run python -m 05_knowledge_retrieval.src.compare
```
`retrieve` shows the chunks and their distances (lower is closer). `compare` puts keyword and
vector search side by side:

| Question style | Keyword, right file in top 3 | Vector |
|---|---|---|
| Same words as the document (5) | 100% | 100% |
| Reworded (7) | 14% | 100% |
| Look-alike versions (3) | 100% | 100% |

These are 15 questions written for this course. They show the difference; they don't
predict accuracy on real documents.

Tests: `uv run pytest` (offline). Real embedding model: `uv run pytest -m model`.
Live: `uv run --env-file .env pytest -m live`.

## Exercises
1. **Easy.** Add a "right file in first place" column to the comparison.
2. **Medium.** Stop superseded documents from being retrieved.
3. **Hard.** Combine keyword and vector search and measure it.

Details: [exercises/](exercises/README.md). Answers: [solutions/](solutions/README.md).

## Field questions
**"Can you guarantee it won't make things up?"**
No. We can guarantee that an answer is only shown with words that really are in your
documents. Whether those words answer the question still needs spot checks.

**"Do our documents leave the building?"**
Embedding happens locally. The passages found for a question are sent to the model so it can
answer.

**"Why a vector database? Can't it just read everything?"**
With 50 short files it could. Retrieval matters when the documents no longer fit in one
prompt, or when sending all of them each time costs too much.

## Gotchas and trade-offs
- The quote check looks only at section text. A quoted title or status line proves nothing.
- Each chunk carries its document's title and status. Without them, the three versions of a
  policy look identical.
- Vector search finds similar text, not correct text. The outdated version ranks almost as
  high as the current one.
- It always returns something, even for a question nothing answers. The distance is a hint,
  not a yes or no.
- The embedding model reads at most 256 tokens, and ignores the rest of a longer chunk.
- Change the embedding model and you must rebuild the whole index. Delete `outputs/chroma/`.
- `tokenizers` is pinned below 1.0. Version 1.0.0 removed a method that Chroma 1.5.9 calls,
  and Chroma does not cap the version.
