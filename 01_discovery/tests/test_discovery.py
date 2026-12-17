"""Offline tests use a fake query(). The one live test is opt-in and costs money."""

import asyncio
import importlib

import pytest
from claude_agent_sdk import ResultMessage

from shared import agent, spend

discovery = importlib.import_module("01_discovery.src.discovery")


def sample(quote="Refunds. Only Dana can approve a refund"):
    return {
        "problem_summary": "Slow replies.",
        "requirements": [{"statement": "No refund promises", "priority": "must", "quote": quote}],
        "success_criteria": ["Weekend enquiries answered before Monday"],
        "risks": [{"description": "Stale stock sheet.", "mitigation": "Human check."}],
        "open_questions": ["Do replies need approval?"],
    }


@pytest.fixture
def offline(tmp_path, monkeypatch):
    monkeypatch.setattr(spend, "LEDGER", tmp_path / "spend.json")
    monkeypatch.setattr(discovery, "REPORT", tmp_path / "discovery.md")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "fake-not-a-key")

    def fake_output(structured_output):
        async def query(prompt, options):
            yield ResultMessage(
                subtype="success", duration_ms=1, duration_api_ms=1, is_error=False,
                num_turns=2, session_id="fake", total_cost_usd=0.02,
                structured_output=structured_output,
            )

        monkeypatch.setattr(agent, "query", query)

    return fake_output


def check(quote):
    transcript = discovery.TRANSCRIPT.read_text(encoding="utf-8")
    return discovery.unsupported(discovery.Discovery.model_validate(sample(quote)), transcript)


def test_real_quote_passes_despite_case_and_spacing():
    assert check("only dana   can approve a refund.") == []


@pytest.mark.parametrize("quote", ["Customers must get a refund in a day", "", "the", "Answered correctly."])
def test_invented_or_trivial_quote_is_flagged(quote):
    assert len(check(quote)) == 1


def test_run_writes_report_and_records_cost(offline):
    offline(sample("Refunds are always automatic here"))
    found, bad, _ = asyncio.run(discovery.run())
    report = discovery.REPORT.read_text(encoding="utf-8")
    assert len(bad) == 1 and "[unsupported: quote not found or too short]" in report
    assert "## Open questions" in report and "Do replies need approval?" in report
    assert sum(spend._load().values()) == pytest.approx(0.02)


def test_missing_structured_output_stops_the_run(offline):
    offline(None)
    with pytest.raises(SystemExit, match="no structured output"):
        asyncio.run(discovery.run())
    assert not discovery.REPORT.exists()


def test_options_ask_for_the_schema_and_stay_isolated():
    options = discovery.build_options(0.25)
    assert options.output_format["schema"]["required"][0] == "problem_summary"
    assert options.tools == [] and options.setting_sources == []


@pytest.mark.live
def test_live_run(tmp_path, monkeypatch):
    monkeypatch.setattr(discovery, "REPORT", tmp_path / "discovery.md")
    found, bad, result = asyncio.run(discovery.run())
    assert result.subtype == "success"
    assert found.problem_summary and found.requirements and found.success_criteria
    assert found.risks and found.open_questions
    # The model may misquote now and then. What we promise is that the report says so.
    report = discovery.REPORT.read_text(encoding="utf-8")
    assert report.count("[unsupported:") == len(bad)
