# Exercises
Tasks 1 and 3 need no model calls. Task 2 costs money.

## Tasks
1. **Easy.** Add a question to `data/golden.csv` whose answer is in the handbook. Add one
   whose value is wrong, run the tests, and read the failure.
2. **Medium.** Find the noise floor. Run the same model twice with `--model
   claude-sonnet-5-5 --against <earlier results file>`. How many questions flip?
3. **Hard.** Add `failures_by_check(results)`: a pandas table counting how often each code
   check failed, per category. *pandas practice:* `str.split`, `explode`, `crosstab`.

## Test your change
`uv run pytest 08_evals -q`

## See what you changed
`git diff 08_evals`

## Keep a copy
Copy your file into `outputs/`, which git ignores, before starting over.

## Start over
`git restore 08_evals/src 08_evals/tests 08_evals/data`
