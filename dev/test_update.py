"""Offline test of _assistant/tools/update.py and auto_check.py against a faked GitHub.

    python dev/test_update.py [old-zip]

Uses dist/Studien-Assistent.zip (run dev/build_release.py first) as the "latest release". The optional old zip
(a pack from before 1.0.0) is used for the migration scenario. Nothing touches the network or the real
%LOCALAPPDATA% – everything runs in a temp folder.
"""
import importlib.util
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
NEW_ZIP = REPO / "dist" / "Studien-Assistent.zip"
OLD_ZIP = Path(sys.argv[1]) if len(sys.argv) > 1 else None
FAILS = []


def check(cond, msg):
    print(("  ok   " if cond else "  FAIL ") + msg)
    if not cond:
        FAILS.append(msg)


def unpack(zip_path, dest):
    with zipfile.ZipFile(zip_path) as z:
        z.extractall(dest)
    return dest / "Studien-Assistent"


def load_update(root, release_zip_bytes, tag, local):
    """Import a fresh copy of update.py bound to `root`, with GitHub faked."""
    spec = importlib.util.spec_from_file_location(f"upd{id(root)}", REPO / "_assistant/tools/update.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    m.ROOT = root
    m.VERSION_FILE = root / "_assistant" / "VERSION"
    m.CACHE = local / "update.json"
    rel = [{"tag_name": tag, "draft": False, "prerelease": False, "published_at": "2026-12-16T10:00:00Z",
            "body": "- Teständerung", "assets": [{"name": "Studien-Assistent.zip",
                                                    "browser_download_url": "https://example.invalid/zip"}]}]

    def fake_get(url, timeout=20):
        if url.endswith("/zip"):
            return release_zip_bytes
        if "/releases" in url:
            return json.dumps(rel).encode()
        raise AssertionError(url)
    m.get = fake_get
    return m


def run(m, fn):
    buf = io.StringIO()
    old, sys.stdout = sys.stdout, buf
    try:
        try:
            fn()
            code = 0
        except m.UpdateError as e:
            print(f"Fehler: {e}")
            code = 1
    finally:
        sys.stdout = old
    return code, buf.getvalue()


def fake_setup_old(root):
    """Make an unpacked pre-1.0 pack look like a set-up student's folder."""
    (root / "AGENTS.md").write_text("# Studienassistent – WINF\n\nYou are Max's central study assistant.\n"
                                    "| 3 | Semester 3 (WS 2026-27)/KoRe | KoRe | Moodle | – |\n"
                                    "Bei KoRe immer mit Excel-Beispielen erklären.\n", encoding="utf-8")
    s = root / ".claude" / "settings.json"
    d = json.loads(s.read_text(encoding="utf-8"))
    d.setdefault("hooks", {"UserPromptSubmit": [{"hooks": [{"type": "command",
                 "command": 'python "${CLAUDE_PROJECT_DIR}/_assistant/tools/auto_check.py"', "timeout": 10}]}]})
    s.write_text(json.dumps(d, indent=2), encoding="utf-8")
    (root / ".codex").mkdir(exist_ok=True)
    (root / ".codex" / "hooks.json").write_text('{"hooks": {"mine": true}}', encoding="utf-8")
    (root / "_assistant" / "config.json").write_text('{"moodle_url": "https://moodle.example.edu"}', encoding="utf-8")
    kore = root / "Semester 3 (WS 2026-27)" / "KoRe"
    kore.mkdir(parents=True)
    (kore / "VL1.pdf").write_bytes(b"%PDF-1.4 fake")
    (root / "_assistant" / "lernstand" / "KoRe.md").write_text("## ▶ Hier weitermachen\nDB-Rechnung", encoding="utf-8")
    (root / "_assistant" / "memory" / "lernvorlieben.md").write_text("kurz bitte", encoding="utf-8")
    (root / ".claude" / "skills" / "meins").mkdir(parents=True)
    (root / ".claude" / "skills" / "meins" / "SKILL.md").write_text("eigener Skill", encoding="utf-8")
    (root / ".claude" / "skills" / "klausur" / "notiz.md").write_text("alt, im Pack-Skill", encoding="utf-8")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if not NEW_ZIP.exists():
        sys.exit("dist/Studien-Assistent.zip missing – run dev/build_release.py first")
    new_bytes = NEW_ZIP.read_bytes()
    tag = "v" + zipfile.ZipFile(NEW_ZIP).read("Studien-Assistent/_assistant/VERSION").decode().strip()
    tmp = Path(tempfile.mkdtemp(prefix="sa-test-"))
    try:
        if OLD_ZIP:
            print(f"\n1. Alte, eingerichtete Installation → {tag}")
            root = unpack(OLD_ZIP, tmp / "old")
            fake_setup_old(root)
            before_agents = (root / "AGENTS.md").read_text(encoding="utf-8")
            m = load_update(root, new_bytes, tag, tmp / "local1")
            code, out = run(m, m.cmd_notes)
            check(code == 0 and "Installiert: v0.0.0" in out and "Teständerung" in out, "--notes zeigt alte Version und Änderungen")
            code, out = run(m, m.cmd_apply)
            print("   " + out.strip().replace("\n", "\n   "))
            check(code == 0, "--apply läuft durch")
            check((root / "_assistant/VERSION").read_text().strip() == tag[1:], "VERSION ist neu")
            check((root / "_assistant/RULES.md").exists(), "RULES.md ist da")
            check((root / ".claude/skills/update/SKILL.md").exists() and (root / ".agents/skills/update/SKILL.md").exists(), "/update-Skill für beide Apps da")
            check((root / ".claude/skills/meins/SKILL.md").exists(), "eigener Skill bleibt")
            check(not (root / ".claude/skills/klausur/notiz.md").exists(), "Fremddatei im Pack-Skill wird entfernt (ist in der Sicherung)")
            check((root / "AGENTS.md").read_text(encoding="utf-8") == before_agents, "persönliche AGENTS.md unverändert")
            check("AGENTS_UMBAU_NÖTIG" in out, "Umbau der alten AGENTS.md wird gemeldet")
            sj = json.loads((root / ".claude/settings.json").read_text(encoding="utf-8"))
            check("hooks" not in sj and not any("pip install --user *" in a for a in sj["permissions"]["allow"]), "settings.json neu: ohne Hook, ohne pip-Wildcard")
            check(sj.get("promptSuggestionEnabled") is False, "Eingabe-Vorschläge aus")
            loc = json.loads((root / ".claude/settings.local.json").read_text(encoding="utf-8"))
            h = loc["hooks"]["UserPromptSubmit"][0]["hooks"][0]
            check(h["command"] == "pythonw" and h["args"][0].endswith("auto_check.py"), "Hook nach settings.local.json, ohne Shell")
            check((root / ".codex/hooks.json").read_text(encoding="utf-8") == '{"hooks": {"mine": true}}', ".codex/hooks.json unverändert")
            check("moodle.example.edu" in (root / "_assistant/config.json").read_text(encoding="utf-8"), "config.json unverändert")
            check((root / "Semester 3 (WS 2026-27)/KoRe/VL1.pdf").read_bytes() == b"%PDF-1.4 fake", "Unterlagen unverändert")
            check("DB-Rechnung" in (root / "_assistant/lernstand/KoRe.md").read_text(encoding="utf-8"), "Lernstand unverändert")
            check((root / "_assistant/memory/lernvorlieben.md").read_text(encoding="utf-8") == "kurz bitte", "Lernvorlieben unverändert")
            backups = list((root / "_assistant/backup").glob("vor-update-v0.0.0-*.zip"))
            check(len(backups) == 1, "Sicherung angelegt")
            if backups:
                bn = zipfile.ZipFile(backups[0]).namelist()
                check(".claude/settings.json" in bn and ".claude/skills/klausur/notiz.md" in bn, "Sicherung enthält alte settings.json und Fremddatei")
            code, out = run(m, m.cmd_apply)
            check("nichts zu tun" in out, "zweites --apply: nichts zu tun")

        print(f"\n2. Frische, nicht eingerichtete Installation (alte Bootstrap-AGENTS.md) → {tag}")
        root = unpack(NEW_ZIP, tmp / "fresh")
        (root / "_assistant/VERSION").write_text("0.9.0", encoding="utf-8")
        (root / "AGENTS.md").write_text("# Studienassistent – noch nicht eingerichtet\nalt", encoding="utf-8")
        m = load_update(root, new_bytes, tag, tmp / "local2")
        code, out = run(m, m.cmd_apply)
        check(code == 0 and "AGENTS_UMBAU" not in out, "--apply ohne Umbau-Meldung")
        check("alt" not in (root / "AGENTS.md").read_text(encoding="utf-8"), "Bootstrap-AGENTS.md wird ersetzt")

        print("\n3. Kaputte Version in der Zip → nichts wird verändert")
        root = unpack(NEW_ZIP, tmp / "bad")
        (root / "_assistant/VERSION").write_text("0.9.0", encoding="utf-8")
        snap = {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}
        m = load_update(root, new_bytes, "v9.9.9", tmp / "local3")
        code, out = run(m, m.cmd_apply)
        check(code == 1 and "passt nicht" in out, "Versions-Prüfung schlägt an")
        check(snap == {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}, "kein Byte verändert")

        print("\n4. Hook-Meldung: einmal pro Version")
        root = unpack(NEW_ZIP, tmp / "hook")
        (root / "_assistant/VERSION").write_text("0.9.0", encoding="utf-8")
        mac = sys.platform == "darwin"  # same folders as _assistant/tools/paths.py
        local = tmp / "local4" / ("Library/Application Support/StudyAssistant" if mac else "StudyAssistant")
        local.mkdir(parents=True)
        import time
        (local / "update.json").write_text(json.dumps({"checked": time.time(), "latest": tag[1:]}), encoding="utf-8")
        env = dict(os.environ, LOCALAPPDATA=str(tmp / "local4"), APPDATA=str(tmp / "app4"))
        if mac:
            env["HOME"] = str(tmp / "local4")
        hook = [sys.executable, str(root / "_assistant/tools/auto_check.py")]
        o1 = subprocess.run(hook, env=env, capture_output=True, text=True, encoding="utf-8").stdout
        o2 = subprocess.run(hook, env=env, capture_output=True, text=True, encoding="utf-8").stdout
        check("Update verfügbar" in o1 and tag[1:] in o1, "erste Nachricht: Update gemeldet")
        check(o2.strip() == "", "zweite Nachricht: still")
        (root / "_assistant/VERSION").write_text(tag[1:], encoding="utf-8")
        (local / "update.json").write_text(json.dumps({"checked": time.time(), "latest": tag[1:]}), encoding="utf-8")
        o3 = subprocess.run(hook, env=env, capture_output=True, text=True, encoding="utf-8").stdout
        check(o3.strip() == "", "aktuelle Version: keine Meldung")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print(f"\n{'ALLE TESTS OK' if not FAILS else f'{len(FAILS)} FEHLGESCHLAGEN'}")
    sys.exit(1 if FAILS else 0)


if __name__ == "__main__":
    main()
