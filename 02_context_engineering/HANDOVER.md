# Handover: reply drafting comparison (FICTIONAL engagement)

**What you get:** a command that drafts replies to three sample emails three ways and writes
`outputs/comparison.md`. It is a demonstration, not an inbox tool: nothing is sent.

**Run it:** see [README.md](README.md#how-to-run).

**What you maintain:** `data/customer_project/CLAUDE.md` (prices, rules, tone). Review every
change: it directly affects what drafts say.

**Before using a draft:** a person reads it. `ESCALATE:` means phone the customer.

**Limits**
- The rules are instructions to a model, not guarantees.
- Checks are keyword based and can be wrong both ways.
- The sample emails are fixed; no retries or timeouts (module 10).

**Data:** synthetic emails and rules are sent to the Anthropic API.
