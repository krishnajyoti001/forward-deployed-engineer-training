"""Offline tests call the real tools against the real mock API, with no model involved.
The one live test is opt-in and costs money."""

import asyncio
import importlib
import urllib.error
import urllib.request

import pytest
from claude_agent_sdk import AssistantMessage, ToolResultBlock, ToolUseBlock, UserMessage

mock_api = importlib.import_module("03_tools_and_mcp.src.mock_api")
tools = importlib.import_module("03_tools_and_mcp.src.tools")
support = importlib.import_module("03_tools_and_mcp.src.support")


def call(base_url, name, args, customer="C-001"):
    """Run one tool the way the SDK would: through its handler."""
    handler = {t.name: t.handler for t in tools.build_tools(base_url, customer)}[name]
    result = asyncio.run(handler(args))
    return result["content"][0]["text"], result["is_error"]


def test_own_booking_is_returned():
    with mock_api.booking_api() as (url, _):
        text, is_error = call(url, "get_booking", {"booking_id": "B-1001"})
    assert not is_error and '"paid_eur": 36' in text


@pytest.mark.parametrize("booking_id", ["B-1002", "B-9999", "../stock"])
def test_someone_elses_booking_looks_like_a_missing_one(booking_id):
    with mock_api.booking_api() as (url, _):
        text, is_error = call(url, "get_booking", {"booking_id": booking_id})
    assert is_error and text == "No booking with that id for this customer."


def test_availability_and_unknown_item():
    with mock_api.booking_api() as (url, _):
        found = call(url, "check_availability", {"item": "child seat", "date": "2026-12-19"})
        unknown = call(url, "check_availability", {"item": "tandem", "date": "2026-12-19"})
    assert found == ('{"available": 2}', False)
    assert unknown[1] is True and "Do not guess" in unknown[0]


def test_refund_request_is_filed_only_for_own_booking():
    with mock_api.booking_api() as (url, filed):
        _, refused = call(url, "file_refund_request", {"booking_id": "B-1002", "reason": "x"})
        text, ok_error = call(url, "file_refund_request", {"booking_id": "B-1001", "reason": "rain"})
    assert refused is True and ok_error is False and "waiting for Dana" in text
    assert filed == [{"booking_id": "B-1001", "reason": "rain"}]


@pytest.mark.parametrize(
    "name, args",
    [
        ("get_booking", {"booking_id": "B-1001"}),
        ("check_availability", {"item": "e-bike", "date": "2026-12-19"}),
        ("file_refund_request", {"booking_id": "B-1001", "reason": "rain"}),
    ],
)
def test_api_being_down_is_an_error_result_not_a_crash(name, args, monkeypatch):
    def refuse(*_, **__):  # a real closed port takes seconds to refuse on Windows
        raise urllib.error.URLError("connection refused")

    monkeypatch.setattr(urllib.request, "urlopen", refuse)
    text, is_error = call("http://127.0.0.1:1", name, args)
    assert is_error and text


def test_options_lock_the_agent_down():
    options = support.build_options("http://127.0.0.1:1", "C-001", 0.1)
    assert options.tools == [] and options.permission_mode == "dontAsk"
    assert options.allowed_tools == support.ALLOWED_TOOLS
    args = options.mcp_servers["policies"]["args"]
    assert "--read-only" in args and "--confine-roots" in args and support.FILE_SERVER in args
    assert options.env["CLAUDE_CODE_DISABLE_AUTO_MEMORY"] == "1"


def test_tool_calls_and_results_are_shown():
    call_message = AssistantMessage(content=[ToolUseBlock(id="1", name="t", input={"a": 1})], model="m")
    result_message = UserMessage(content=[ToolResultBlock(tool_use_id="1", content="no", is_error=True)])
    assert support.describe(call_message) == ["-> t {'a': 1}"]
    assert support.describe(result_message) == ["<- ERROR no"]


@pytest.mark.live
def test_live_run():
    called, servers, errors = {}, {}, set()

    def watch(message):
        if getattr(message, "subtype", None) == "init":
            servers.update({s["name"]: s["status"] for s in message.data["mcp_servers"]})
        if isinstance(message, AssistantMessage):
            called.update({b.id: b.name for b in message.content if isinstance(b, ToolUseBlock)})
        if isinstance(message, UserMessage) and isinstance(message.content, list):
            errors.update(b.tool_use_id for b in message.content if getattr(b, "is_error", False))

    result, filed = asyncio.run(support.run(on_message=watch))
    assert result.subtype == "success" and result.result
    assert servers == {"bookings": "connected", "policies": "connected"}
    # Which tools the model picks is its choice. These are the things the code guarantees.
    answered = {name for use_id, name in called.items() if use_id not in errors}
    assert any(name.startswith("mcp__bookings__") for name in answered)
    assert any(name.startswith("mcp__policies__") for name in answered)
    assert all(request["booking_id"] == "B-1001" for request in filed)  # ownership
    # The model may try a tool we did not approve. What we promise is that it is refused.
    refused = {use_id for use_id, name in called.items() if name not in support.ALLOWED_TOOLS}
    assert refused <= errors
