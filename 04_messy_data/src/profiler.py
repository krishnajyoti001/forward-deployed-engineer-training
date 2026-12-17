"""The facts about a table, worked out by code. No model, no network."""

from pathlib import Path

import pandas as pd

NUMBER = r"\$?-?\d{1,6}(?:\.\d+)?"  # capped, so long ID numbers are not summarised
DATE_FORMATS = {"yyyy-mm-dd": r"\d{4}-\d{2}-\d{2}", "dd/mm/yyyy": r"\d{2}/\d{2}/\d{4}"}
PII_NAMES = r"name|email|phone|address|birth|dob"
PII_VALUES = {
    "email address": r"[^@\s]+@[^@\s]+\.[A-Za-z]{2,}",
    "phone number": r"(?:\(\d{3}\)\s?|\b\d{3}[ .-])?\b\d{3}[ .-]\d{4}\b",  # US shapes only
}


def load(path: Path) -> pd.DataFrame:
    # Read everything as text. If pandas guesses types, it hides the mess we are looking for.
    return pd.read_csv(path, dtype=str, keep_default_na=False)


def pii_reason(name: str, values: pd.Series) -> str | None:
    if pd.Series([name]).str.contains(PII_NAMES, case=False).iloc[0]:
        return "column name"
    for label, pattern in PII_VALUES.items():
        if values.str.contains(pattern, regex=True).any():
            return f"contains a {label}"
    return None


def mask(value: str) -> str:
    """Keep the shape, lose the content: 'Ab-12' becomes 'Aa-99'."""
    return "".join(
        "9" if c.isdigit() else "A" if c.isupper() else "a" if c.isalpha() else c for c in value
    )


def samples(values: pd.Series) -> list[str]:
    """All the model sees of the values: the most common shapes, never a real value."""
    return [f"{shape} (x{count})" for shape, count in values.map(mask).value_counts().head(5).items()]


def profile_column(name: str, column: pd.Series) -> dict:
    filled = column[column != ""]
    pii = pii_reason(name, filled)
    facts = {
        "name": name,
        "missing": int((column == "").sum()),
        "distinct": int(filled.nunique()),
        "pii": pii,
        "samples": samples(filled),
    }
    if filled.empty:
        return facts

    formats = {label: int(filled.str.fullmatch(p).sum()) for label, p in DATE_FORMATS.items()}
    if sum(formats.values()) > len(filled) / 2:
        facts["date_formats"] = {label: count for label, count in formats.items() if count}

    if not pii and filled.str.fullmatch(NUMBER).mean() > 0.5:
        numbers = pd.to_numeric(filled.str.replace("$", "", regex=False), errors="coerce").dropna()
        q1, q3 = numbers.quantile([0.25, 0.75])
        spread = 1.5 * (q3 - q1)  # the usual box-plot rule for "unusually far out"
        facts["numbers"] = {
            "min": float(numbers.min()),
            "max": float(numbers.max()),
            "negative": int((numbers < 0).sum()),
            "unusually_large": int((numbers > q3 + spread).sum()),  # negatives are counted above
            "currency_symbols": int(filled.str.startswith("$").sum()),
        }

    # Values that only differ by capitals or spaces, such as 'Shipped' and 'shipped'.
    variants = filled.nunique() - filled.str.strip().str.lower().nunique()
    if variants:
        facts["case_or_space_variants"] = int(variants)
    return facts


def profile(frame: pd.DataFrame) -> dict:
    return {
        "rows": len(frame),
        "duplicate_rows": int(frame.duplicated().sum()),
        "columns": [profile_column(name, frame[name]) for name in frame.columns],
    }
