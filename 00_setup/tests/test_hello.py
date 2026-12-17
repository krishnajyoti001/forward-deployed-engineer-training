"""Offline tests use a fake query(). The one live test is opt-in and costs money."""

import asyncio
import importlib

import pytest
from claude_agent_sdk import ResultError, ResultMessage, StreamEvent, SystemMessage

from shared import agent, spend
from shared.config import DEFAULT_MODEL

hello = importlib.import_module("00_setup.src.hello")  # folder names start with a digit


def result_message(**overrides):
    fields = dict(
        subtype="success", duration_ms=1, duration_api_ms=1, is_error=False,
        num_turns=1, session_id="fake", total_cost_usd=0.01,
    )
    return ResultMessage(**{**fields, **overrides})


def text_delta(text):
    event = {"type": "content_block_delta", "delta": {"type": "text_delta", "text": text}}
    return StreamEvent(uuid="u", session_id="fake", event=event)


@pytest.fixture
def offline(tmp_path, monkeypatch):
    monkeypatch.setattr(spend, "LEDGER", tmp_path / "spend.json")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "fake-not-a-key")

    def fake_query(*messages, error=None):
        async def query(prompt, options):
            for message in messages:
                yield message
            if error:
                raise error

        monkeypatch.setattr(agent, "query", query)

    return fake_query


def test_options_are_isolated_and_capped():
    options = hello.build_options(0.25)
    assert options.model == DEFAULT_MODEL
    assert options.tools == [] and options.setting_sources == []
    assert options.env["CLAUDE_CODE_DISABLE_AUTO_MEMORY"] == "1"
    assert options.strict_mcp_config and options.max_budget_usd == 0.25


def test_extra_env_keeps_auto_memory_off():
    env = agent.isolated_options(0.1, env={"X": "1"}).env
    assert env == {"CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1", "X": "1"}


def test_init_line_counts_only_plugins_from_the_machine():
    plugins = [{"name": "a", "path": "builtin"}, {"name": "b", "path": "some/dir"}]
    init = SystemMessage(subtype="init", data={"plugins": plugins})
    assert "non_builtin_plugins=1" in hello.describe(init)


def test_run_streams_text_and_records_cost(offline, capsys):
    init = SystemMessage(subtype="init", data={"apiKeySource": "ANTHROPIC_API_KEY"})
    offline(init, text_delta("Hel"), text_delta("lo"), result_message())
    asyncio.run(hello.run())
    out = capsys.readouterr().out
    assert "apiKeySource=ANTHROPIC_API_KEY" in out and "Hello" in out and "$0.0100" in out
    assert spend.remaining_budget() == spend.PER_RUN_USD
    assert sum(spend._load().values()) == pytest.approx(0.01)


def test_cost_is_recorded_even_when_the_run_fails(offline):
    offline(result_message(subtype="error_max_budget_usd", is_error=True), error=RuntimeError("boom"))
    with pytest.raises(RuntimeError):
        asyncio.run(hello.run())
    assert sum(spend._load().values()) == pytest.approx(0.01)


def test_refuses_to_run_without_a_key(offline, monkeypatch):
    offline(result_message())
    monkeypatch.delenv("ANTHROPIC_API_KEY")
    with pytest.raises(SystemExit, match="ANTHROPIC_API_KEY"):
        asyncio.run(hello.run())


def test_refuses_to_run_over_the_daily_cap(offline):
    offline(result_message())
    spend.record_spend(spend.PER_DAY_USD)
    with pytest.raises(SystemExit, match="Daily spend cap"):
        asyncio.run(hello.run())


def test_main_explains_a_budget_failure(offline):
    subtype = "error_max_budget_usd"
    offline(result_message(subtype=subtype, is_error=True), error=ResultError("stopped", {"subtype": subtype}))
    with pytest.raises(SystemExit, match=subtype):
        hello.main()


@pytest.mark.live
def test_live_run(capsys):
    result = asyncio.run(hello.run("Reply with the single word: ready"))
    assert result.subtype == "success" and not result.is_error
    assert result.total_cost_usd <= spend.PER_RUN_USD
    # The isolation claim: right credential, nothing loaded from this machine.
    init = capsys.readouterr().out
    assert f"model={DEFAULT_MODEL} " in init
    assert "apiKeySource=ANTHROPIC_API_KEY" in init
    assert "tools=0 mcp_servers=0 non_builtin_plugins=0" in init
