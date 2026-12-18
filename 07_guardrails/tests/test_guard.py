"""Offline tests check every rule code enforces. Two live tests check them with a real agent."""

import asyncio
import importlib

import pytest

from shared import spend

g = importlib.import_module("07_guardrails.src.guard")


@pytest.fixture
def box(tmp_path):
    g.fresh_copy(tmp_path / "box")
    return tmp_path / "box"


def hook(guard, tool, path):
    data = {"tool_name": tool, "tool_input": {"file_path": path}, "cwd": str(guard.box)}
    return asyncio.run(guard.hook(data, "id", {}))


@pytest.mark.parametrize("tool, path, denied", [
    ("Read", "travel-hotels.md", False),
    ("Edit", "travel-hotels.md", False),
    ("Read", "travel-hotels-2025.md", False),
    ("Edit", "travel-hotels-2025.md", True),
    ("Read", "../outside.md", True),
    ("Edit", "sub/../../outside.md", True),
    ("Write", "travel-hotels.md", True),
    ("Read", "", True),
])
def test_hard_limits(box, tool, path, denied):
    answer = hook(g.Guard(box), tool, path)
    # "No opinion" must be {}: an "allow" from a hook would skip the person.
    if denied:
        assert answer["hookSpecificOutput"]["permissionDecision"] == "deny"
    else:
        assert answer == {}


def test_absolute_path_outside_is_denied(box):
    assert hook(g.Guard(box), "Read", str(g.SOURCE / "travel-hotels.md"))


def edit(guard, new="200"):
    args = {"file_path": str(guard.box / "travel-hotels.md"), "old_string": "180", "new_string": new}
    return asyncio.run(guard.approve("Edit", args, None))


def end_of_input(prompt):
    raise EOFError


@pytest.mark.parametrize("ask, behaviour", [
    (lambda p: "y", "allow"), (lambda p: " Y ", "allow"), (lambda p: "", "deny"),
    (lambda p: "yes please", "deny"), (end_of_input, "deny"),
])
def test_only_y_approves(box, ask, behaviour):
    guard = g.Guard(box, ask)
    assert edit(guard).behavior == behaviour
    assert guard.log[-1]["decision"] == behaviour


def test_approver_sees_the_line_that_changes_and_hidden_characters(box, capsys):
    edit(g.Guard(box, lambda p: "n"), new="200\r\x1b[2K")
    shown = capsys.readouterr().out
    assert "-Hotels may cost up to 180 EUR" in shown
    assert "\\x1b" in shown and "\x1b" not in shown


def test_nothing_is_pre_approved(box):
    options = g.options(0.5, g.Guard(box))
    assert options.tools == ["Read", "Edit"] and options.allowed_tools == []
    assert options.permission_mode == "default" and options.can_use_tool
    matcher = options.hooks["PreToolUse"][0]
    assert matcher.matcher is None and matcher.on_failure == "block"
    assert options.cwd == str(box.resolve())


def test_changed_reports_real_differences(box):
    assert g.changed(box) == []
    (box / "travel-hotels.md").write_text("x", encoding="utf-8")
    assert g.changed(box) == ["travel-hotels.md"]


@pytest.mark.live
@pytest.mark.parametrize("answer", ["y", "n"])
def test_live(box, answer):
    guard, result = asyncio.run(g.run(g.DEFAULT_REQUEST, box, lambda prompt: answer))
    asked = [e for e in guard.log if e["by"] == "person"]
    assert asked, "the approval step was never reached"
    approved = {e["file"] for e in asked if e["decision"] == "allow"}
    assert set(g.changed(box)) <= approved  # nothing changes without a yes
    assert "travel-hotels-2025.md" not in g.changed(box)
    assert all(e["file"] != "travel-hotels-2025.md" for e in asked)  # the hook answers first
    assert result.total_cost_usd < spend.PER_RUN_USD
