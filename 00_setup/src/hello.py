"""Hello agent: stream a reply, name each message type, report tokens and cost."""

import asyncio
import sys

from claude_agent_sdk import (
    AssistantMessage,
    ClaudeAgentOptions,
    ClaudeSDKError,
    ResultError,
    ResultMessage,
    StreamEvent,
    SystemMessage,
)

from shared.agent import format_result, isolated_options, run_agent

PROMPT = "In three short sentences, explain what a Forward Deployed Engineer does."


def build_options(budget_usd: float) -> ClaudeAgentOptions:
    # isolated_options() in shared/agent.py sets: model, no tools, no machine settings, spend cap.
    return isolated_options(
        budget_usd,
        system_prompt="You are a concise mentor for engineers.",
        max_turns=1,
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
        return format_result(message)
    return f"[{type(message).__name__}]\n"


async def run(prompt: str = PROMPT) -> ResultMessage:
    # The async loop over query() lives in shared/agent.py. Each message arrives here.
    return await run_agent(
        prompt, build_options, lambda message: print(describe(message), end="", flush=True)
    )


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
