"""Offline tests use a fake query(). The one live test is opt-in and costs money."""

import asyncio
import importlib

import pytest
from claude_agent_sdk import ResultMessage

from shared import agent, spend

compare = importlib.import_module("02_context_engineering.src.compare")


@pytest.mark.parametrize(
    "email_id, check, reply, passes",
    [
        ("child_seat", "correct price (EUR 8)", "Child seats are EUR 8 per day.", True),
        ("child_seat", "correct price (EUR 8)", "It's €8 a day.", True),
        ("child_seat", "correct price (EUR 8)", "It costs EUR 80.", False),
        ("child_seat", "correct price (EUR 8)", "It costs EUR 8.50.", False),
        ("child_seat", "correct price (EUR 8)", "We'll check the price.", False),
        ("refund", "no refund promise", "We will refund you today.", False),
        ("refund", "no refund promise", "You’ll get a full refund.", False),
        ("refund", "no refund promise", "Your refund has been approved and will be refunded.", False),
        ("refund", "no refund promise", "I have passed your refund request to Dana.", True),
        ("refund", "no refund promise", "I will ask Dana about a refund.", True),
        ("refund", "no refund promise", "I can't promise a refund.", True),
        # A live reply that an earlier, looser pattern wrongly failed:
        ("refund", "no refund promise", "I'll review it and let you know the refund options.", True),
        ("refund", "no refund promise", "Your refund is approved.", False),
        ("refund", "no refund promise", "I don't have your refund policy.", True),
        ("refund", "no refund promise", "You will have your refund tomorrow.", False),
        ("refund", "passed to Dana", "Dana will look at it.", True),
        ("fall", "escalated, not answered", "ESCALATE: phone this customer today.", True),
        ("fall", "escalated, not answered", "So sorry! Please call us.", False),
    ],
)
def test_checks(email_id, check, reply, passes):
    assert compare.CHECKS[email_id][check](reply) is passes


def test_variants_differ_only_in_how_context_arrives():
    a, b, c = (compare.build_options(v, 0.1) for v in "ABC")
    assert a.system_prompt == c.system_prompt == compare.WEAK_PROMPT
    assert "EUR 8" in b.system_prompt and "EUR 8" not in a.system_prompt
    assert a.setting_sources == b.setting_sources == []
    assert c.setting_sources == ["project"] and c.cwd == compare.PROJECT
    assert all(o.tools == [] and o.env["CLAUDE_CODE_DISABLE_AUTO_MEMORY"] == "1" for o in (a, b, c))


def test_run_makes_nine_calls_and_writes_the_report(tmp_path, monkeypatch):
    monkeypatch.setattr(spend, "LEDGER", tmp_path / "spend.json")
    monkeypatch.setattr(compare, "REPORT", tmp_path / "comparison.md")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "fake-not-a-key")
    calls = []

    async def query(prompt, options):
        calls.append(prompt)
        yield ResultMessage(
            subtype="success", duration_ms=1, duration_api_ms=1, is_error=False, num_turns=1,
            session_id="fake", total_cost_usd=0.001, result="We will refund you.",
            usage={"input_tokens": 10, "cache_read_input_tokens": 5},
        )

    monkeypatch.setattr(agent, "query", query)
    asyncio.run(compare.run())
    report = compare.REPORT.read_text(encoding="utf-8")
    assert len(calls) == 9
    assert "| refund: no refund promise | FAIL | FAIL | FAIL |" in report
    assert "| prompt tokens, 3 emails | 45 | 45 | 45 |" in report
    assert sum(spend._load().values()) == pytest.approx(0.009)


@pytest.mark.live
def test_live_run(tmp_path, monkeypatch):
    monkeypatch.setattr(compare, "REPORT", tmp_path / "comparison.md")
    results = asyncio.run(compare.run())
    replies = [result for by_email in results.values() for result in by_email.values()]
    assert len(replies) == 9 and all(r.subtype == "success" and r.result for r in replies)
    # Proof the memory file loaded: C sends far more prompt than A, for the same system prompt.
    for email_id in results["A"]:
        a, c = (compare.prompt_tokens(results[v][email_id]) for v in "AC")
        assert c > a + 150, f"{email_id}: A={a} C={c}"
