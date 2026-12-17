# Handover: hello agent (FICTIONAL engagement)

**What you get:** a command that runs a tool-less agent and reports its credential source,
tokens and estimated cost.

**Run it:** see [README.md](README.md#how-to-run).

**Configuration**
- API key: `ANTHROPIC_API_KEY` in `.env`.
- Model: `DEFAULT_MODEL` in `shared/config.py`.
- Caps: `PER_RUN_USD` and `PER_DAY_USD` in `shared/spend.py`.

**Data:** none. The only prompt is fixed text in `src/hello.py`, sent to the Anthropic API.

**Limits**
- Cost figures are estimates, not billing data.
- The daily cap is per machine and not safe for parallel runs.
- No retries or timeouts (module 10).

**If it fails**
| Message | Action |
|---|---|
| `ANTHROPIC_API_KEY is not set` | Add the key to `.env` and use `--env-file .env` |
| `Daily spend cap reached` | Wait until tomorrow, or raise the cap deliberately |
| `Run failed: <subtype>` / `SDK error` | Read the message; check the key and network |
