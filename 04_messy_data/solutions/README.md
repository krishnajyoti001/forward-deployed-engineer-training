# Solutions

## 1. Missing percentage
In the `facts` dictionary in `profile_column`:
```python
"missing_pct": round(float((column == "").mean()) * 100, 1),
```

## 2. Stray spaces
After `facts` is built:
```python
facts["padded"] = int((filled != filled.str.strip()).sum())
```
Test it:
```python
def test_padded_values_are_counted():
    column = profiler.pd.Series([" a", "b ", "c", ""])
    assert profiler.profile_column("code", column)["padded"] == 2
```

## 3. Safe clean copy
`04_messy_data/src/clean.py`:
```python
from pathlib import Path

from .profiler import load

MODULE = Path(__file__).resolve().parent.parent


def main() -> None:
    frame = load(MODULE / "data" / "orders.csv")
    frame["status"] = frame["status"].str.strip().str.lower()
    # Assumes day first. Confirm with the customer before trusting it.
    frame["order_date"] = frame["order_date"].str.replace(
        r"^(\d{2})/(\d{2})/(\d{4})$", r"\3-\2-\1", regex=True
    )
    out = MODULE.parent / "outputs" / "orders_clean.csv"
    out.parent.mkdir(exist_ok=True)
    frame.to_csv(out, index=False)
    print(f"Wrote {len(frame)} rows to outputs/{out.name}")


if __name__ == "__main__":
    main()
```
Run: `uv run python -m 04_messy_data.src.clean`
