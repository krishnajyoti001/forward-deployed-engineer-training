"""Keyword search against vector search on labelled questions, as a pandas table. No model call."""

import re

import pandas as pd

from .index import MODULE, build_index, chunks, open_client, search

QUESTIONS = MODULE / "data" / "questions.csv"


def words(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]+", text.lower()))


def keyword_search(items: list[dict], question: str, k: int = 3) -> list[str]:
    """The naive baseline: rank chunks by how many of the question's words they contain."""
    wanted = words(question)
    ranked = sorted(items, key=lambda c: (-len(wanted & words(c["text"])), c["id"]))
    return [c["file"] for c in ranked[:k]]


def compare(collection, items: list[dict]) -> pd.DataFrame:
    table = pd.read_csv(QUESTIONS)
    table["keyword_hit"] = [
        row.expected_file in keyword_search(items, row.question) for row in table.itertuples()
    ]
    table["vector_hit"] = [
        row.expected_file in [hit["file"] for hit in search(collection, row.question, k=3)]
        for row in table.itertuples()
    ]
    return table


def main() -> None:
    items = chunks()
    table = compare(build_index(open_client(), items), items)
    print(table.to_string(index=False))
    print("\nShare of questions with the right file in the top 3, by question style:")
    print(table.groupby("style")[["keyword_hit", "vector_hit"]].mean().round(2).to_string())
    print(f"\nOverall: keyword {table.keyword_hit.mean():.0%}, vector {table.vector_hit.mean():.0%}")


if __name__ == "__main__":
    main()
