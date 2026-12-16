---
id: RF-003
title: Repeated signals
status: proposed
source: C-066
related: [RF-001]
---

# RF-003 · Repeated signals

## Need

As Framework management, I want the signals that repeat grouped by kind, artifact type and role, so that a problem in a sheet, a role or a skill shows up even when each signal was resolved one by one.

## Behavior

1. `repeats` counts the open and resolved signals, leaving out the discarded ones.
2. It groups them by kind, by artifact type (the prefix of the artifact id, such as EM in EM-03, or the folder of a path), by kind and artifact type, and by the role that resolves them.
3. It lists each group with `--min` signals or more (2 by default), largest first, with the ids; a grouping with none says so.

## Acceptance criteria

### Groups

Given S-001 not-found on EM-03 and S-002 not-found on EM-07 resolved, both for Design, S-003 contradiction on RF-004 for Analysis, and S-004 not-found on EM-09 discarded
When repeats runs
Then By kind lists "not-found (2): S-001, S-002", By artifact type "EM (2)", By kind and artifact type "not-found · EM (2)", By role "Design (2)", and neither S-004 nor the contradiction appears

## Scope

- Out of scope: deciding what a repetition means; Framework management reads the groups and records its own signal or question.
