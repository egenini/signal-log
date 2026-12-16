"""File store of the signal log: one Markdown file per signal in the signals/ folder.

Each signal is a Markdown file with a YAML front matter header. This is the only
module that knows the support: another store (an issue tracker with labels for
kind, artifact and role) offers the same methods and the rules in signal_log.py
stay as they are. It also reads the optional configuration signals/signal-log.json
and the roles of the project from the file it names.
Requires Python 3.8 or later; only the standard library is used.
"""

import json
import os
import re
import time
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path

CONFIG_FILENAME = "signal-log.json"
LOCK_FILENAME = ".create.lock"
LOCK_WAIT_SECONDS = 10
LOCK_STALE_SECONDS = 30
LOCK_POLL_SECONDS = 0.05
ID_PATTERN = re.compile(r"^S-(\d+)$")
ID_FORMAT = "S-{:03d}"
FRONT_MATTER_PATTERN = re.compile(r"\A---[ \t]*\r?\n(.*?)\r?\n---[ \t]*(?:\r?\n|\Z)(.*)\Z", re.S)
SECTION_TEMPLATE = r"^##[ \t]+(?:{})[ \t]*\r?$(.*?)(?=^##[ \t]|\Z)"
DATE_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}$")

# Sections of a signal, with their heading per language. The store reads both languages.
SECTIONS = {
    "observed": {"en": "Observed", "es": "Observado"},
    "resolution": {"en": "Resolution", "es": "Resolución"},
    "log": {"en": "Log", "es": "Registro"},
}


def id_number(signal_id):
    match = ID_PATTERN.match(signal_id or "")
    return int(match.group(1)) if match else 0


@dataclass
class Signal:
    id: str
    title: str
    status: str
    kind: str
    artifact: str
    block: str
    role: str  # the role that resolves it
    found_by: str  # the role that found it
    task: str  # the task where it was found, when there is one
    assignee: str  # optional: the person who resolves it
    resolution: str  # "fix", "task T-NNN" or "question C-NNN"; empty while open or when discarded
    created: str
    sections: dict
    ref: str
    extra: dict = field(default_factory=dict)

    @property
    def number(self):
        return id_number(self.id)

    def section(self, key):
        return self.sections.get(key, "")


def parse_front_matter(text):
    """Parse a flat YAML front matter with scalars and inline lists only."""
    match = FRONT_MATTER_PATTERN.match(text)
    if not match:
        return None, text
    data = {}
    for line in match.group(1).splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        key, separator, value = line.partition(":")
        if separator:
            data[key.strip()] = value.strip().strip("'\"")
    return data, match.group(2)


def read_sections(body):
    sections = {}
    for key, headings in SECTIONS.items():
        pattern = SECTION_TEMPLATE.format("|".join(re.escape(heading) for heading in headings.values()))
        found = re.search(pattern, body, re.M | re.S)
        if found:
            sections[key] = found.group(1).strip()
    return sections


def slugify(text, limit=50):
    ascii_text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    slug = re.sub(r"[^a-z0-9]+", "-", ascii_text.lower()).strip("-")
    return slug[:limit].rstrip("-") or "signal"


def read_roles_table(path):
    """Roles of the project from the first Markdown table of a file: {role: [people]}.

    The first column is the role, as the domain names it; the second, when there is one,
    the people who exercise it, separated by commas.
    """
    roles = {}
    in_table = False
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped.startswith("|"):
            if in_table:
                break
            continue
        cells = [cell.strip().strip("*`").strip() for cell in stripped.strip("|").split("|")]
        if not in_table:
            in_table = True  # header row
            continue
        if all(set(cell) <= set("-: ") for cell in cells):
            continue
        if cells and cells[0]:
            people = cells[1] if len(cells) > 1 else ""
            roles[cells[0]] = [person.strip() for person in people.split(",") if person.strip()]
    return roles


