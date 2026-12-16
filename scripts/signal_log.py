#!/usr/bin/env python3
"""Signal log: what a role finds in an artifact that another role provides, kept as signals.

A signal is an issue addressed to the role that resolves it: its kind (from the
table of signals of Knowledge Assembly, section 5), the artifact and the block,
what was observed, who found it and in which task. The role that resolves it
fixes the artifact, opens a task or a question, or discards it with its reason,
and the resolution stays in the signal. Signals are kept after they are resolved,
so that the ones that repeat can be counted.

Usage, from the project root (signals live in signals/):
    signal_log.py [--lang en|es] new "Title" --kind KIND --artifact ID --role ROLE
                  [--block BLOCK] [--found-by ROLE] [--task T-NNN] [--assignee NAME] [--observed TEXT]
    signal_log.py [--lang en|es] list [--role ROLE[,ROLE]] [--person NAME] [--status open|resolved|discarded|all]
    signal_log.py [--lang en|es] repeats [--min N]
    signal_log.py [--lang en|es] check

The rules live here; file_store.py reads and writes the files. Another support
(an issue tracker) gets its own store with the same methods.
Requires Python 3.8 or later; only the standard library is used.
"""

import argparse
import datetime
import re
import sys
from pathlib import Path

from file_store import ID_PATTERN, SECTIONS, FileStore

LANGUAGES = ("en", "es")
DEFAULT_LANGUAGE = "en"
SIGNALS_FOLDER = "signals"
ERROR, WARNING = "error", "warning"
STATUSES = ("open", "resolved", "discarded")
# The kinds of signal of Knowledge Assembly, section 5 (Improvement).
KINDS = ("correction", "not-found", "contradiction", "validation", "review", "outdated", "incident",
         "repeated", "missing-type", "private-memory", "external-change", "periodic")
RESOLUTION_PATTERN = re.compile(r"^(fix|task T-\d+|question \S+)$")
DEFAULT_STALE_DAYS = 14
ARTIFACT_TYPE_PATTERN = re.compile(r"^([A-Za-z]+)-\d")

