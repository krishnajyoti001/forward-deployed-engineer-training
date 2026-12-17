"""Writes the synthetic orders export, with problems planted on purpose.

Everything here is invented. The seed makes every run produce the same file.
"""

import json
import random
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

DATA = Path(__file__).resolve().parent.parent / "data"
FIRST = ["Alex", "Bea", "Chidi", "Dana", "Eli", "Farah", "Gus", "Hana", "Ivo", "Jun"]
LAST = ["Arden", "Birch", "Cole", "Dunmore", "Ellery", "Finch", "Garner", "Hale", "Ives", "Joyner"]


def make() -> tuple[pd.DataFrame, dict]:
    rng = random.Random(4)
    rows = []
    for number in range(1, 196):
        first, last = rng.choice(FIRST), rng.choice(LAST)
        rows.append({
            "order_id": f"ORD-{number:04d}",
            "customer_name": f"{first} {last}",
            "email": f"{first}.{last}{number}@example.com".lower(),
            "phone": f"(202) 555-01{rng.randrange(100):02d}",  # 555-01xx is reserved for fiction
            "order_date": (date(2026, 1, 1) + timedelta(days=rng.randrange(300))).isoformat(),
            "amount": f"{rng.uniform(10, 200):.2f}",
            "status": rng.choice(["shipped", "pending", "cancelled"]),
            "country": rng.choice(["GB", "IE", "FR"]),
            "notes": "",
        })

    # Each kind of problem gets its own rows, so the planted counts are exact.
    picks = iter(rng.sample(range(len(rows)), 70))

    def take(count):
        return [rows[next(picks)] for _ in range(count)]

    for row in take(12):
        row["email"] = ""
    for row in take(25):
        year, month, day = row["order_date"].split("-")
        row["order_date"] = f"{day}/{month}/{year}"
    for row in take(3):
        row["amount"] = f"{rng.uniform(5000, 9000):.2f}"
    for row in take(2):
        row["amount"] = "-" + row["amount"]
    for row in take(6):
        row["amount"] = "$" + row["amount"]
    for row in take(15):
        row["status"] = row["status"].title()
    for row in take(3):
        row["notes"] = f"Call back on (202) 555-01{rng.randrange(100):02d}"
    for row in take(4):
        row["notes"] = "Gift wrap"

    rows += [dict(row) for row in rng.sample(rows, 5)]  # exact duplicate rows
    rng.shuffle(rows)
    frame = pd.DataFrame(rows)
    planted = {
        "rows": len(frame),
        "duplicate_rows": 5,
        "pii_columns": ["customer_name", "email", "phone", "notes"],
    }
    # Counted on the final table, because a duplicated row repeats its problem.
    planted["missing_email"] = int((frame["email"] == "").sum())
    planted["slash_dates"] = int(frame["order_date"].str.contains("/").sum())
    planted["currency_symbols"] = int(frame["amount"].str.startswith("$").sum())
    planted["negative_amounts"] = int(frame["amount"].str.startswith("-").sum())
    planted["large_amounts"] = int((pd.to_numeric(frame["amount"].str.lstrip("$")) > 1000).sum())
    return frame, planted


def main() -> None:
    frame, planted = make()
    DATA.mkdir(exist_ok=True)
    frame.to_csv(DATA / "orders.csv", index=False, lineterminator="\n")
    (DATA / "planted.json").write_text(json.dumps(planted, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"Wrote {len(frame)} synthetic rows to data/orders.csv")


if __name__ == "__main__":
    main()
