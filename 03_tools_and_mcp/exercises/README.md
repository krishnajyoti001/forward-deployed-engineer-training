# Exercises

Run every command from the project root (the folder with `pyproject.toml`).

## Tasks
1. **Easy.** Add a `list_my_bookings` tool (no inputs) to `src/tools.py`, with a matching
   endpoint in `src/mock_api.py`. Which other file must change before the agent may use it?
2. **Medium.** Make lookups retry briefly when the booking system is unreachable. Should
   filing a refund request be retried too? Why?
3. **Hard.** Filing twice for one booking creates two requests. Make the second return the
   first one's number. Where should this rule live: the prompt, the tool or the API?

## Test your change
```
uv run pytest                                      # offline tests, free
uv run --env-file .env python -m 03_tools_and_mcp.src.support   # real run, costs a little
```

## See what you changed
```
git status
git diff 03_tools_and_mcp
```

## Keep a copy of your attempt (optional)
`outputs/` is ignored by Git. It exists once you have done a real run.
```
cp 03_tools_and_mcp/src/tools.py outputs/my_tools.py
cp 03_tools_and_mcp/src/mock_api.py outputs/my_mock_api.py
```

## Start over
```
git restore 03_tools_and_mcp/src 03_tools_and_mcp/tests 03_tools_and_mcp/data
```
- This **permanently** discards your edits in those folders.
- It returns files to the last staged or committed version, so don't `git add` your
  exercise edits.
