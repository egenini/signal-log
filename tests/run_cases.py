"""Cases of signal-log: each builds a small project in a temporary folder and runs the script."""
import json, re, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = HERE.parent / "scripts/signal_log.py"
results = []


def case(name, ok, detail=""):
    results.append(ok)
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else " -- " + detail))


def project():
    return Path(tempfile.mkdtemp(prefix="signallog-"))


def run(root, *args):
    done = subprocess.run([sys.executable, str(SCRIPT), "--root", str(root), *args],
                          capture_output=True, text=True, encoding="utf-8")
    return done.returncode, done.stdout + done.stderr


def signal(root, sid, title, status="open", kind="not-found", artifact="EM-03", block="Transitions", role="Design",
           found_by="Construction", task="T-012", resolution="", created="2026-12-01", reason="", assignee=""):
    folder = root / "signals"
    folder.mkdir(parents=True, exist_ok=True)
    header = [f"id: {sid}", f"title: {title}", f"status: {status}", f"kind: {kind}", f"artifact: {artifact}",
              f"block: {block}", f"role: {role}", f"found-by: {found_by}", f"task: {task}",
              f"resolution: {resolution}", f"created: {created}"] + ([f"assignee: {assignee}"] if assignee else [])
    (folder / f"{sid}-{title.lower().replace(' ', '-')}.md").write_text(
        "---\n" + "\n".join(header) + "\n---\n\n" + f"# {sid} · {title}\n\n## Observed\n\nIt is missing.\n\n"
        + f"## Resolution\n\n{reason}\n\n## Log\n\n- {created}: Created.\n", encoding="utf-8")


def roles_file(root, rows):
    (root / "docs").mkdir(parents=True, exist_ok=True)
    (root / "docs" / "roles.md").write_text("# Roles\n\n| Role | People |\n|---|---|\n"
                                            + "".join(f"| {r} | {p} |\n" for r, p in rows), encoding="utf-8")
    (root / "signals").mkdir(parents=True, exist_ok=True)
    (root / "signals" / "signal-log.json").write_text(json.dumps({"roles-file": "../docs/roles.md"}), encoding="utf-8")


def section(text, title):
    match = re.search(r"^## " + re.escape(title) + r"\s*$", text, re.M)
    if not match:
        return ""
    rest = text[match.end():]
    end = re.search(r"^## ", rest, re.M)
    return rest[:end.start()] if end else rest


# C01 new
root = project()
code, out = run(root, "--lang", "en", "--today", "2026-12-16", "new", "No transition for a cancelled note", "--kind", "not-found",
                "--artifact", "EM-03", "--block", "Transitions", "--role", "Design", "--found-by", "Construction",
                "--task", "T-012", "--observed", "The state model does not say what happens.")
run(root, "new", "Second", "--kind", "review", "--artifact", "RF-004", "--role", "Analysis")
files = sorted(p.name for p in (root / "signals").glob("S-*.md"))
text = (root / "signals" / files[0]).read_text(encoding="utf-8") if files else ""
case("C01 RF-001 new assigns ids and writes the header and sections",
     code == 0 and files == ["S-001-no-transition-for-a-cancelled-note.md", "S-002-second.md"]
     and "status: open" in text and "kind: not-found" in text and "artifact: EM-03" in text and "role: Design" in text
     and "found-by: Construction" in text and "task: T-012" in text and "created: 2026-12-16" in text
     and "## Observed\n\nThe state model does not say what happens." in text and "## Resolution" in text
     and "- 2026-12-16: Found by Construction; addressed to Design." in text, str(files) + text)

# C02 unknown kind
root = project()
code, out = run(root, "new", "Bad", "--kind", "gap", "--artifact", "EM-03", "--role", "Design")
written = list((root / "signals").glob("S-*.md")) if (root / "signals").exists() else []
case("C02 RF-001 new rejects an unknown kind and writes nothing",
     code == 1 and "Unknown kind 'gap'" in out and not written, out)

# C03 list open, oldest first, and all
root = project()
signal(root, "S-001", "Newer", created="2026-12-10")
signal(root, "S-002", "Older", created="2026-12-02")
signal(root, "S-003", "Closed", status="resolved", resolution="task T-020")
code, out = run(root, "--today", "2026-12-16", "list")
code2, out2 = run(root, "list", "--status", "all")
case("C03 RF-002 list shows the open signals, oldest first, with their age; --status all adds the resolution",
     code == 0 and out.index("S-002") < out.index("S-001") and "S-003" not in out and "14 days" in out
     and "found by Construction in T-012" in out and "S-003" in out2 and "resolved: task T-020" in out2, out + out2)

