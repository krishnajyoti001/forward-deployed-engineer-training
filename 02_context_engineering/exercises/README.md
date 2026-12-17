# Exercises

Run every command from the project root (the folder with `pyproject.toml`).

## Tasks
1. **Easy.** Add a rule to `data/customer_project/CLAUDE.md` (for example, a late return fee
   you invent). Add an email to `data/emails.json` that needs it, and compare A, B and C.
   You also need a check for the new email in `CHECKS` in `src/compare.py`.
2. **Medium.** Delete parts of `CLAUDE.md` (the example, then the tone) and rerun after each.
   What is the smallest file that still passes, and does one passing run prove it?
3. **Hard.** Write a reply that promises a refund but passes `no refund promise`. Add it to
   the tests as a failing case, then fix the pattern without breaking the other cases.

## Test your change
```
uv run pytest                                      # offline tests, free
uv run --env-file .env python -m 02_context_engineering.src.compare   # 9 calls, costs a little
```

## See what you changed
```
git status
git diff 02_context_engineering
```

## Keep a copy of your attempt (optional)
`outputs/` is ignored by Git. It exists once you have done a real run.
```
cp 02_context_engineering/data/customer_project/CLAUDE.md outputs/my_rules.md
cp 02_context_engineering/src/compare.py outputs/my_compare.py
```

## Start over
```
git restore 02_context_engineering/src 02_context_engineering/tests 02_context_engineering/data
```
- This **permanently** discards your edits in those folders.
- It returns files to the last staged or committed version, so don't `git add` your
  exercise edits.
