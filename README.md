# signal-log

Keeps what one role finds wrong in the work of another as signals that reach the role that resolves them and stay countable, so the same problem does not repeat in silence.

## The problem

While an agent codes, it finds that the specification does not say what happens when a delivery note is cancelled. It can guess, which leaves the guess in the code; it can tell the person in the conversation, which is lost when the session ends; or it can fix the model itself, which is not its job. And when the same kind of gap shows up again next week in another model, nobody can tell it already happened three times.

## What it looks like

> **Agent (as Construction):** The state model EM-03 has no transition for a cancelled note. I recorded it as S-004 for Design and stopped T-012 until it is resolved.
>
> **Later, as Design:** What signals do I have? — S-004, open for 2 days, found by Construction in T-012.

Each signal is a short file in `signals/` with its kind, the artifact and the block, what was observed, who found it, the role that resolves it and, at the end, how it was resolved.

## What you can do

- **Record a signal** for the role that provides the artifact, with what was observed and where it was needed.
- **See the signals of a role or a person**, oldest first, with their age.
- **Resolve them as the framework says:** a direct fix, a task, a question, or a discard with its reason.
- **See what repeats** by kind, artifact type and role, so a problem in a template or a process shows up.
- **Check** that no signal is resolved without saying how, discarded without a reason or left open too long.

## What it does not do

- It does not notify anyone: each role consults its signals. Notifications can be added later as another reader.
- It does not resolve the signals: the role that provides the artifact does.

## Getting started

1. Install the skill in your agent (Claude Code shown; other agents that support [Agent Skills](https://agentskills.io/) load the same folder). It needs Python 3.8 or later.

   ```
   git clone https://github.com/egenini/signal-log ~/.claude/skills/signal-log
   ```

2. In your project, when an agent finds a gap in an artifact of another role, it records a signal; at the start of work in a role, ask: *"What signals do I have?"*

## Works with

- **[task-map](https://github.com/egenini/task-map)**: a task stopped by a signal names it in `unblocked-by`; with the reference `S` in `tasks/task-map.json`, task-map says when the signal is resolved.
- **[question-map](https://github.com/egenini/question-map)**: a signal that needs a decision is resolved with a question.

## Reference

### Commands

```
python <skill folder>/scripts/signal_log.py --lang en new "No transition for a cancelled note" --kind not-found --artifact EM-03 --role Design --found-by Construction --task T-012
python <skill folder>/scripts/signal_log.py list --role Design
python <skill folder>/scripts/signal_log.py repeats
python <skill folder>/scripts/signal_log.py check
```

### Files

Each signal is `signals/S-NNN-title.md`: a YAML header (status `open`, `resolved` or `discarded`; kind; artifact and block; the role that resolves it; found-by; task; optional assignee; resolution) and the sections Observed, Resolution and Log. A complete example is in [`references/example.md`](references/example.md); the instructions for the agent are in [`SKILL.md`](SKILL.md). Headings and generated text exist in English and Spanish.

### Tests

The requirements of the scripts are in [`tests/requirements/`](tests/requirements/) and their cases in [`tests/test-cases/GEC-01-signal-log.md`](tests/test-cases/GEC-01-signal-log.md); `python tests/run_cases.py` runs them.

### License

- Scripts (`scripts/`, `tests/`): [MIT](LICENSE).
- Text (`SKILL.md`, `references/`, this README): [CC BY 4.0](LICENSE-CC-BY-4.0.txt).
