---
id: RF-002
title: List the signals of a role or a person
status: proposed
source: C-066
related: [RF-001]
---

# RF-002 · List the signals of a role or a person

## Need

As a role that starts to work, I want to see the signals addressed to me, oldest first, so that none waits without anyone noticing.

## Behavior

1. `list` shows the open signals, oldest first, each with its kind, artifact and block, the role that resolves it and its assignee, who found it and in which task, and its age in days.
2. `--status resolved|discarded|all` shows those instead; a closed signal shows its status and resolution.
3. `--role A,B` keeps the signals addressed to those roles.
4. `--person NAME` keeps the signals of the roles that NAME exercises, read from the roles file that `signals/signal-log.json` names (`roles-file`, relative to the signals folder), plus the ones assigned to NAME. A person who exercises no role in that file gets a note and only the signals assigned to them.

## Acceptance criteria

### Open, oldest first

Given S-001 created on 2026-12-10, S-002 created on 2026-12-02, both open, and S-003 resolved with task T-020
When list runs on 2026-12-16, and list --status all
Then S-002 comes before S-001, S-002 says 14 days, S-003 is left out; with --status all S-003 shows "resolved: task T-020"

### Role and person

Given the roles file says Design: Ana, Luis; Analysis: Marta; QA: Luis; and S-004 is for Analysis assigned to Pia
When list --role Design,QA runs, list --person Luis and list --person Pia
Then the first lists the signals of Design and QA; Luis sees Design and QA, not Analysis; Pia sees S-004 and a note that she exercises no role

## Scope

- Out of scope: notifications (chat, mail); they can read the same signals later without changing them.
