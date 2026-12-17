"""Offline tests use stand-in embeddings, so they need no model download and no API.

One test runs the real embedding model (free, but downloads it once) and one calls the API.
"""

import asyncio
import importlib

import chromadb
import pytest
from chromadb.api.types import EmbeddingFunction
from chromadb.config import Settings
from claude_agent_sdk import ResultMessage

from shared import agent, spend

ask = importlib.import_module("05_knowledge_retrieval.src.ask")
index = importlib.import_module("05_knowledge_retrieval.src.index")
make_docs = importlib.import_module("05_knowledge_retrieval.src.make_docs")
compare = importlib.import_module("05_knowledge_retrieval.src.compare")

WORDS = ["leave", "hotel", "password"]


class CountWords(EmbeddingFunction):
    """A toy embedding: one number per word of interest."""

    def __init__(self):
        pass

    def __call__(self, input):
        return [[text.lower().count(word) + 0.01 for word in WORDS] for text in input]

    @staticmethod
    def name():
        return "count-words"

    def get_config(self):
        return {}

    @staticmethod
    def build_from_config(config):
        return CountWords()


def memory_client():
    return chromadb.EphemeralClient(settings=Settings(anonymized_telemetry=False))


def test_committed_documents_match_the_generator():
    on_disk = {p.name: p.read_text(encoding="utf-8") for p in index.DOCS.glob("*.md")}
    assert on_disk == make_docs.make()
    assert len(on_disk) == 50


def test_every_chunk_carries_title_and_status():
    items = index.chunks()
    assert len({c["id"] for c in items}) == len(items) > 100
    assert all("Status:" in c["text"] for c in items)
    assert max(len(c["text"].split()) for c in items) < 100  # well under the model's limit


def test_index_returns_closest_and_rebuilds_after_a_change():
    client = memory_client()
    items = [{"id": "a#0", "file": "a", "text": "hotel hotel"}, {"id": "b#0", "file": "b", "text": "password"}]
    build = lambda chosen: index.build_index(client, chosen, name="toy", embedding_function=CountWords())
    assert index.search(build(items), "hotel", k=1)[0]["file"] == "a"
    assert build(items[:1]).count() == 1  # the removed document is gone


# The real chunk layout: title, status, heading, body.
SEEN = [{
    "file": "leave-annual.md",
    "text": "Annual leave\nStatus: current. Applies to: employees.\nAllowance\nYou get 25 days of paid annual leave.",
}]


def answer(file="leave-annual.md", quote="25 days of paid annual leave", found=True):
    return ask.Answer(found=found, answer="25 days.", citations=[ask.Citation(file=file, quote=quote)])


def test_checked_quote_lets_the_answer_through():
    text, citations = ask.decide(answer(), SEEN)
    assert text == "25 days." and len(citations) == 1


@pytest.mark.parametrize("bad", [
    {"quote": "you get 30 days of leave"},  # invented
    {"file": "leave-sick.md"},  # real words, wrong file
    {"quote": "25 days"},  # too short to prove anything
    {"quote": "Status: current. Applies to: employees."},  # real words that prove nothing
])
def test_answer_without_a_checked_quote_is_withheld(bad):
    assert ask.decide(answer(**bad), SEEN) == (ask.WITHHELD, [])


def test_run_warns_about_a_dropped_citation(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(spend, "LEDGER", tmp_path / "spend.json")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "fake-not-a-key")
    mixed = answer()
    mixed.citations.append(ask.Citation(file="leave-annual.md", quote="you get 99 days of leave"))

    async def query(prompt, options):
        yield ResultMessage(
            subtype="success", duration_ms=1, duration_api_ms=1, is_error=False,
            num_turns=2, session_id="fake", total_cost_usd=0.01,
            structured_output=mixed.model_dump(),
        )

    monkeypatch.setattr(agent, "query", query)
    # The fake model never searches, so hand the check the passage it would have seen.
    monkeypatch.setattr(ask, "decide", lambda found, seen, real=ask.decide: real(found, SEEN))
    asyncio.run(ask.run("How much leave?", collection=None))
    assert "1 citation(s) could not be checked" in capsys.readouterr().out


def test_not_found_shows_no_answer():
    assert ask.decide(answer(found=False), SEEN) == (ask.NOT_FOUND, [])


def test_keyword_baseline_ranks_by_shared_words():
    items = [{"id": "1", "file": "a", "text": "hotel rate"}, {"id": "2", "file": "b", "text": "annual leave days"}]
    assert compare.keyword_search(items, "How many leave days?", k=1) == ["b"]


@pytest.mark.model
def test_real_embeddings_find_a_paraphrase():
    collection = index.build_index(memory_client(), index.chunks(), name="real")
    files = [hit["file"] for hit in index.search(collection, "My notebook computer was stolen", k=3)]
    assert any(name.startswith("it-laptops") for name in files)


@pytest.mark.live
@pytest.mark.parametrize("question", ["How many days of annual leave do I get?", "Can I bring my dog to the office?"])
def test_live_answers_are_always_cited(question):
    collection = index.build_index(memory_client(), index.chunks(), name="live")
    text, citations, result = asyncio.run(ask.run(question, collection))
    assert result.subtype == "success"
    # Code guarantee only: an answer is shown with a checked quote, or it is one of the two refusals.
    assert citations or text in (ask.NOT_FOUND, ask.WITHHELD)
