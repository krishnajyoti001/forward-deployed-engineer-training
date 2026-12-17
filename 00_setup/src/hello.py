"""Hello agent: stream a reply, name each message type, report tokens and cost."""

import asyncio
import os
import sys

from claude_agent_sdk import (
    AssistantMessage,
    ClaudeAgentOptions,
    ClaudeSDKError,
    ResultError,
    ResultMessage,
    StreamEvent,
    SystemMessage,
    query,
)

from shared.config import DEFAULT_MODEL
from shared.spend import record_spend, remaining_budget

PROMPT = "In three short sentences, explain what a Forward Deployed Engineer does."


def build_options(budget_usd: float) -> ClaudeAgentOptions:
    return ClaudeAgentOptions(
        model=DEFAULT_MODEL,  # set explicitly: the CLI's own default can change
        system_prompt="You are a concise mentor for engineers.",
        tools=[],  # no tools: this agent can only talk
        setting_sources=[],  # ignore your personal Claude settings, so runs are repeatable
        strict_mcp_config=True,  # and ignore MCP servers configured on your machine
        max_turns=1,
        max_budget_usd=budget_usd,
        include_partial_messages=True,  # needed to receive StreamEvent
    )


def describe(message: object) -> str:
    """Turn one SDK message into the text to print."""
    if isinstance(message, StreamEvent):
        # A raw API event. Only text deltas carry words to show.
        delta = message.event.get("delta", {})
        return delta.get("text", "") if delta.get("type") == "text_delta" else ""
    if isinstance(message, SystemMessage):
        if message.subtype != "init":
            return f"[SystemMessage:{message.subtype}]\n"
        data = message.data
        # The bundled CLI has its own "builtin" plugins. Anything else came from the machine.
        extra = sum(plugin.get("path") != "builtin" for plugin in data.get("plugins", []))
        return (
            f"[SystemMessage:init] model={data.get('model')} "
            f"apiKeySource={data.get('apiKeySource')} tools={len(data.get('tools', []))} "
            f"mcp_servers={len(data.get('mcp_servers', []))} "
            f"non_builtin_plugins={extra}\n"
        )
    if isinstance(message, AssistantMessage):
        # The complete block, after its deltas. Name it, don't print the text twice.
        blocks = ", ".join(type(block).__name__ for block in message.content)
        return f"\n[AssistantMessage] blocks: {blocks}\n"
    if isinstance(message, ResultMessage):
        lines = [f"[ResultMessage] subtype={message.subtype} turns={message.num_turns}"]
        for model, use in (message.model_usage or {}).items():
            lines.append(
                f"  {model}: input={use.get('inputTokens')} output={use.get('outputTokens')} "
                f"cache_read={use.get('cacheReadInputTokens')} "
                f"cache_write={use.get('cacheCreationInputTokens')}"
            )
        cost = message.total_cost_usd
        lines.append("  estimated cost: " + ("n/a" if cost is None else f"${cost:.4f}"))
        return "\n".join(lines) + "\n"
    return f"[{type(message).__name__}]\n"


async def run(prompt: str = PROMPT) -> ResultMessage:
    budget = remaining_budget()
    if budget <= 0:
        sys.exit("Daily spend cap reached. See shared/spend.py.")
    # Without a key the bundled CLI could fall back to a personal login.
    if not os.environ.get("ANTHROPIC_API_KEY"):
        sys.exit("ANTHROPIC_API_KEY is not set. Copy .env.example to .env and fill it in.")

    result = None
    # query() is an async iterator: the loop body runs once per message, as it arrives.
    async for message in query(prompt=prompt, options=build_options(budget)):
        print(describe(message), end="", flush=True)
        if isinstance(message, ResultMessage):
            result = message
            # Record now: a failed run raises right after yielding its result.
            record_spend(message.total_cost_usd or 0.0)
    if result is None:
        sys.exit("The run ended without a result message.")
    return result


def main() -> None:
    sys.stdout.reconfigure(errors="replace")  # Windows pipes may not be UTF-8
    try:
        asyncio.run(run())
    except ResultError as error:
        sys.exit(f"Run failed: {error.subtype}: {error}")
    except ClaudeSDKError as error:
        sys.exit(f"SDK error: {error}")


if __name__ == "__main__":
    main()
