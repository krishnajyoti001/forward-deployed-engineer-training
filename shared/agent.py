"""What every module does the same way: isolate the agent, cap spend, run, report cost."""

import os
import sys
from collections.abc import Callable

from claude_agent_sdk import ClaudeAgentOptions, ResultMessage, query

from shared.config import DEFAULT_MODEL
from shared.spend import record_spend, remaining_budget


def isolated_options(budget_usd: float, **extra) -> ClaudeAgentOptions:
    """No tools and nothing loaded from this machine, unless a module passes otherwise."""
    defaults = dict(
        model=DEFAULT_MODEL,  # set explicitly: the CLI's own default can change
        tools=[],
        setting_sources=[],  # ignore your personal Claude settings, so runs are repeatable
        strict_mcp_config=True,  # and ignore MCP servers configured on your machine
        max_budget_usd=budget_usd,
    )
    # Auto memory (notes saved on this machine) is loaded even with setting_sources=[].
    # Merged, so a module that passes its own env cannot switch it back on by accident.
    extra["env"] = {"CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1", **extra.get("env", {})}
    return ClaudeAgentOptions(**{**defaults, **extra})


async def run_agent(
    prompt: str,
    build_options: Callable[[float], ClaudeAgentOptions],
    on_message: Callable[[object], None] = lambda message: None,
) -> ResultMessage:
    budget = remaining_budget()
    if budget <= 0:
        sys.exit("Daily spend cap reached. See shared/spend.py.")
    # Without a key the bundled CLI could fall back to a personal login.
    if not os.environ.get("ANTHROPIC_API_KEY"):
        sys.exit("ANTHROPIC_API_KEY is not set. Copy .env.example to .env and fill it in.")

    result = None
    # query() is an async iterator: the loop body runs once per message, as it arrives.
    async for message in query(prompt=prompt, options=build_options(budget)):
        on_message(message)
        if isinstance(message, ResultMessage):
            result = message
            # Record now: a failed run raises right after yielding its result.
            record_spend(message.total_cost_usd or 0.0)
    if result is None:
        sys.exit("The run ended without a result message.")
    return result


def format_result(result: ResultMessage) -> str:
    """Turns, tokens per model and estimated cost."""
    lines = [f"[ResultMessage] subtype={result.subtype} turns={result.num_turns}"]
    for model, use in (result.model_usage or {}).items():
        lines.append(
            f"  {model}: input={use.get('inputTokens')} output={use.get('outputTokens')} "
            f"cache_read={use.get('cacheReadInputTokens')} "
            f"cache_write={use.get('cacheCreationInputTokens')}"
        )
    cost = result.total_cost_usd
    lines.append("  estimated cost: " + ("n/a" if cost is None else f"${cost:.4f}"))
    return "\n".join(lines) + "\n"