TEXTS = {
    "en": {
        "new.created": "Found by {found_by}; addressed to {role}.",
        "created": "Created {path}",
        "new.bad_kind": "Unknown kind '{value}'; expected one of {allowed}. No signal was written.",
        "list.title": "Signals",
        "list.title_open": "Open signals",
        "list.of": " of {who}",
        "list.none": "None.",
        "list.line": "{kind}, {artifact}; for {role}{assignee}; found by {found_by}{task}; {age}",
        "list.in_task": " in {task}",
        "list.age": "{days} days",
        "list.status": "{status}: {resolution}",
        "list.unknown_person": "{name} does not exercise any role in the roles file; only the signals assigned to {name} are listed.",
        "repeats.title": "Repeated signals",
        "repeats.intro": "Signals open or resolved (discarded ones are left out) that share a kind, an artifact type or the role that resolves them, {min} or more times.",
        "repeats.by_kind": "By kind",
        "repeats.by_type": "By artifact type",
        "repeats.by_kind_type": "By kind and artifact type",
        "repeats.by_role": "By role that resolves them",
        "repeats.none": "None.",
        "check.summary": "{signals} signals, {errors} errors, {warnings} warnings.",
        "issue.no_id": "{name}: has no header with an id; ignored.",
        "issue.duplicate_id": "{id}: duplicate id in {first} and {second}.",
        "issue.bad_id": "{id}: the id does not follow the S-NNN format.",
        "issue.bad_status": "{id}: unknown status '{value}'; expected one of {allowed}.",
        "issue.bad_kind": "{id}: unknown kind '{value}'; expected one of {allowed}.",
        "issue.no_artifact": "{id}: does not name the artifact.",
        "issue.no_role": "{id}: does not name the role that resolves it.",
        "issue.resolved_without_resolution": "{id}: is resolved and its resolution is not fix, task T-NNN or question ID.",
        "issue.discarded_without_reason": "{id}: is discarded with no reason in Resolution.",
        "issue.open_with_resolution": "{id}: is open and already has a resolution ({value}); close it or clear the resolution.",
        "issue.stale": "{id}: open for {days} days, for {role}.",
        "issue.unknown_role": "{id}: {field} '{value}' is not among the roles of the project ({file}).",
        "issue.bad_created": "{id}: created has '{value}'; expected YYYY-MM-DD.",
    },
    "es": {
        "new.created": "La encuentra {found_by}; dirigida a {role}.",
        "created": "Creada {path}",
        "new.bad_kind": "Tipo desconocido '{value}'; se espera uno de {allowed}. No se escribió ninguna señal.",
        "list.title": "Señales",
        "list.title_open": "Señales abiertas",
        "list.of": " de {who}",
        "list.none": "Ninguna.",
        "list.line": "{kind}, {artifact}; para {role}{assignee}; la encontró {found_by}{task}; {age}",
        "list.in_task": " en {task}",
        "list.age": "{days} días",
        "list.status": "{status}: {resolution}",
        "list.unknown_person": "{name} no ejerce ningún rol en el archivo de roles; se listan solo las señales asignadas a {name}.",
        "repeats.title": "Señales repetidas",
        "repeats.intro": "Señales abiertas o resueltas (sin las descartadas) que comparten tipo, tipo de artefacto o rol que las resuelve, {min} o más veces.",
        "repeats.by_kind": "Por tipo",
        "repeats.by_type": "Por tipo de artefacto",
        "repeats.by_kind_type": "Por tipo y tipo de artefacto",
        "repeats.by_role": "Por rol que las resuelve",
        "repeats.none": "Ninguna.",
        "check.summary": "{signals} señales, {errors} errores, {warnings} avisos.",
        "issue.no_id": "{name}: no tiene encabezado con id; se ignora.",
        "issue.duplicate_id": "{id}: identificador repetido en {first} y {second}.",
        "issue.bad_id": "{id}: el identificador no sigue el formato S-NNN.",
        "issue.bad_status": "{id}: estado desconocido '{value}'; se espera uno de {allowed}.",
        "issue.bad_kind": "{id}: tipo desconocido '{value}'; se espera uno de {allowed}.",
        "issue.no_artifact": "{id}: no nombra el artefacto.",
        "issue.no_role": "{id}: no nombra el rol que la resuelve.",
        "issue.resolved_without_resolution": "{id}: está resuelta y su resolución no es fix, task T-NNN ni question ID.",
        "issue.discarded_without_reason": "{id}: está descartada sin motivo en Resolución.",
        "issue.open_with_resolution": "{id}: está abierta y ya tiene resolución ({value}); cerrarla o borrar la resolución.",
        "issue.stale": "{id}: abierta hace {days} días, para {role}.",
        "issue.unknown_role": "{id}: {field} '{value}' no está entre los roles del proyecto ({file}).",
        "issue.bad_created": "{id}: created tiene '{value}'; se espera AAAA-MM-DD.",
    },
}


class Texts:
    def __init__(self, language):
        self.language = language
        self.table = TEXTS[language]

    def get(self, key, /, **values):
        return self.table[key].format(**values)

    def heading(self, section):
        return SECTIONS[section][self.language]


def artifact_type(artifact):
    """The type of an artifact from its id prefix (EM-03 -> EM), or its folder for a path."""
    match = ARTIFACT_TYPE_PATTERN.match(artifact or "")
    if match:
        return match.group(1)
    parent = Path(artifact or "").parent.as_posix()
    return parent if parent not in ("", ".") else (artifact or "—")


def age_in_days(created, today):
    try:
        return (today - datetime.date.fromisoformat(created)).days
    except ValueError:
        return None


