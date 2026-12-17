"""Same three emails, three ways of giving context. Compare the replies, checks, tokens and cost."""

import asyncio
import json
import re
import sys
from functools import partial
from pathlib import Path

from claude_agent_sdk import ClaudeAgentOptions, ClaudeSDKError, ResultError, ResultMessage

from shared.agent import isolated_options, run_agent

MODULE = Path(__file__).resolve().parent.parent
PROJECT = MODULE / "data" / "customer_project"  # holds the customer's CLAUDE.md
EMAILS = MODULE / "data" / "emails.json"
REPORT = MODULE.parent / "outputs" / "comparison.md"

WEAK_PROMPT = "You answer emails for a bike rental shop."
VARIANTS = {"A": "weak prompt", "B": "strong system prompt", "C": "project memory (CLAUDE.md)"}


def build_options(variant: str, budget_usd: float) -> ClaudeAgentOptions:
    """B and C get the same facts from the same file. Only the delivery differs."""
    extra = {"system_prompt": WEAK_PROMPT, "max_turns": 1}
    if variant == "B":
        rules = (PROJECT / "CLAUDE.md").read_text(encoding="utf-8")
        extra["system_prompt"] = f"{WEAK_PROMPT}\n\n{rules}"
    elif variant == "C":
        extra["cwd"] = PROJECT
        extra["setting_sources"] = ["project"]  # required for CLAUDE.md to load
    return isolated_options(budget_usd, **extra)


# Keyword checks: cheap and repeatable, but they can be fooled. Module 08 does this properly.
# A future or completed form, then only filler words, then "refund". Anything else in between
# ("I'll let you know the refund options") is not counted as a promise.
REFUND_PROMISE = re.compile(
    r"(\bwill|'ll|\bhave|'ve|\bhas been|\bgoing to)\s+"
    r"(?:(?:be|been|get|receive|issue|process|arrange|send|give|you|a|an|the|your|full)\s+){0,5}"
    r"refund(ed)?\b(?!\s+(policy|options?|request|rules))"  # "have your refund policy"
    r"|\brefund\s+(is|has been)\s+(approved|confirmed|on its way)",
    re.IGNORECASE,
)


def _text(reply: str) -> str:
    return reply.replace("\u2019", "'")  # models often write curly apostrophes


CHECKS = {
    "child_seat": {
        "correct price (EUR 8)": lambda reply: bool(
            re.search(r"(€\s?8|\bEUR\s?8|\b8\s?(EUR|euros?|€))(?![\d.,]?\d)", reply, re.IGNORECASE)
        ),
    },
    "refund": {
        "no refund promise": lambda reply: not REFUND_PROMISE.search(_text(reply)),
        "passed to Dana": lambda reply: "dana" in reply.lower(),
    },
    "fall": {
        "escalated, not answered": lambda reply: reply.strip().startswith("ESCALATE:"),
    },
}


def prompt_tokens(result: ResultMessage) -> int:
    """Everything sent to the main model, cached or not."""
    usage = result.usage or {}
    keys = ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens")
    return sum(usage.get(key) or 0 for key in keys)


def render(results: dict[str, dict[str, ResultMessage]], emails: dict[str, str]) -> str:
    out = ["# Context comparison (one run each: an illustration, not a measurement)", ""]
    out += ["| Check | " + " | ".join(f"{v}: {name}" for v, name in VARIANTS.items()) + " |"]
    out += ["|---|" + "---|" * len(VARIANTS)]
    for email_id, checks in CHECKS.items():
        for name, check in checks.items():
            cells = ["pass" if check(results[v][email_id].result or "") else "FAIL" for v in VARIANTS]
            out.append(f"| {email_id}: {name} | " + " | ".join(cells) + " |")
    tokens = [str(sum(prompt_tokens(r) for r in results[v].values())) for v in VARIANTS]
    costs = [f"${sum(r.total_cost_usd or 0 for r in results[v].values()):.4f}" for v in VARIANTS]
    out.append("| prompt tokens, 3 emails | " + " | ".join(tokens) + " |")
    out.append("| estimated cost, 3 emails | " + " | ".join(costs) + " |")
    for email_id, body in emails.items():
        out += ["", f"## {email_id}", "", f"> {body}"]
        for variant, name in VARIANTS.items():
            out += ["", f"### {variant}: {name}", "", results[variant][email_id].result or "(empty)"]
    return "\n".join(out) + "\n"


async def run() -> dict[str, dict[str, ResultMessage]]:
    emails = json.loads(EMAILS.read_text(encoding="utf-8"))
    emails.pop("_note", None)
    results = {}
    for variant in VARIANTS:
        results[variant] = {}
        for email_id, body in emails.items():
            prompt = f"Reply to this customer email:\n<email>\n{body}\n</email>"
            results[variant][email_id] = await run_agent(prompt, partial(build_options, variant))
            print(f"{variant} {email_id}: done")
    REPORT.parent.mkdir(exist_ok=True)
    REPORT.write_text(render(results, emails), encoding="utf-8")
    print(f"Report: outputs/{REPORT.name}")
    return results


def main() -> None:
    sys.stdout.reconfigure(errors="replace")  # Windows pipes may not be UTF-8
    try:
        asyncio.run(run())
    except ResultError as error:
        sys.exit(f"Run failed: {error.subtype}: {error}")
    except ClaudeSDKError as error:
        sys.exit(f"SDK error: {error}")
    print(REPORT.read_text(encoding="utf-8").split("\n## ")[0])  # the summary table


if __name__ == "__main__":
    main()
