<div align="center">

# Forward Deployed Engineer training

Small, runnable projects for learning the job of a **Forward Deployed Engineer (FDE)**,
built with the Claude Agent SDK.

![Python 3.12](https://img.shields.io/badge/Python-3.12-blue)
![Claude Agent SDK 0.2.198](https://img.shields.io/badge/Claude_Agent_SDK-0.2.198-8A2BE2)
![Modules ready: 9 of 13](https://img.shields.io/badge/modules_ready-9_of_13-green)
[![Licence: MIT](https://img.shields.io/badge/licence-MIT-lightgrey)](LICENSE)

**[Why](#why-this-exists) · [Who it's for](#who-its-for) · [Modules](#modules) ·
[Quick start](#quick-start) · [Finding your way](#finding-your-way) · [Cost and safety](#cost-and-safety)**

</div>

> [!IMPORTANT]
> All customer scenarios, companies and data are **fictional**. This project is for
> learning. It is **not affiliated with or endorsed by Anthropic**.

## Why this exists
An FDE works inside a customer's business and makes AI work on their real problem. Calling a
model is the easy part. The harder parts look like this:

- The customer can't say clearly what they need.
- Their systems were not built for an agent, and their data is messy.
- A confident wrong answer, or one unwanted action, costs trust.
- Someone else has to run it after you leave.

Each module here takes one part of that job, gives you a fictional customer, and has you
run, test, change and hand over a working answer.

## Who it's for
Developers who know **Python** and have **called an LLM API**, and want to practise
customer-facing AI delivery. You don't need earlier experience with the Agent SDK.

## Modules
**Progress: 9 of 13 ready.** Do them in order the first time: later ones build on earlier ideas.

| Status | Module | The customer problem | What you practise |
|---|---|---|---|
| ✅ Ready | [00 · Setup](00_setup/README.md) | "Get it running without leaking anything" | SDK basics, keys, spend caps |
| ✅ Ready | [01 · Discovery](01_discovery/README.md) | "Here's our messy call. What do we need?" | Structured output, checking quotes |
| ✅ Ready | [02 · Context engineering](02_context_engineering/README.md) | "The replies don't follow our rules" | System prompts, project memory |
| ✅ Ready | [03 · Tools and MCP](03_tools_and_mcp/README.md) | "It needs our booking system" | Custom tools, MCP, permissions |
| ✅ Ready | [04 · Messy data](04_messy_data/README.md) | "Is our export usable?" | pandas profiling, masking personal data |
| ✅ Ready | [05 · Knowledge retrieval](05_knowledge_retrieval/README.md) | "Answers must come from our handbook" | RAG, a vector database, checked citations |
| ✅ Ready | [06 · Multi-agent](06_multi_agent/README.md) | "Draft our staff FAQ, and check it" | An orchestrator, three subagents, and code that decides |
| ✅ Ready | [07 · Guardrails](07_guardrails/README.md) | "Nothing changes unless we say yes" | Permissions, a hook for hard limits, an approval gate on writes |
| ✅ Ready | [08 · Evals](08_evals/README.md) | "How often is it right?" | A golden set, code checks, a judge model, a regression report |
| ⬜ Planned | 09 · Observability | | Logs, tokens, cost and sessions |
| ⬜ Planned | 10 · Hardening | | Retries, timeouts and failing gracefully |
| ⬜ Planned | 11 · Deployment | | API, Docker and health checks |
| ⬜ Planned | 12 · Capstone | | One engagement from brief to handover |

## Quick start
You need [uv](https://docs.astral.sh/uv/) and Git. Module 03 also needs
[Node.js](https://nodejs.org/).

```
git clone https://github.com/krishnajyoti001/forward-deployed-engineer-training.git
cd forward-deployed-engineer-training
uv sync
uv run pytest
```
The last command runs the offline tests. It needs no API key and costs nothing.

To run an agent, copy `.env.example` to `.env`, add your Anthropic API key, then:
```
uv run --env-file .env python -m 00_setup.src.hello
```

## Finding your way
Every module folder has the same layout, so you only learn it once.

| Open | When you want to |
|---|---|
| `README.md` | Understand the idea, see the diagram and run it |
| `CUSTOMER_BRIEF.md` | Read what the fictional customer asked for |
| `src/` | Read the code |
| `data/` | See the synthetic input |
| `tests/` | See what is checked |
| `exercises/` | Change it yourself: three tasks, easy to hard |
| `solutions/` | Compare your answer |
| `HANDOVER.md` | See what you would leave with the customer |

A good way through a module: brief → README → run it → read `src/` → do the exercises →
read the handover.

Code used by all modules is in [shared/](shared/): the agent runner, the default model and
the spend cap.

## Cost and safety
- Running an agent calls the Anthropic API, which **costs money**.
- Runs are capped at $0.50 each and $5 per day, using the SDK's cost estimates. Set a limit
  on your API account too.
- Keep your key in `.env`, which Git ignores. Never commit it.
- Use only synthetic data here.

## If you change the code
Run `uv run pre-commit install` once. Each commit is then checked for secrets, email
addresses, home-folder paths and failing tests.

## Licence
[MIT](LICENSE).
