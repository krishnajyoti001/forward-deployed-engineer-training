# Solutions

## 1. New questions
A row needs an `id`, a `category`, the question, `kind`, the file, the value and a reference:
```
g21,current,How many days of study leave can I take?,answer,leave-study.md,4,,Up to 4 paid days a year.
```
With `9` in place of `4`, `test_the_answer_key_agrees_with_the_documents` fails and names `g21`.

## 2. Noise floor
```
uv run --env-file .env python -m 08_evals.src.evaluate --model claude-sonnet-5-5 --against outputs/evals/<file>.csv
```
Any question listed under Regressions or Fixes flipped with nothing changed. A model
comparison must show more movement than that before it means something.

## 3. Failures by check
```python
def failures_by_check(results: pd.DataFrame) -> pd.DataFrame:
    rows = results.assign(check=results.code_failed.fillna("").str.split()).explode("check").dropna(subset=["check"])
    return pd.crosstab(rows.category, rows.check)
```
