# Example

A signal that Construction records while coding, and Design resolves with a task.

```markdown
---
id: S-004
title: The state model has no transition for a cancelled delivery note
status: resolved
kind: not-found
artifact: EM-03
block: Transitions
role: Design
found-by: Construction
task: T-012
resolution: task T-015
created: 2026-12-16
---

# S-004 · The state model has no transition for a cancelled delivery note

## Observed

T-012 codes the rule 3 of LD-09 (a delivery note with a claim is billed apart). EM-03 has the states of the delivery note but no transition from Billed when the note is cancelled after billing, and RF-121 does not say what happens to the invoice. The code needs it to decide whether a credit note is issued.

## Resolution

Design adds the transition Billed → Cancelled with the action "issue credit note" in T-015; Analysis confirmed the behavior with Sales in REQ-004.

## Log

- 2026-12-16: Found by Construction; addressed to Design.
- 2026-12-16: Design: resolved with T-015.
```

The task that found it stops while the signal is open:

```markdown
status: blocked
cause: missing
unblocked-by: [S-004]
...
## Log

- 2026-12-16: Blocked: EM-03 has no transition for a cancelled note; signal S-004 to Design. Done: rules 1 and 2. Missing: rule 3.
```
