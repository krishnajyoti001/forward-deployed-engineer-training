"""Per-run and per-day spend caps.

The SDK enforces a per-run cap (max_budget_usd). It has no daily cap that we
found, so we keep a small ledger of the SDK's cost estimates.
These are estimates, not billing data: also set a limit on your API account.
"""

import json
from datetime import date
from pathlib import Path

PER_RUN_USD = 0.50
PER_DAY_USD = 5.00
LEDGER = Path(__file__).resolve().parent.parent / "outputs" / "spend.json"


def _load() -> dict[str, float]:
    # A corrupt ledger raises on purpose: silently resetting it would lift the cap.
    return json.loads(LEDGER.read_text()) if LEDGER.exists() else {}


def remaining_budget() -> float:
    """USD the next run may spend. Zero means today's cap is used up."""
    spent = _load().get(date.today().isoformat(), 0.0)
    return max(0.0, min(PER_RUN_USD, PER_DAY_USD - spent))


def total_spent() -> float:
    """Every estimate in the ledger. Take the difference to price a group of runs."""
    return sum(_load().values())


def record_spend(usd: float) -> None:
    # ponytail: no file lock, so parallel runs can lose an entry. Add one if runs overlap.
    ledger = _load()
    today = date.today().isoformat()
    ledger[today] = ledger.get(today, 0.0) + usd
    LEDGER.parent.mkdir(exist_ok=True)
    LEDGER.write_text(json.dumps(ledger))
