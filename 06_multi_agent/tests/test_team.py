"""Offline tests check the rules code enforces. One live test checks them against a real run."""

import asyncio
import importlib

import pytest
from claude_agent_sdk import AssistantMessage, ToolResultBlock, ToolUseBlock, UserMessage

from shared import spend

team = importlib.import_module("06_multi_agent.src.team")

PASSED = [("researcher", "notes"), ("builder", "draft"), ("reviewer", "Fine.\nVERDICT: PASS")]


def test_each_role_gets_only_its_tools_and_nothing_else_can_run():
    options = team.options(0.5, server={})
    assert set(options.agents) == set(team.ROLES)
    assert options.agents["researcher"].tools == [team.SEARCH]
    assert options.agents["builder"].tools == options.agents["reviewer"].tools == []
    assert all(a.model for a in options.agents.values())
    assert options.tools == ["Agent"] and options.permission_mode == "dontAsk"
    assert options.allowed_tools == ["Agent(researcher)", "Agent(builder)", "Agent(reviewer)", team.SEARCH]
    assert options.env["CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH"] == "1"
    assert options.env["CLAUDE_CODE_DISABLE_AUTO_MEMORY"] == "1"


@pytest.mark.parametrize("caller, denied", [("researcher", False), ("builder", True), (None, True)])
def test_only_the_researcher_may_search(caller, denied):
    data = {"agent_type": caller} if caller else {}  # the orchestrator has no agent_type
    answer = asyncio.run(team.only_researcher_searches(data, "id", {}))
    assert bool(answer) == denied


@pytest.mark.parametrize("reports, problem", [
    (PASSED, None),
    (PASSED[:2], "not every role reported"),
    (PASSED + [("builder", "new draft")], "the last draft was not reviewed"),
    (PASSED[:2] + [("reviewer", "VERDICT: REVISE")], "the reviewer did not pass it"),
    (PASSED[:2] + [("reviewer", "looks good")], "the reviewer did not pass it"),
])
def test_review_status(reports, problem):
    assert team.review_status(reports) == problem


def test_trace_reads_roles_and_reports_from_the_stream():
    trace = team.Trace()
    trace(AssistantMessage(model="m", content=[ToolUseBlock("t1", "Agent", {"subagent_type": "reviewer"})]))
    trace(UserMessage(content=[ToolResultBlock("t1", [{"type": "text", "text": "VERDICT: PASS"}])]))
    assert trace.reports == [("reviewer", "VERDICT: PASS")]


def test_outdated_and_invented_quotes_are_dropped():
    chunks = [c for c in team.index.chunks() if c["file"] in ("travel-booking.md", "travel-booking-2025.md")]

    def entry(question, file, quote):
        return team.Entry(question=question, answer="a", citations=[team.ask.Citation(file=file, quote=quote)])

    faq = team.Faq(entries=[
        entry("current", "travel-booking.md", "at least 10 days ahead"),
        entry("outdated", "travel-booking-2025.md", "at least 7 days ahead"),
        entry("invented", "travel-booking.md", "book whenever you like"),
    ])
    kept, dropped = team.check(faq, chunks, team.current_files())
    assert [e.question for e in kept] == ["current"]
    assert dropped == ["outdated", "invented"]
    assert "DRAFT" in team.render("t", kept, "x") and "DRAFT" not in team.render("t", kept, None)


@pytest.mark.live
def test_team_live():
    before = sum(spend._load().values())
    collection = team.index.build_index(team.index.open_client(), team.index.chunks())
    kept, _, _, result = asyncio.run(team.run(team.DEFAULT_TOPIC, collection))
    assert {c.file for e in kept for c in e.citations} <= team.current_files()
    assert result.total_cost_usd < spend.PER_RUN_USD
    assert sum(spend._load().values()) > before
