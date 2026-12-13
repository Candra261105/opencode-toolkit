---
name: clean-code
description: Use when writing, refactoring, or reviewing code where the priority is short, readable, human-memorable code with optimal behavior. Triggers include "make this simpler", "too verbose", "hard to read", "clean this up", "shorten this", "make it memorable", or any request to improve naming, structure, or function design without changing behavior.
---

# Clean, short, memorable code

Optimize for the next human who reads the file, not for the fewest characters.
Short means **few concepts**, not dense one-liners.

## Rules

1. **One job per function.** If the name needs "and", split it.
2. **Name by intent.** `retryDelayMs`, not `d`; `isExpired`, not `check`.
3. **Guard clauses over nesting.** Return early; keep the happy path at one indent level.
4. **No nested ternaries.** Use `if`/`switch` for more than one condition.
5. **Three similar lines beat a premature abstraction.** Extract only when the same idea appears three times.
6. **Delete dead code, obvious comments, and unused params.** Comments explain *why*, not *what*.
7. **Explicit beats clever.** No bit tricks, chained assignments, or one-letter globals.
8. **Small data shapes.** Prefer a plain object/record over a class with one method.
9. **Pure where possible.** Pass inputs in, return outputs; isolate I/O at the edges.
10. **Keep the diff small.** Do not reformat unrelated code while simplifying.

## Refactor loop

1. Read the tests/behavior first. Write down the contract.
2. Rename before restructuring; run tests.
3. Extract or inline one thing at a time; run tests after each step.
4. Remove duplication only after the behavior is pinned.
5. Re-read the result as a stranger: can you explain each function in one sentence?

## Smells

- Function longer than ~30 lines or indented more than 3 levels.
- Boolean parameter that switches behavior (`render(true)`).
- `utils` file with unrelated helpers.
- Comment that restates the next line.
- Error swallowed without context.
- "Temporary" name (`data2`, `newNew`, `temp`).

## Good shape

```python
def retry_delay_ms(attempt: int, base_ms: int = 200) -> int:
    return min(base_ms * 2**attempt, 30_000)


def fetch_with_retry(url: str, attempts: int = 3) -> bytes:
    for attempt in range(attempts):
        try:
            return fetch(url)
        except TransientError:
            if attempt == attempts - 1:
                raise
            sleep_ms(retry_delay_ms(attempt))
```

Each function has one job, a name that says what it does, and no hidden state.
