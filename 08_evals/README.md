# 08 · Evals: how often is it right?

## Concept
An **eval** is a repeatable exam for an AI system. A **golden dataset** holds questions whose
answers you already know. **Code checks** test what has one right answer. A second model, the
**judge**, grades what code cannot. A **regression report** compares two runs and lists what a
change broke.

## Customer scenario (fictional)
See [CUSTOMER_BRIEF.md](CUSTOMER_BRIEF.md). The data is synthetic.

## Architecture
```mermaid
flowchart LR
    gold[golden.csv<br/>20 questions] --> sys[module 05<br/>model A or B]
    sys --> checks[code checks]
    sys --> judge[judge model]
    cal[calibration.csv<br/>known grades] --> judge
    checks --> table[pandas results<br/>outputs/evals]
    judge --> table
    table --> report[regressions and fixes]
```

## SDK features used
`claude-agent-sdk` **0.2.198**, pandas **3.1.2**.

| Feature | Why |
|---|---|
| `output_format` with a Pydantic model | The judge returns a typed verdict |
| `model` option, passed through module 05's `run(**overrides)` | Test the same system on another model |
| `ResultMessage.total_cost_usd` (through the spend ledger) | A cost cap for the whole eval |

Docs (read 2026-12-18):
- https://code.claude.com/docs/en/agent-sdk/structured-outputs
- https://code.claude.com/docs/en/agent-sdk/cost-tracking (costs are client-side estimates)

## How to run
```
uv run --env-file .env python -m 08_evals.src.evaluate --limit 3   # trial, a few cents
uv run --env-file .env python -m 08_evals.src.evaluate             # all 20 questions
```
Output from one full run:
```
  judge agreed on 11 of 11
Compared 20 of 20 questions.
              passed_base  passed_new
contractor            1.0        1.00
current               1.0        0.83
reworded              1.0        1.00
trap                  1.0        0.75
unanswerable          1.0        1.00
Overall: baseline 100%, candidate 90%
Regressions: ['g04', 'g10']
Estimated cost of this command: $0.278 (cap $0.50)
```

| | `claude-sonnet-5-5` | `claude-haiku-5-5` |
|---|---|---|
| Passed | 20 of 20 | 18 of 20 |
| Estimated cost of answering and judging | $0.178 | $0.067 |

**What the two regressions were:** both answers gave the right figure. Haiku also cited a
contractor or superseded document beside it, which the `trap` check counts as a failure. The
judge passed both. Whether that matters is the customer's decision, which is why the report
shows the answers and not only a score.

**Read the 100% with care.** It is one run of 20 easy-to-moderate questions, and the grading
rules were loosened after a three-question trial (see below).

Tests: `uv run pytest` (offline, stand-in models). Live: `uv run --env-file .env pytest 08_evals -m live`.

## Exercises
1. **Easy.** Add a question, then break the answer key on purpose.
2. **Medium.** Measure how much results move when nothing changes.
3. **Hard.** Tabulate which checks fail, with pandas.

Details: [exercises/](exercises/README.md). Answers: [solutions/](solutions/README.md).

## Field questions
**"So the cheaper model is 90% as good?"**
No. It failed two of these 20 questions once. Run it again, read the failures, and add
questions from real use before deciding.

**"Who checks the judge?"**
The calibration answers do, and a person should read a sample of real verdicts. Agreement on
11 answers shows it is not obviously broken, and no more.

**"Why not let the judge grade everything?"**
Code checks are free, give the same result every time and are easy to explain.

## Gotchas and trade-offs
- **Graders have bugs too.** In the first trial all answers failed, and all were right. The
  code check punished "it was 23 days before", and the judge punished true extra detail.
  Read the failures before believing a score.
- Changing a grader after seeing results can flatter a system. Say when you did it, and add
  each case to `calibration.csv` so the change is tested.
- The judge and the baseline are the same model. It may favour its own style.
- A judge sees only the reference answer, so it cannot check extra claims against the handbook.
- A source check and a right answer can disagree. Decide which the customer cares about.
- `run_agent` exits the program on some errors, so the harness catches `SystemExit` per
  question and checks the budget before each call.
- The cap can be passed by about one call, because a call's cost is known only afterwards.
