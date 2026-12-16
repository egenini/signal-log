---
id: RF-004
title: Check the signals
status: proposed
source: C-066
related: [RF-001]
---

# RF-004 · Check the signals

## Need

As a person or an agent closing a block of work, I want the signals checked, so that none is resolved without saying how, discarded without a reason or left open without anyone noticing.

## Behavior

1. Errors: a file without id, a duplicate id, an id that is not S-NNN, an unknown status (open, resolved, discarded) or kind, a signal without artifact or without the role that resolves it, a resolved signal whose resolution is not `fix`, `task T-NNN` or `question ID`, a discarded signal with no reason in Resolution.
2. Warnings: an open signal older than `stale-days` of the configuration (14 by default), with its age and its role; an open signal that already has a resolution; a role or found-by that is not in the roles file, when the configuration names one; a missing creation date.
3. It prints errors first, then a summary with the counts, and exits with 1 only when there are errors.

## Acceptance criteria

### Errors

Given signals with kind gap, status closed, resolved without resolution, discarded without reason, without artifact, and one resolved with question C-014
When check runs
Then it reports the five errors, not the last signal, and exits with 1

### Warnings

Given a roles file with Design and Construction, S-001 open since 2026-11-01, S-002 for role Desing and S-003 open with resolution fix
When check runs on 2026-12-16
Then it warns "S-001: open for 45 days, for Design.", the unknown role of S-002 and the resolution of S-003, and exits with 0

### Clean

Given one signal written by new
When check runs
Then it reports no findings

## Scope

- Out of scope: checking that the task or the question of a resolution exists; task-map and question-map check their own items.
