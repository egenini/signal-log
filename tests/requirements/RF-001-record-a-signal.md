---
id: RF-001
title: Record a signal
status: proposed
source: C-066
related: [RF-002, RF-004]
---

# RF-001 · Record a signal

## Need

As a role that finds a problem in an artifact another role provides, I want to record it with one command, so that it reaches the role that resolves it with everything needed to act and stays countable after it is resolved.

## Behavior

1. `new "Title" --kind KIND --artifact ID --role ROLE` assigns the next id after the highest one in the folder (S-NNN, three digits at least) and writes `signals/S-NNN-slug.md`, the slug taken from the title.
2. The header has id, title, status `open`, kind, artifact, block, role (the role that resolves it), found-by, task, resolution (empty), created and, when `--assignee` is given, assignee; the body has the sections Observed (with the text of `--observed`), Resolution and Log, with a Log entry that names who found it and the role it is addressed to.
3. The kind is one of the kinds of signal of Knowledge Assembly, section 5: correction, not-found, contradiction, validation, review, outdated, incident, repeated, missing-type, private-memory, external-change, periodic. An unknown kind stops the creation: it names the kind, writes nothing and exits with 1.
4. The language of the headings and of the generated text is the one of `--lang`; without it, the one of the existing signals (read from the heading of their Log), then English.
5. Two sessions creating at the same time get different ids: creation takes a lock on the folder, as in task-map.

## Acceptance criteria

### Ids and contents

Given an empty project
When new "No transition for a cancelled note" --kind not-found --artifact EM-03 --block Transitions --role Design --found-by Construction --task T-012 --observed "The state model does not say what happens." runs, and then new "Second" --kind review --artifact RF-004 --role Analysis
Then it writes S-001-no-transition-for-a-cancelled-note.md and S-002-second.md, the first with every field, the Observed text and the Log entry "Found by Construction; addressed to Design."

### Unknown kind

Given an empty project
When new "Bad" --kind gap runs
Then it says "Unknown kind 'gap'", exits with 1 and writes no signal

### Language

Given a project with a signal written with --lang es
When list runs without --lang
Then it answers in Spanish

## Scope

- Out of scope: editing a signal; the role that resolves it edits the file (status, resolution, Resolution, Log).
- Out of scope: a store over an issue tracker; it offers the same methods as file_store.py.
