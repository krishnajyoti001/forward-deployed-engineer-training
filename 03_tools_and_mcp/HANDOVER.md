# Handover: reply drafter with tools (FICTIONAL engagement)

**What you get:** a command that drafts a reply using booking data and policy files, and
files refund requests for the owner. It runs against a **mock** booking system.

**Run it:** see [README.md](README.md#how-to-run). Needs Node.js.

**What you maintain:** the files in `data/policies/`.

**Before going live you would need**
- the real booking API, with credentials kept in environment variables
- a verified way to identify the sender
- duplicate protection for refund requests
- a person approving drafts and requests

**Data sent to the Anthropic API:** the email, the booking record, policy text and local
folder paths of the policy files.

**If it fails**
| Message | Action |
|---|---|
| `policies=failed` or missing | Check Node.js is installed and npm is reachable |
| `ERROR Booking system unavailable` | Check the booking API |
| `Run failed: error_max_turns` | The agent looped; read the tool calls above the error |
