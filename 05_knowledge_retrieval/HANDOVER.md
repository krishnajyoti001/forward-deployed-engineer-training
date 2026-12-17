# Handover: handbook question answering

## What it does
Finds the closest handbook passages with a local vector database, asks the model to answer
from them, and shows the answer only if a quote can be checked.

## Run
`uv run --env-file .env python -m 05_knowledge_retrieval.src.ask "question"`

## Looking after it
- Add or edit `.md` files in `data/docs/`. The index rebuilds on the next run.
- Each file needs a title, a status line, then `##` sections.
- The index lives in `outputs/chroma/` and can be deleted at any time.

## Known limits
- A checked quote proves the words exist, not that they answer the question. Spot-check.
- Nothing stops a superseded or contractor document being quoted. The model is told to
  prefer current employee rules; code does not enforce it.
- Everyone sees every document. Add access rules before using real material.

## Open with the customer
Who owns each document, who removes old versions, and who reviews withheld answers.
