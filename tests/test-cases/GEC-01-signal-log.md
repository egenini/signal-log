---
id: GEC-01
title: Cases of signal-log
covers: [RF-001, RF-002, RF-003, RF-004]
---

# GEC-01 · Cases of signal-log

## Coverage

| Verifies | Cases |
|---|---|
| RF-001, ids and contents | C01 |
| RF-001, unknown kind | C02 |
| RF-001, language | C08 |
| RF-001, lock between sessions | Not covered |
| RF-002, open, oldest first | C03 |
| RF-002, role and person | C04 |
| RF-003, groups | C05 |
| RF-004, errors | C06 |
| RF-004, warnings | C07 |
| RF-004, clean | C08 |

## Preparation

- Python 3.8 or later.
- No fixture files: each case writes its signals, and the roles file when it needs one, in a new temporary folder.

## Cases

The cases are automated in `run_cases.py`; each one names its requirement. Each runs a command of `signal_log.py` with `--root` on the temporary folder (and `--today` when the age matters) and checks the exit code, the text of the answer and the files written.

## Execution

`python skills/signal-log/tests/run_cases.py` from the root of the framework, or `python run_cases.py` from this folder. It prints one line per case (PASS or FAIL, with the reason) and exits with 1 when a case fails.

## Evidence

The output of `run_cases.py`, kept in the Log of the question or the task that ran it.
