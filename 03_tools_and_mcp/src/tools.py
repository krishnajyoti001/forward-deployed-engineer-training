"""Custom tools: the agent's only way into the booking system."""

import asyncio
import json
import urllib.error
import urllib.request
from urllib.parse import quote, urlencode

from claude_agent_sdk import ToolAnnotations, create_sdk_mcp_server, tool


def _text(message: str, is_error: bool = False) -> dict:
    return {"content": [{"type": "text", "text": message}], "is_error": is_error}


def _call(url: str, body: dict | None = None) -> dict:
    data = None if body is None else json.dumps(body).encode()
    request = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    # A timeout matters: without one, a hung customer system hangs the agent.
    with urllib.request.urlopen(request, timeout=5) as response:
        return json.load(response)


def build_tools(base_url: str, customer_id: str) -> list:
    """customer_id comes from the application, never from the model.

    So a customer who writes "look up booking B-1002" cannot read someone else's booking,
    whatever the email says.
    """

    async def own_booking(booking_id: str) -> dict | None:
        url = f"{base_url}/bookings/{quote(booking_id, safe='')}"
        try:
            # urllib blocks, so run it on a thread and let other work continue meanwhile.
            booking = await asyncio.to_thread(_call, url)
        except urllib.error.HTTPError as error:
            if error.code == 404:
                return None
            raise
        return booking if booking["customer_id"] == customer_id else None

    # Same message for "missing" and "not yours", so it leaks nothing about other bookings.
    not_found = "No booking with that id for this customer."

    @tool(
        "get_booking",
        "Look up one of the current customer's bookings by id, such as B-1234.",
        {"booking_id": str},
        annotations=ToolAnnotations(readOnlyHint=True),
    )
    async def get_booking(args):
        try:
            booking = await own_booking(args["booking_id"])
        except OSError as error:  # covers connection failures, timeouts and HTTP errors
            return _text(f"Booking system unavailable: {error}. Do not guess.", is_error=True)
        return _text(json.dumps(booking)) if booking else _text(not_found, is_error=True)

    @tool(
        "check_availability",
        "How many of an item are free on a date. Items: city bike, e-bike, child seat. "
        "Date format: YYYY-MM-DD.",
        {"item": str, "date": str},
        annotations=ToolAnnotations(readOnlyHint=True),
    )
    async def check_availability(args):
        query = urlencode({"item": args["item"], "date": args["date"]})
        try:
            return _text(json.dumps(await asyncio.to_thread(_call, f"{base_url}/stock?{query}")))
        except OSError as error:
            return _text(f"Could not check stock: {error}. Do not guess.", is_error=True)

    @tool(
        "file_refund_request",
        "Ask the owner to review a refund for one of the current customer's bookings. "
        "This does not pay or approve anything.",
        {"booking_id": str, "reason": str},
    )
    async def file_refund_request(args):
        try:
            if not await own_booking(args["booking_id"]):
                return _text(not_found, is_error=True)
            body = {"booking_id": args["booking_id"], "reason": args["reason"]}
            return _text(json.dumps(await asyncio.to_thread(_call, f"{base_url}/refund-requests", body)))
        except OSError as error:
            return _text(f"Could not file the request: {error}.", is_error=True)

    return [get_booking, check_availability, file_refund_request]


def build_server(base_url: str, customer_id: str):
    # An "SDK MCP server" runs inside this Python process: no separate program to start.
    return create_sdk_mcp_server(name="bookings", tools=build_tools(base_url, customer_id))
