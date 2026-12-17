# Solutions

## 1. Executive audience
```python
system_prompt="You explain technology to busy executives. No jargon."
```
Input tokens follow the length of the system prompt and question. Output tokens follow how
long the model chose to answer. One run each is an anecdote, not a measurement (module 08).

## 2. Time to first text
In `run()`:
```python
import time

start, first = time.monotonic(), True

def show(message):
    nonlocal first
    text = describe(message)
    if first and isinstance(message, StreamEvent) and text:
        print(f"[first text after {time.monotonic() - start:.1f} s]")
        first = False
    print(text, end="", flush=True)

result = await run_agent(prompt, build_options, show)
print(f"[total {result.duration_ms / 1000:.1f} s]")
return result
```
A user feels the time to first text. Total duration matters for batch jobs.

## 3. Budget failure
In `main()`:
```python
except ResultError as error:
    if error.subtype == "error_max_budget_usd":
        sys.exit("This request hit its spending limit and was stopped.")
    sys.exit(f"Run failed: {error.subtype}: {error}")
```
The cap is checked against an estimate after spend happens, so the ledger can show more
than `0.0001`.