class SignalLog:
    def __init__(self, store, texts, today):
        self.store, self.texts, self.today = store, texts, today
        loaded, load_issues = store.load()
        self.signals, self.issues = {}, []
        for signal in loaded:
            if signal.id in self.signals:
                self.issues.append((ERROR, texts.get("issue.duplicate_id", id=signal.id,
                                                     first=self.signals[signal.id].ref, second=signal.ref)))
                continue
            self.signals[signal.id] = signal
        self.issues += [(ERROR, texts.get(key, **values)) for key, values in load_issues]

    def ordered(self, signals):
        return sorted(signals, key=lambda s: (s.created or "9999-99-99", s.number))

    def roles_of(self, person):
        roles = self.store.roles() or {}
        return [role for role, people in roles.items() if person in people]

    def render_list(self, roles=None, person=None, status="open"):
        texts = self.texts
        wanted = set(roles or [])
        notes = []
        if person:
            person_roles = self.roles_of(person)
            if not person_roles:
                notes.append(texts.get("list.unknown_person", name=person))
            wanted |= set(person_roles)
        selected = []
        for signal in self.signals.values():
            if status != "all" and signal.status != status:
                continue
            if roles or person:
                if signal.role not in wanted and not (person and signal.assignee == person):
                    continue
            selected.append(signal)
        title = texts.get("list.title_open") if status == "open" else texts.get("list.title")
        who = ", ".join(([person] if person else []) + list(roles or []))
        out = [f"# {title}{texts.get('list.of', who=who) if who else ''}", ""]
        out += [note for note in notes] + ([""] if notes else [])
        if not selected:
            out.append(texts.get("list.none"))
        for signal in self.ordered(selected):
            days = age_in_days(signal.created, self.today)
            line = texts.get("list.line", kind=signal.kind or "—",
                             artifact=signal.artifact + (f" · {signal.block}" if signal.block else ""),
                             role=signal.role or "—", assignee=f" ({signal.assignee})" if signal.assignee else "",
                             found_by=signal.found_by or "—",
                             task=texts.get("list.in_task", task=signal.task) if signal.task else "",
                             age=texts.get("list.age", days=days) if days is not None else "—")
            if signal.status != "open":
                line += "; " + texts.get("list.status", status=signal.status, resolution=signal.resolution or "—")
            out.append(f"- **{signal.id}** · {signal.title} ({line})")
        return "\n".join(out).rstrip() + "\n"

    def render_repeats(self, minimum=2):
        texts = self.texts
        counted = [s for s in self.signals.values() if s.status != "discarded"]
        groupings = [
            ("repeats.by_kind", lambda s: s.kind or "—"),
            ("repeats.by_type", lambda s: artifact_type(s.artifact)),
            ("repeats.by_kind_type", lambda s: f"{s.kind or '—'} · {artifact_type(s.artifact)}"),
            ("repeats.by_role", lambda s: s.role or "—"),
        ]
        out = [f"# {texts.get('repeats.title')}", "", texts.get("repeats.intro", min=minimum), ""]
        for title, key in groupings:
            groups = {}
            for signal in self.ordered(counted):
                groups.setdefault(key(signal), []).append(signal.id)
            found = sorted(((k, v) for k, v in groups.items() if len(v) >= minimum), key=lambda item: (-len(item[1]), item[0]))
            out += [f"## {texts.get(title)}", ""]
            out += [f"- {k} ({len(v)}): {', '.join(v)}" for k, v in found] or [texts.get("repeats.none")]
            out.append("")
        return "\n".join(out).rstrip() + "\n"

    def check(self):
        texts, issues = self.texts, list(self.issues)
        roles = self.store.roles()
        roles_file = self.store.config().get("roles-file", "")
        stale_days = int(self.store.config().get("stale-days", DEFAULT_STALE_DAYS))

        def add(severity, key, **values):
            issues.append((severity, texts.get(key, **values)))

        for signal in sorted(self.signals.values(), key=lambda s: s.number):
            sid = signal.id
            if not ID_PATTERN.match(sid):
                add(ERROR, "issue.bad_id", id=sid)
            if signal.status not in STATUSES:
                add(ERROR, "issue.bad_status", id=sid, value=signal.status, allowed=", ".join(STATUSES))
            if signal.kind not in KINDS:
                add(ERROR, "issue.bad_kind", id=sid, value=signal.kind, allowed=", ".join(KINDS))
            if not signal.artifact:
                add(ERROR, "issue.no_artifact", id=sid)
            if not signal.role:
                add(ERROR, "issue.no_role", id=sid)
            if not signal.created:
                add(WARNING, "issue.bad_created", id=sid, value="")
            if signal.status == "resolved" and not RESOLUTION_PATTERN.match(signal.resolution):
                add(ERROR, "issue.resolved_without_resolution", id=sid)
            if signal.status == "discarded" and not signal.section("resolution"):
                add(ERROR, "issue.discarded_without_reason", id=sid)
            if signal.status == "open" and signal.resolution:
                add(WARNING, "issue.open_with_resolution", id=sid, value=signal.resolution)
            if signal.status == "open":
                days = age_in_days(signal.created, self.today)
                if days is not None and days > stale_days:
                    add(WARNING, "issue.stale", id=sid, days=days, role=signal.role or "—")
            if roles is not None:
                for field_name, value in (("role", signal.role), ("found-by", signal.found_by)):
                    if value and value not in roles:
                        add(WARNING, "issue.unknown_role", id=sid, field=field_name, value=value, file=roles_file)
        return issues


