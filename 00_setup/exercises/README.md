# Exercises

Edit `src/hello.py`, then run `uv run pytest` and the module command.

1. **Easy.** Change `system_prompt` so the answer suits a non-technical executive. Write
   down input and output tokens before and after. Why did each number move?
2. **Medium.** Print "first text after X s" and `duration_ms`. Which one does a user feel?
3. **Hard.** Set `max_budget_usd=0.0001`. Replace the raw error with a plain sentence for
   budget failures only, then check `outputs/spend.json`.
