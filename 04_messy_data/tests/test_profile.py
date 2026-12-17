"""Offline tests check the code against what the generator planted. One live test, opt-in."""

import asyncio
import importlib
import json

import pytest
from claude_agent_sdk import ResultMessage

from shared import agent, spend

app = importlib.import_module("04_messy_data.src.profile_data")
profiler = importlib.import_module("04_messy_data.src.profiler")
make_data = importlib.import_module("04_messy_data.src.make_data")

PLANTED = json.loads((app.MODULE / "data" / "planted.json").read_text(encoding="utf-8"))
FRAME = profiler.load(app.EXPORT)
FACTS = profiler.profile(FRAME)
COLUMNS = {c["name"]: c for c in FACTS["columns"]}


def sample(*columns, pii=False):
    return {
        "summary": "Usable after clean-up.",
        "columns": [{"name": n, "inferred_type": "text", "contains_pii": pii, "note": ""} for n in columns],
        "plan": [{"column": None, "issue": "Duplicates.", "action": "Remove.", "needs_customer_decision": True}],
        "questions_for_customer": ["Which date format is correct?"],
    }


def test_committed_csv_matches_the_generator():
    frame, planted = make_data.make()
    assert planted == PLANTED
    assert frame.equals(FRAME)


def test_profiler_finds_what_was_planted():
    amounts = COLUMNS["amount"]["numbers"]
    assert (FACTS["rows"], FACTS["duplicate_rows"]) == (PLANTED["rows"], PLANTED["duplicate_rows"])
    assert COLUMNS["email"]["missing"] == PLANTED["missing_email"]
    assert COLUMNS["order_date"]["date_formats"]["dd/mm/yyyy"] == PLANTED["slash_dates"]
    assert amounts["currency_symbols"] == PLANTED["currency_symbols"]
    assert amounts["negative"] == PLANTED["negative_amounts"]
    assert amounts["unusually_large"] == PLANTED["large_amounts"]
    assert COLUMNS["status"]["case_or_space_variants"] == 3
    assert [c["name"] for c in FACTS["columns"] if c["pii"]] == PLANTED["pii_columns"]


def test_no_personal_value_reaches_the_prompt():
    prompt = json.dumps(FACTS)
    for name in PLANTED["pii_columns"]:
        for value in set(FRAME[name]) - {""}:
            assert value not in prompt


def test_samples_are_always_masked():
    assert profiler.samples(profiler.pd.Series(["Dana 42", "Dana 42", "$5"])) == ["Aaaa 99 (x2)", "$9 (x1)"]


def test_model_claims_are_checked_against_code():
    found = app.Assessment.model_validate(sample("country", "loyalty_tier", pii=True))
    assert app.review(FACTS, found) == (["loyalty_tier"], ["country"])


def test_run_writes_report_without_personal_values(tmp_path, monkeypatch):
    monkeypatch.setattr(spend, "LEDGER", tmp_path / "spend.json")
    monkeypatch.setattr(app, "REPORT", tmp_path / "report.md")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "fake-not-a-key")

    prompts = []

    async def query(prompt, options):
        prompts.append(prompt)
        yield ResultMessage(
            subtype="success", duration_ms=1, duration_api_ms=1, is_error=False,
            num_turns=2, session_id="fake", total_cost_usd=0.02,
            structured_output=sample("email"),
        )

    monkeypatch.setattr(agent, "query", query)
    asyncio.run(app.run())
    report = app.REPORT.read_text(encoding="utf-8")
    assert "needs customer decision" in report and "@" not in report
    # The prompt the code really sent.
    for name in PLANTED["pii_columns"]:
        assert not [value for value in set(FRAME[name]) - {""} if value in prompts[0]]


@pytest.mark.live
def test_live_assessment():
    facts, found, result = asyncio.run(app.run())
    # Only what code guarantees. How the model ranks problems is not asserted.
    assert result.subtype == "success"
    report = app.REPORT.read_text(encoding="utf-8")
    if app.review(facts, found)[0]:  # an invented column must be called out, not hidden
        assert "columns that do not exist" in report
    for column in facts["columns"]:  # the PII column of the report comes from code
        assert f"| {column['pii'] or 'not detected'} |" in report
