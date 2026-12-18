# Handover: evaluating the handbook assistant

## What it does
Asks module 05's assistant a fixed set of questions on two models, checks each answer with
code and with a judge model, and reports what got worse.

## Run
`uv run --env-file .env python -m 08_evals.src.evaluate`

## Looking after it
- Questions and answers: `data/golden.csv`. Change the handbook and these must follow;
  an offline test fails if a value is no longer in its document.
- Add every real mistake users find as a new question.
- Results and their settings are saved in `outputs/evals/`.

## Known limits
- 20 questions: one question is 5 points, and results vary between identical runs.
- The judge is a model. It is tested on a few answers only.
- "Cited the right file" is checked. Whether the quote supports the answer is left to the judge.
- The $0.50 cap is per command and relies on the SDK's estimates.

## Open with the customer
Who owns the answer key, and what score is good enough to release.
