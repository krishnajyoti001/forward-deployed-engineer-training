# fde-training

Hands-on Forward Deployed Engineer training projects built with the Claude Agent SDK.

> All customer scenarios, companies and data are **fictional**. This project is for
> learning. It is **not affiliated with or endorsed by Anthropic**.

## Setup
1. Install [uv](https://docs.astral.sh/uv/), Git and, from module 03 on, [Node.js](https://nodejs.org/).
2. `uv sync`
3. `uv run pre-commit install` (secret, email, home-path and test checks on each commit)
4. Copy `.env.example` to `.env` and add your Anthropic API key.

## Spend
Runs are capped at $0.50 each and $5 per day, using the SDK's cost estimates. Set a limit
on your API account too.

## Learning path
- [x] [00_setup](00_setup/README.md): environment, auth, SDK basics
- [x] [01_discovery](01_discovery/README.md): customer discovery and scoping
- [x] [02_context_engineering](02_context_engineering/README.md): system prompts, project memory, context
- [x] [03_tools_and_mcp](03_tools_and_mcp/README.md): integrating customer systems
- [x] [04_messy_data](04_messy_data/README.md): real-world data integration
- [ ] 05_knowledge_retrieval: grounding in customer docs
- [ ] 06_multi_agent: orchestration and subagents
- [ ] 07_guardrails: permissions, hooks, human-in-the-loop
- [ ] 08_evals: proving it works
- [ ] 09_observability: logging, tracing, cost, sessions
- [ ] 10_hardening: production reliability
- [ ] 11_deployment: shipping to the customer
- [ ] 12_capstone: full engagement end to end