# C04 list by role and by person
root = project()
roles_file(root, [("Design", "Ana, Luis"), ("Analysis", "Marta"), ("QA", "Luis")])
signal(root, "S-001", "For design", role="Design")
signal(root, "S-002", "For analysis", role="Analysis")
signal(root, "S-003", "For QA", role="QA")
signal(root, "S-004", "Assigned to Pia", role="Analysis", assignee="Pia")
_, by_role = run(root, "list", "--role", "Design,QA")
_, luis = run(root, "list", "--person", "Luis")
_, pia = run(root, "list", "--person", "Pia")
case("C04 RF-002 list filters by roles, and by a person through the roles file and the assignee",
     "S-001" in by_role and "S-003" in by_role and "S-002" not in by_role
     and "S-001" in luis and "S-003" in luis and "S-002" not in luis and "S-004" not in luis
     and "S-004" in pia and "S-002" not in pia and "Pia does not exercise any role" in pia, by_role + luis + pia)

# C05 repeats
root = project()
signal(root, "S-001", "A", kind="not-found", artifact="EM-03", role="Design")
signal(root, "S-002", "B", kind="not-found", artifact="EM-07", role="Design", status="resolved", resolution="fix")
signal(root, "S-003", "C", kind="contradiction", artifact="RF-004", role="Analysis")
signal(root, "S-004", "D", kind="not-found", artifact="EM-09", role="Design", status="discarded", reason="Not a gap.")
code, out = run(root, "repeats")
case("C05 RF-003 repeats groups by kind, artifact type and role, leaving out discarded signals",
     code == 0 and "- not-found (2): S-001, S-002" in section(out, "By kind")
     and "- EM (2): S-001, S-002" in section(out, "By artifact type")
     and "- not-found · EM (2)" in section(out, "By kind and artifact type")
     and "- Design (2)" in section(out, "By role that resolves them") and "S-004" not in out
     and "contradiction" not in out, out)

# C06 check errors
root = project()
signal(root, "S-001", "Bad kind", kind="gap")
signal(root, "S-002", "Bad status", status="closed")
signal(root, "S-003", "No resolution", status="resolved")
signal(root, "S-004", "No reason", status="discarded")
signal(root, "S-005", "No artifact", artifact="")
signal(root, "S-006", "Good resolution", status="resolved", resolution="question C-014")
code, out = run(root, "check")
case("C06 RF-004 check reports the errors and exits with 1",
     code == 1 and "ERROR: S-001: unknown kind 'gap'" in out and "ERROR: S-002: unknown status 'closed'" in out
     and "ERROR: S-003: is resolved and its resolution" in out and "ERROR: S-004: is discarded with no reason" in out
     and "ERROR: S-005: does not name the artifact" in out and "S-006" not in out and "6 signals, 5 errors" in out, out)

# C07 check warnings
root = project()
roles_file(root, [("Design", "Ana"), ("Construction", "Luis")])
signal(root, "S-001", "Old", created="2026-11-01")
signal(root, "S-002", "Unknown role", role="Desing", created="2026-12-15")
signal(root, "S-003", "Open but resolved", resolution="fix", created="2026-12-15")
code, out = run(root, "--today", "2026-12-16", "check")
case("C07 RF-004 check warns of stale signals, unknown roles and an open signal with a resolution, and exits with 0",
     code == 0 and "WARNING: S-001: open for 45 days, for Design." in out
     and "WARNING: S-002: role 'Desing' is not among the roles of the project (../docs/roles.md)." in out
     and "WARNING: S-003: is open and already has a resolution (fix)" in out and "0 errors, 3 warnings" in out, out)

# C08 clean project and Spanish
root = project()
run(root, "--lang", "es", "new", "Falta", "--kind", "not-found", "--artifact", "EM-03", "--role", "Diseño")
code, out = run(root, "check")
_, listing = run(root, "list")
case("C08 RF-001 RF-004 a clean project has no findings, and the language is detected from the files",
     code == 0 and "1 señales, 0 errores, 0 avisos." in out and listing.startswith("# Señales abiertas"), out + listing)

print("%d of %d cases pass" % (sum(results), len(results)))
sys.exit(0 if all(results) else 1)
