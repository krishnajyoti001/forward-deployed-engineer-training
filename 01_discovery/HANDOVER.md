# Handover: discovery summary tool (FICTIONAL engagement)

**What you get:** a command that reads a call transcript and writes `outputs/discovery.md`
with requirements, success criteria, risks and open questions.

**Run it:** see [README.md](README.md#how-to-run).

**Before you send a report to anyone**
1. Fix or remove anything marked *unsupported*.
2. Read each quote and confirm it supports its statement.
3. Reread the transcript for anything missing.

**Data:** the whole transcript is sent to the Anthropic API. The report is written to a
local, git-ignored folder and overwritten on each run.

**Limits**
- Output differs between runs.
- English transcripts only have been tried.
- No retries or timeouts (module 10).

**If it fails**
| Message | Action |
|---|---|
| `Run failed: error_max_structured_output_retries` | The output never matched the schema; simplify it or rerun |
| `Run failed: error_max_budget_usd` | Shorten the transcript or raise the cap deliberately |
| `The run returned no structured output` | Rerun; if it repeats, check the schema |
