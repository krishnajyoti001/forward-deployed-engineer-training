# Exercises
All three can be checked for free. Only trying them with the agent costs money.

## Tasks
1. **Easy.** In `Guard.blocked`, make contractor documents read-only too.
2. **Medium.** Block an edit if a number in `new_string` is more than half as big again as
   the number in the same position in `old_string`. What still gets through?
3. **Hard.** Let the approver answer `a`: apply this change and every later edit to the same
   file in this run. Record those too. When would you refuse to offer this?

## Test your change
`uv run pytest 07_guardrails -q`

## See what you changed
`git diff 07_guardrails`

## Keep a copy
Copy your file into `outputs/`, which git ignores, before starting over. Note that
`outputs/handbook` is rebuilt on every run.

## Start over
`git restore 07_guardrails/src 07_guardrails/tests`
