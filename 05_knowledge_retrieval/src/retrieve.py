"""Show what retrieval finds for a question. No model call, no cost."""

import sys

from .index import build_index, chunks, open_client, search

DEFAULT_QUESTION = "How many days of annual leave do I get?"


def main() -> None:
    question = " ".join(sys.argv[1:]) or DEFAULT_QUESTION
    collection = build_index(open_client(), chunks())
    print(f"Question: {question}\n")
    for hit in search(collection, question):
        print(f"{hit['distance']:.3f}  {hit['file']}")
        print("       " + hit["text"].replace("\n", " | ") + "\n")


if __name__ == "__main__":
    main()
