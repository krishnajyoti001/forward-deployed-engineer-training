# 04 · Messy data: find out what you have before building on it

## Concept
Customer data has gaps, duplicates, mixed formats and personal details. **Profile** it
first. Let **code count** the facts and let the **model interpret** them. Keep personal data
away from the model unless it has to see it. Clean-up is **proposed** and reviewed before
anything changes.

## Customer scenario (fictional)
See [CUSTOMER_BRIEF.md](CUSTOMER_BRIEF.md). The data is synthetic.

## Architecture
```mermaid
flowchart LR
    csv[data/orders.csv] --> pandas[profiler.py<br/>pandas: counts, PII flags]
    pandas -->|profile with masked samples| sdk[Agent SDK<br/>structured output]
    sdk --> check[checks in code<br/>unknown columns, model-only PII]
    pandas --> check
    check --> report[outputs/data_profile.md]
```

## SDK features used
`claude-agent-sdk` **0.2.198**, model set in `shared/config.py`. pandas **3.1.2**.

| Feature | Why |
|---|---|
| `output_format` with a JSON schema from Pydantic | A typed answer the code can check |
| `ResultMessage.structured_output` | Where that answer arrives |
| `tools=[]` | The model can read and write nothing |
| `max_budget_usd`, `max_turns` | Limit spend and loops |

Docs: https://code.claude.com/docs/en/agent-sdk/structured-outputs

The profiling is custom code on purpose: counting is exact and free in pandas, and it keeps
rows out of the prompt.

## How to run
```
uv run --env-file .env python -m 04_messy_data.src.profile_data
```
Shape of the output (the number of steps and the wording vary):
```
[ResultMessage] subtype=success turns=<n>
  ...tokens and estimated cost...
200 rows, 5 duplicates, PII in 4 columns, <n> clean-up steps proposed
Report: outputs/data_profile.md
```
Tests: `uv run pytest` (offline, free). Live: `uv run --env-file .env pytest -m live`.
Rebuild the data: `uv run python -m 04_messy_data.src.make_data`.

## Exercises
1. **Easy.** Report the percentage of missing values for each column.
2. **Medium.** Count values with stray spaces at the start or end.
3. **Hard.** Write a cleaned copy, applying only safe fixes.

Details: [exercises/](exercises/README.md). Answers: [solutions/](solutions/README.md).

## Field questions
**"Does our customer data get sent to the model?"**
Not the rows. It gets column names, counts, masked samples that show only the shape, and the
smallest and largest value of number columns that are not flagged.

**"Is this column safe, since you didn't flag it?"**
Not necessarily. The check is a few patterns. It is a first pass that a person confirms.

**"Can you just clean it for us?"**
We can propose it. Deleting duplicates or changing amounts needs your decision, because only
you know what a repeated row or a negative amount means.

## Gotchas and trade-offs
- `read_csv` guesses types by default, and blanks become `NaN`. `dtype=str` with
  `keep_default_na=False` shows the file as it is.
- Masking hides content but also hides problems, such as a misspelt name. That is the price.
- The model never sees category names such as the status values, only their shapes and counts.
- Smallest and largest numbers are real values. A salary column would send two real salaries.
- The model can name a column that does not exist. The report warns when it does.
- A valid schema does not make the advice right. Read the plan.
- `05/06/2026` could be May or June. No code can settle that; ask the customer.
