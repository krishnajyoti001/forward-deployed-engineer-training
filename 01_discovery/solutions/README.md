# Solutions

## 1. Effort estimate
```python
class Requirement(BaseModel):
    ...
    effort: Literal["S", "M", "L"] = Field(description="Rough build effort")
```
In `render()`: `f"{number}. ({item.priority}, {item.effort}) {item.statement}{flag}"`.
Add `"effort": "S"` to the sample in the tests. Don't present it as an estimate to a
customer: the model has not seen their systems.

## 2. Disagreements
```python
class Disagreement(BaseModel):
    topic: str
    positions: list[str] = Field(description="One entry per speaker: name and what they want")

class Discovery(BaseModel):
    ...
    disagreements: list[Disagreement]
```
In `render()`:
```python
out += ["", "## Disagreements", ""]
out += [f"- {d.topic}: {' / '.join(d.positions)}" for d in found.disagreements]
```
Add `"disagreements": []` to the sample in the tests.

## 3. Second transcript
No single right answer. Things to look for in `call_02.txt`: the three-day rule is stated
but not enforced, "regulars" is undefined, and the two people give different lead times.
Compare several runs before and after a prompt change; one run each proves little
(module 08).
