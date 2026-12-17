# Exercises

Run every command from the project root (the folder with `pyproject.toml`).

## Tasks
Edit `src/discovery.py`.

1. **Easy.** Add `effort` (`S`, `M` or `L`) to `Requirement` and show it in the report.
   Should you trust the estimate?
2. **Medium.** Add a `disagreements` list (topic, who said what) and give it its own report
   section. Update the fake output in the tests.
3. **Hard.** Run `data/call_02.txt`. List what the model missed or overstated, change the
   system prompt, rerun, and say whether it really improved.

## Test your change
```
uv run pytest                                      # offline tests, free
uv run --env-file .env python -m 01_discovery.src.discovery   # real run, costs a little
# for exercise 3, add the transcript path:
uv run --env-file .env python -m 01_discovery.src.discovery 01_discovery/data/call_02.txt
```

## See what you changed
```
git status                # which files changed
git diff 01_discovery/src 01_discovery/tests        # the edits themselves
```

## Keep a copy of your attempt (optional)
`outputs/` is ignored by Git. It exists once you have done a real run.
```
cp 01_discovery/src/discovery.py outputs/my_discovery.py
```

## Start over
```
git restore 01_discovery/src 01_discovery/tests
```
- This **permanently** discards your edits in those folders.
- It returns files to the last staged or committed version, so don't `git add` your
  exercise edits.
