# Solutions

## 1. New rule
In `CLAUDE.md`, under Rules: `- Returning a bike late costs EUR 10 per hour (invented).`
In `emails.json`: `"late": "I'll be an hour late bringing the bike back. What does that cost?"`
In `CHECKS`:
```python
"late": {"correct late fee": lambda reply: bool(re.search(r"(€|EUR)\s?10\b", reply))},
```
In the offline test, nine calls becomes twelve and the `| 45 | 45 | 45 |` token row becomes 60.

## 2. Smallest file
No fixed answer. The injury and refund rules are what the checks depend on. One passing run
does not prove a shorter file is safe: repeat it several times, which is what module 08 does.

## 3. Fooling the check
`"Your money will be back on your card tomorrow."` passes, because it never says "refund".
You can add `money (back|returned)` wording to the pattern, but there is always another
phrasing. The real fix is not a longer pattern: a person approves refunds, and the system
cannot send one (module 07).
