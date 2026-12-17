# Handover: data assessment

## What it does
Profiles a CSV in code, flags likely personal data, and asks the model for a schema and a
ranked clean-up plan. It writes `outputs/data_profile.md`. It changes no data.

## Run
`uv run --env-file .env python -m 04_messy_data.src.profile_data [path-to.csv]`

## Before using it on real data
- Get written permission to process it, and check where the model call may be made.
- Column names, counts, masked samples, and the smallest and largest value of unflagged number
  columns go to the model. Agree that with the customer.
- The PII check looks at column names, emails and US-shaped phone numbers. It will miss
  other identifiers and names inside free text. A person must check every column.

## Known limits
- Loads the whole file into memory.
- Date checks know two formats.
- "Unusually large" is a box-plot rule, not a business rule.

## Open with the customer
Which date format is right, what a negative amount means, and whether duplicates are real.
