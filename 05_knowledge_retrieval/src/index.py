"""The retrieval half of RAG: cut documents into chunks, embed them, find the closest ones."""

import hashlib
from pathlib import Path

import chromadb
from chromadb.config import Settings

MODULE = Path(__file__).resolve().parent.parent
DOCS = MODULE / "data" / "docs"
STORE = MODULE.parent / "outputs" / "chroma"  # git-ignored; safe to delete


def chunks(docs: Path = DOCS) -> list[dict]:
    """One chunk per '## ' section. The embedding model reads at most 256 tokens, so keep them short."""
    out = []
    for path in sorted(docs.glob("*.md")):
        head, *sections = path.read_text(encoding="utf-8").split("\n## ")
        title, status = head.strip().splitlines()[:2]
        for number, section in enumerate(sections):
            heading, _, body = section.partition("\n")
            out.append({
                "id": f"{path.name}#{number}",
                "file": path.name,
                # Title and status travel with every chunk, or look-alike versions cannot be told apart.
                "text": f"{title.lstrip('# ')}\n{status}\n{heading}\n{body.strip()}",
            })
    return out


def open_client() -> chromadb.ClientAPI:
    # The setting defaults to on. In 1.5.9 the Python sender is empty, but be explicit.
    return chromadb.PersistentClient(path=str(STORE), settings=Settings(anonymized_telemetry=False))


def build_index(client: chromadb.ClientAPI, items: list[dict], name: str = "handbook", **embedding):
    """The collection for these chunks, embedded again only when a document has changed."""
    digest = hashlib.sha256("".join(c["id"] + c["text"] for c in items).encode()).hexdigest()
    options = dict(name=name, configuration={"hnsw": {"space": "cosine"}}, **embedding)
    collection = client.get_or_create_collection(metadata={"digest": digest}, **options)
    if (collection.metadata or {}).get("digest") != digest:
        client.delete_collection(name)
        collection = client.get_or_create_collection(metadata={"digest": digest}, **options)
    if collection.count() < len(items):
        collection.upsert(
            ids=[c["id"] for c in items],
            documents=[c["text"] for c in items],
            metadatas=[{"file": c["file"]} for c in items],
        )
    return collection


def search(collection, question: str, k: int = 5) -> list[dict]:
    found = collection.query(query_texts=[question], n_results=k)
    return [
        {"file": meta["file"], "text": text, "distance": distance}  # 0 means same direction
        for meta, text, distance in zip(found["metadatas"][0], found["documents"][0], found["distances"][0])
    ]
