# Exercises

## Tasks
1. **Easy.** In `profile_column`, add `missing_pct`, rounded to one decimal place.
   *pandas practice:* `(column == "").mean()`.
2. **Medium.** Add `padded`: how many filled values have a space at the start or end. The
   export has none, so make your own test data.
   *pandas practice:* `.str.strip()` and comparing two Series.
3. **Hard.** Write `src/clean.py` that saves `outputs/orders_clean.csv`: trim spaces and
   lower-case `status`, and turn `dd/mm/yyyy` dates into `yyyy-mm-dd`. Do not drop rows or
   touch amounts, and never overwrite the original.
   *pandas practice:* `.str.replace` with a regular expression, `to_csv`.

## Test your change
`uv run pytest 04_messy_data -q`

## See what you changed
`git diff 04_messy_data`

## Keep a copy
Copy your file into `outputs/`, which git ignores, before starting over.

## Start over
`git restore 04_messy_data/src 04_messy_data/tests 04_messy_data/data`
New files you created are not restored; delete `04_messy_data/src/clean.py` yourself.