class FileStore:
    def __init__(self, folder):
        self.folder = Path(folder)

    def _files(self):
        if not self.folder.is_dir():
            return []
        return sorted(self.folder.glob("S-*.md"))

    def config(self):
        path = self.folder / CONFIG_FILENAME
        if not path.is_file():
            return {}
        return json.loads(path.read_text(encoding="utf-8"))

    def roles(self):
        """{role: [people]} from the roles file the configuration names; None when it names none."""
        roles_file = self.config().get("roles-file")
        if not roles_file:
            return None
        path = (self.folder / roles_file).resolve()
        return read_roles_table(path) if path.is_file() else {}

    def detect_language(self, languages):
        for path in self._files():
            body = path.read_text(encoding="utf-8")
            for language in languages:
                if re.search(rf"^##[ \t]+{re.escape(SECTIONS['log'][language])}[ \t]*\r?$", body, re.M):
                    return language
        return None

    def load(self):
        """Every signal of the folder. Returns (signals, issues); each issue is (text key, values)."""
        signals, issues = [], []
        for path in self._files():
            data, body = parse_front_matter(path.read_text(encoding="utf-8"))
            if data is None or not data.get("id"):
                issues.append(("issue.no_id", {"name": path.name}))
                continue
            created = data.get("created", "")
            signals.append(Signal(
                id=data["id"], title=data.get("title", ""), status=data.get("status", ""),
                kind=data.get("kind", ""), artifact=data.get("artifact", ""), block=data.get("block", ""),
                role=data.get("role", ""), found_by=data.get("found-by", ""), task=data.get("task", ""),
                assignee=data.get("assignee", ""), resolution=data.get("resolution", ""),
                created=created if DATE_PATTERN.match(created) else "",
                sections=read_sections(body), ref=path.name))
        return signals, issues

    def _acquire_lock(self):
        lock = self.folder / LOCK_FILENAME
        deadline = time.monotonic() + LOCK_WAIT_SECONDS
        while True:
            try:
                descriptor = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
                os.write(descriptor, str(os.getpid()).encode())
                os.close(descriptor)
                return lock
            except FileExistsError:
                try:
                    if time.time() - lock.stat().st_mtime > LOCK_STALE_SECONDS:
                        lock.unlink()
                        continue
                except FileNotFoundError:
                    continue
                if time.monotonic() > deadline:
                    raise SystemExit(f"Another process is creating a signal ({lock} exists); try again.")
                time.sleep(LOCK_POLL_SECONDS)

    def _taken_numbers(self):
        numbers = set()
        for path in self._files():
            data, _ = parse_front_matter(path.read_text(encoding="utf-8"))
            if data and data.get("id"):
                numbers.add(id_number(data["id"]))
        return numbers

    def create(self, fields, today, texts):
        """Assign the next id and write a new open signal. Returns (id, where it was written)."""
        self.folder.mkdir(parents=True, exist_ok=True)
        lock = self._acquire_lock()
        try:
            number = max(self._taken_numbers(), default=0) + 1
            while True:
                signal_id = ID_FORMAT.format(number)
                path = self.folder / f"{signal_id}-{slugify(fields['title'])}.md"
                try:
                    with path.open("x", encoding="utf-8") as handle:
                        handle.write(self._new_content(signal_id, fields, today, texts))
                    return signal_id, str(path)
                except FileExistsError:
                    number += 1
        finally:
            try:
                lock.unlink()
            except FileNotFoundError:
                pass

    @staticmethod
    def _new_content(signal_id, fields, today, texts):
        header = [
            "---",
            f"id: {signal_id}",
            f"title: {fields['title']}",
            "status: open",
            f"kind: {fields['kind']}",
            f"artifact: {fields['artifact']}",
            f"block: {fields.get('block') or ''}",
            f"role: {fields['role']}",
            f"found-by: {fields.get('found_by') or ''}",
            f"task: {fields.get('task') or ''}",
        ]
        if fields.get("assignee"):
            header.append(f"assignee: {fields['assignee']}")
        header += ["resolution: ", f"created: {today}", "---", ""]
        return "\n".join(header + [
            f"# {signal_id} · {fields['title']}",
            "",
            f"## {texts.heading('observed')}",
            "",
            fields.get("observed") or "",
            "",
            f"## {texts.heading('resolution')}",
            "",
            f"## {texts.heading('log')}",
            "",
            f"- {today}: {texts.get('new.created', found_by=fields.get('found_by') or '—', role=fields['role'])}",
            "",
        ])