def as_list(value):
    return [item.strip() for item in (value or "").split(",") if item.strip()]


def main(argv=None):
    parser = argparse.ArgumentParser(description="Signal log: problems found in artifacts, addressed to the role that resolves them.")
    parser.add_argument("--lang", choices=LANGUAGES, help="language of the generated text (default: detected)")
    parser.add_argument("--root", default=".", help="project root (default: current folder)")
    parser.add_argument("--today", help=argparse.SUPPRESS)
    sub = parser.add_subparsers(dest="command", required=True)
    new = sub.add_parser("new", help="record a signal")
    new.add_argument("title")
    new.add_argument("--kind", required=True, help="one of " + ", ".join(KINDS))
    new.add_argument("--artifact", required=True, help="the id of the artifact, or its path")
    new.add_argument("--role", required=True, help="the role that resolves it")
    new.add_argument("--block", default="")
    new.add_argument("--found-by", default="", help="the role that found it")
    new.add_argument("--task", default="", help="the task where it was found")
    new.add_argument("--assignee", default="", help="the person who resolves it, when the organization assigns one")
    new.add_argument("--observed", default="", help="what was observed")
    listing = sub.add_parser("list", help="the signals of a role or a person; open ones by default")
    listing.add_argument("--role", default="")
    listing.add_argument("--person", default="")
    listing.add_argument("--status", choices=STATUSES + ("all",), default="open")
    repeats = sub.add_parser("repeats", help="signals that share a kind, an artifact type or a role")
    repeats.add_argument("--min", type=int, default=2)
    sub.add_parser("check", help="validate the signals")
    args = parser.parse_args(argv)

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    store = FileStore(Path(args.root) / SIGNALS_FOLDER)
    language = args.lang or store.detect_language(LANGUAGES) or DEFAULT_LANGUAGE
    texts = Texts(language)
    today = datetime.date.fromisoformat(args.today) if args.today else datetime.date.today()

    if args.command == "new":
        if args.kind not in KINDS:
            print(texts.get("new.bad_kind", value=args.kind, allowed=", ".join(KINDS)), file=sys.stderr)
            return 1
        fields = dict(title=args.title, kind=args.kind, artifact=args.artifact, block=args.block, role=args.role,
                      found_by=args.found_by, task=args.task, assignee=args.assignee, observed=args.observed)
        _, path = store.create(fields, today.isoformat(), texts)
        print(texts.get("created", path=path))
        return 0
    log = SignalLog(store, texts, today)
    if args.command == "list":
        print(log.render_list(as_list(args.role), args.person or None, args.status), end="")
        return 0
    if args.command == "repeats":
        print(log.render_repeats(args.min), end="")
        return 0
    issues = log.check()
    for severity, text in sorted(issues, key=lambda item: item[0] != ERROR):
        print(f"{severity.upper()}: {text}")
    errors = sum(1 for severity, _ in issues if severity == ERROR)
    print(texts.get("check.summary", signals=len(log.signals), errors=errors, warnings=len(issues) - errors))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
