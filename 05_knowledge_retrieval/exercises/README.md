# Exercises
All three use free commands. No model calls are needed.

## Tasks
1. **Easy.** In `src/compare.py`, add a `vector_first` column: is the right file the *first*
   hit? Print its overall share. *pandas practice:* a new column and `.mean()`.
2. **Medium.** Make `search` skip superseded documents. Look up Chroma's `where_document`
   filter. What happens to the question about the 2025 budget, and is that acceptable?
3. **Hard.** Add `hybrid_search`: take the top 10 from each method and score each file by
   the sum of `1 / (60 + rank)` (reciprocal rank fusion). Add it to the table.

## Test your change
`uv run pytest 05_knowledge_retrieval -q`, then
`uv run python -m 05_knowledge_retrieval.src.compare`

## See what you changed
`git diff 05_knowledge_retrieval`

## Keep a copy
Copy your file into `outputs/`, which git ignores, before starting over.

## Start over
`git restore 05_knowledge_retrieval/src 05_knowledge_retrieval/tests 05_knowledge_retrieval/data`
