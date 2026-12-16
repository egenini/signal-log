---
name: signal-log
description: Records signals - what a role finds in an artifact that another role provides (a gap, a contradiction, an error, an outdated part) - as issues addressed to the role that resolves them, with their kind, artifact, block, who found them and in which task; lists the signals of a role or a person, counts the ones that repeat by kind, artifact type and role, and checks that none is resolved without saying how, discarded without a reason or left open without anyone noticing. Use when a task stops because an artifact of another role is missing, contradictory or wrong, when a review finds a problem in an artifact of another role, when work in a role starts (to see the signals addressed to it), when a signal is resolved or discarded, or when Framework management reviews what repeats.
license: MIT (scripts) and CC-BY-4.0 (text); see LICENSE and LICENSE-CC-BY-4.0.txt
compatibility: Requires Python 3.8 or later (standard library only).
metadata:
  version: "0.1"
---

# Signal log

A signal records what a role finds in an artifact that another role provides: a gap, a contradiction, an error, a part that no longer describes the system (Knowledge Assembly, section 5, Improvement). It is addressed to the role that resolves it, which decides how; the one that finds it does not change the artifact of another role. Signals are kept after they are resolved, so that the ones that repeat can be counted: that is how a problem in a sheet, a role or a skill shows up.

Each signal is a Markdown file in the `signals/` folder at the project root, `S-NNN-title.md`. In a project that keeps its issues in a tool, a signal is an issue with labels for its kind, its artifact and its role, and that tool gets its own store with the methods of `file_store.py`.

```
python <skill folder>/scripts/signal_log.py [--lang en|es] new "Title" --kind KIND --artifact ID --role ROLE [--block BLOCK] [--found-by ROLE] [--task T-NNN] [--assignee NAME] [--observed TEXT]
python <skill folder>/scripts/signal_log.py list [--role ROLE[,ROLE]] [--person NAME] [--status open|resolved|discarded|all]
python <skill folder>/scripts/signal_log.py repeats [--min N]
python <skill folder>/scripts/signal_log.py check
```

Run it from the project root, or pass `--root`. Pass `--lang` with the language of the conversation on the first `new`; later runs detect it from the files.

## Structure of a signal

| Field or block | Content |
|---|---|
| `id`, `title` | S-NNN, assigned by the script, and what was found, in short. |
| `status` | `open`, `resolved` or `discarded`. |
| `kind` | One of the kinds below. |
| `artifact`, `block` | The id of the artifact (or its path) and the block where the problem is. |
| `role` | The role that resolves it: the one that provides the artifact. |
| `found-by`, `task` | The role that found it and the task it was working on, when there was one. |
| `assignee` | Optional: the person who resolves it, when the organization assigns one. |
| `resolution` | When resolved: `fix`, `task T-NNN` or `question ID`. |
| `## Observed` / `## Observado` | What was observed, with what is needed to act without asking: what is missing or wrong, and where it was needed. |
| `## Resolution` / `## Resolución` | What the resolving role did, or why it discarded it. |
| `## Log` / `## Registro` | Dated entries `- YYYY-MM-DD: fact`. |

| Kind | The signal of section 5 |
|---|---|
| `correction` | The person corrects the agent because an artifact is missing, ambiguous or wrong. |
| `not-found` | The agent does not find what it needs, or asks something that should be written down. A gap of a specification found while coding is this kind. |
| `contradiction` | Two artifacts contradict each other, or an artifact contradicts the system. |
| `validation` | An automatic validation fails. |
| `review` | Another role reviews an artifact and finds a problem. |
| `outdated` | A decision or a change of the system leaves an artifact out of date. |
| `incident` | An incident analysis leaves an action on an artifact. |
| `repeated` | The same signal repeats across artifacts or projects (for Framework management). |
| `missing-type` | Something produced fits no sheet (for Framework management). |
| `private-memory` | An agent saves in its private memory a principle of the framework (for Framework management). |
| `external-change` | An external reference changes, such as a regulation or a standard. |
| `periodic` | The periodic review finds something no signal triggered. |

Kinds and statuses are written in English in every language of the project, so the script reads them the same way.

## Operations

### Record a signal

1. Check that the artifact belongs to another role. A problem in an artifact of your own role is fixed directly or becomes a question, as the role says; it becomes a signal only when it is not resolved in the moment.
2. Run `new` with the kind, the artifact, the block, the role that provides the artifact, your role in `--found-by` and your task in `--task`. Write in `--observed` what is missing or wrong and where it was needed.
3. When your task cannot go on without it, stop the task (task-map: status `blocked`, cause `missing`, `contradiction` or `ambiguity`) with the signal in `unblocked-by`. With the reference `S` in `tasks/task-map.json`, task-map reports when the signal is resolved.
4. Do not change the artifact of the other role. You may attach a draft in Observed; the resolving role decides.

### Look at the signals of a role

When work in a role starts, run `list --role ROLE`, or `list --person NAME` to see the signals of every role a person exercises. The person comes from the roles file of the project (see Configuration). Take the oldest first.

### Resolve or discard a signal

The role that resolves it chooses, as Knowledge Assembly, section 5 says:

- **Direct fix**, when what is missing or wrong is evident and changes nothing that others use: fix the artifact, record it in its history, set `status: resolved` and `resolution: fix`.
- **A task of its own**, when it needs work: create the task with the task-map skill, trigger `event S-NNN`; set `status: resolved` and `resolution: task T-NNN`. The stopped task of whoever found it is released when the signal is resolved; if it must wait for the work too, it depends on that task.
- **A question**, when there are alternatives or the change affects other roles or other systems: open it with the question-map skill; set `status: resolved` and `resolution: question C-NNN`.
- **Discard it**, with the reason in Resolution and `status: discarded`.

Write in Resolution what was done and add a Log entry. Only a person with authority over the role discards a signal or accepts the fix of a declarative block; an agent proposes.

### Repeated signals

Run `repeats`. It counts the open and resolved signals by kind, by artifact type, by kind and artifact type, and by the role that resolves them, and lists the groups with two or more (`--min N` for another threshold). Framework management reads them in its periodic review: a repeated group points to a sheet, a role or a skill, and becomes a signal of kind `repeated` for Framework management, or a question.

### Check

Run `check`. Errors: a file without id, a duplicate or malformed id, an unknown status or kind, a signal without artifact or role, a resolved signal without a valid resolution, a discarded signal without a reason. Warnings: an open signal older than `stale-days`, an open signal that already has a resolution, a role that is not in the roles file, a missing creation date. It exits with 1 only when there are errors.

## Configuration

The optional file `signals/signal-log.json`:

```json
{"roles-file": "../docs/roles.md", "stale-days": 14}
```

`roles-file` is relative to the `signals/` folder and names the file where the project declares its roles and who exercises each one: its first Markdown table, with the role in the first column, as the domain names it, and the people, separated by commas, in the second. `check` warns about a role that is not there, and `list --person` reads it. `stale-days` is the age from which `check` warns about an open signal.

## Notifications

The roles consult their signals; nobody is notified. Notifications (a chat, a mail, the issue tool) can be added later as one more reader of the same signals, without changing them.

## Writing rules

- State things positively: each sentence says what something is or does.
- Write the content in the language of the conversation; the headings exist in English and Spanish.
- One signal per file; one problem per signal.
- Reference by id: S-NNN for signals, the id of the artifact, the task or the question for everything else.

A complete example is in `references/example.md`.
