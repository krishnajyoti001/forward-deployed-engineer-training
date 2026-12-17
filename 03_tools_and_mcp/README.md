# 03 · Tools and MCP: letting the agent look things up and act

## Concept
A model cannot see a customer's systems. **Tools** let it look and act. A **custom tool** is
your own function with a name, a description and typed inputs. **MCP** (Model Context
Protocol) is a standard plug, so you can reuse tool servers that other people built. The
description is what the model reads to choose a tool. Reading is low risk; writing needs
much tighter control.

## Customer scenario (fictional)
See [CUSTOMER_BRIEF.md](CUSTOMER_BRIEF.md).

## Architecture
```mermaid
flowchart LR
    app[support.py] -->|query| sdk[Agent SDK]
    sdk --> own[bookings tools<br/>in this Python process]
    own -->|HTTP on 127.0.0.1| api[mock booking API]
    sdk -->|stdio| fs[filesystem MCP server<br/>separate process, read-only]
    fs --> docs[data/policies]
```

## SDK features used
`claude-agent-sdk` **0.2.198**, model set in `shared/config.py`.

| Feature | Why |
|---|---|
| `@tool(name, description, schema)` | Turns a function into a tool |
| `ToolAnnotations(readOnlyHint=True)` | Marks tools that change nothing |
| `create_sdk_mcp_server` | Serves those tools from inside your process |
| `mcp_servers` with `command` and `args` | Starts an external server |
| `allowed_tools` + `permission_mode="dontAsk"` | Approves a named list and refuses everything else |
| `ToolUseBlock`, `ToolResultBlock` | Shows each call and result |
| `max_turns` | Stops a tool loop |

Docs:
- https://code.claude.com/docs/en/agent-sdk/custom-tools
- https://code.claude.com/docs/en/agent-sdk/mcp
- https://code.claude.com/docs/en/agent-sdk/permissions
- https://github.com/modelcontextprotocol/servers/tree/main/src/filesystem

## Before you run
You need Node.js. The first run downloads `@modelcontextprotocol/server-filesystem`
**2.4.3** from npm with `npx` and runs it on your machine. That is third-party code. The
server's own version is pinned, but it ships no shrinkwrap file, so npm resolves its
dependencies at install time and those can change.

## How to run
```
uv run --env-file .env python -m 03_tools_and_mcp.src.support
```
Shape of the output (the order of calls and the wording vary):
```
MCP servers: bookings=connected, policies=connected
-> mcp__bookings__get_booking {'booking_id': 'B-1001'}
<- ...the booking...
-> mcp__policies__read_text_file {...}
-> mcp__bookings__check_availability {'item': 'child seat', 'date': '2026-12-19'}
-> mcp__bookings__file_refund_request {...}
<the draft reply>
[ResultMessage] subtype=success turns=<n>
  ...tokens and estimated cost...
Refund requests filed for Dana: 1
```
Single runs while building cost about $0.02 to $0.03 by the SDK's estimate.

You may see `<- ERROR Permission ... denied` when the model tries a tool that is not on the
list, such as `read_multiple_files`. That is the permission gate working.

Tests: `uv run pytest` (offline, free). Live: `uv run --env-file .env pytest -m live`.

## Exercises
1. **Easy.** Add a tool that lists the current customer's booking ids.
2. **Medium.** Retry lookups when the booking system is briefly unreachable.
3. **Hard.** Stop a second refund request for the same booking.

Details: [exercises/](exercises/README.md). Answers: [solutions/](solutions/README.md).

## Field questions
**"Can a customer trick it into showing someone else's booking?"**
Not through these tools. The customer id comes from the application, the model cannot set
it, and the tools check ownership in code. In a real system the id must come from a verified
sender, which this demo does not do.

**"Can it send money or change a booking?"**
No tool does that. It can only file a request for a person to review.

**"We already have an MCP server. Can you use it?"**
Usually, yes: add it to `mcp_servers` and approve only the tools you need. Review its code or
publisher first, pin the version, and check what it can reach.

## Gotchas and trade-offs
- `tools=[]` removes built-in tools only. MCP tools are controlled by `allowed_tools` and
  `permission_mode`.
- `allowed_tools` alone does not block anything. It needs `dontAsk` (or a deny rule).
- An external server runs with your user account. `--read-only` removes its write tools.
  `--confine-roots` is a backup for clients that send their own folder list ("Roots"); in our
  test, this client did not widen access even without it. Neither is a sandbox.
- Tool errors are returned as results, so the model can react. It may still reply
  confidently; check the draft.
- The reason on a refund request is written by the model from customer text. Treat it as
  unverified.
- The same refund can be filed twice (exercise 3).
