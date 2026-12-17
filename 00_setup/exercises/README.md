# Exercises

Run every command from the project root (the folder with `pyproject.toml`).

## Tasks
Edit `src/hello.py`.

1. **Easy.** Change `system_prompt` so the answer suits a non-technical executive. Write
   down input and output tokens before and after. Why did each number move?
2. **Medium.** Print "first text after X s" and `duration_ms`. Which one does a user feel?
3. **Hard.** Set `max_budget_usd=0.0001`. Replace the raw error with a plain sentence for
   budget failures only, then check `outputs/spend.json`.

## Test your change
```
uv run pytest                                      # offline tests, free
uv run --env-file .env python -m 00_setup.src.hello   # real run, costs a little
```

## See what you changed
```
git status                # which files changed
git diff 00_setup/src 00_setup/tests        # the edits themselves
```

## Keep a copy of your attempt (optional)
`outputs/` is ignored by Git. It exists once you have done a real run.
```
cp 00_setup/src/hello.py outputs/my_hello.py
```

## Start over
```
git restore 00_setup/src 00_setup/tests
```
- This **permanently** discards your edits in those folders.
- It returns files to the last staged or committed version, so don't `git add` your
  exercise edits.
