# Solutions

## 1. Right file in first place
In `compare`, before `return table`:
```python
table["vector_first"] = [
    search(collection, row.question, k=1)[0]["file"] == row.expected_file for row in table.itertuples()
]
```
In `main`: `print(f"Right file first: {table.vector_first.mean():.0%}")`

## 2. Skip superseded documents
In `search`, in `src/index.py`:
```python
found = collection.query(
    query_texts=[question], n_results=k, where_document={"$not_contains": "Status: superseded"}
)
```
The 2025 budget question can no longer be answered. Whether old rules should be searchable is
the customer's decision.

## 3. Hybrid search
In `src/compare.py`:
```python
def hybrid_search(collection, items: list[dict], question: str, k: int = 3) -> list[str]:
    scores: dict[str, float] = {}
    for ranking in (
        keyword_search(items, question, k=10),
        [hit["file"] for hit in search(collection, question, k=10)],
    ):
        for rank, file in enumerate(dict.fromkeys(ranking), 1):  # each file counts once
            scores[file] = scores.get(file, 0) + 1 / (60 + rank)
    return sorted(scores, key=scores.get, reverse=True)[:k]
```
In `compare`, before `return table`:
```python
table["hybrid_hit"] = [
    row.expected_file in hybrid_search(collection, items, row.question) for row in table.itertuples()
]
```
Add `"hybrid_hit"` to the `groupby` columns in `main`. Hybrid is not automatically better:
a weak keyword ranking can drag down a good vector one. Read your table.
