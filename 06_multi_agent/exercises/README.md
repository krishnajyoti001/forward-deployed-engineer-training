# Exercises
All three can be checked for free. Only the last step, running the team, costs money.

## Tasks
1. **Easy.** Make `render` in `src/team.py` also list the dropped questions in the file.
2. **Medium.** A quote can be real while the answer states a different number. In `check`,
   drop an entry if a number in the answer is missing from its quotes. What would still
   slip through?
3. **Hard.** Add a `PreToolUse` hook on the `Agent` tool that refuses a third call to the
   builder. Make a new counter for every run.

## Test your change
`uv run pytest 06_multi_agent -q`

## See what you changed
`git diff 06_multi_agent`

## Keep a copy
Copy your file into `outputs/`, which git ignores, before starting over.

## Start over
`git restore 06_multi_agent/src 06_multi_agent/tests`
