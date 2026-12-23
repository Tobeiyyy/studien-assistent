"""Update the study assistant from its GitHub releases – without git, without touching anything personal.

    python _assistant/tools/update.py --notes    installed vs. newest version + what changed since (read-only)
    python _assistant/tools/update.py --apply    install the newest version (asks nothing – /update asks first)
    python _assistant/tools/update.py --check    background check for the hook: writes a small cache file, prints nothing

What an update replaces (the pack's own files):
    .claude/skills/<skill>/, .agents/skills/<skill>/   per skill folder that the new version contains
    _assistant/tools/, _assistant/setup/                file by file (files you added there stay)
    .claude/settings.json, .codex/rules/default.rules, _assistant/RULES.md, _assistant/VERSION, README.md,
    README.en.md, CLAUDE.md, LICENSE
    AGENTS.md                                           only while the assistant is not set up yet
What it never touches: AGENTS.md after setup, .claude/settings.local.json, .codex/hooks.json, _assistant/config.json,
memory, lernstand, notes, STATUS.md, the index, and every course folder. Before replacing anything it saves the old
pack files to _assistant/backup/vor-update-<version>-<date>.zip.
"""
import io
import json
import ssl
import sys
import time
import urllib.request
import zipfile
from datetime import datetime
from pathlib import Path

REPO = "Tobeiyyy/studien-assistent"
API = f"https://api.github.com/repos/{REPO}"
ASSET = "Studien-Assistent.zip"
PREFIX = "Studien-Assistent/"          # top folder inside the release zip

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
import paths  # noqa: E402

ROOT = TOOLS.parent.parent
VERSION_FILE = ROOT / "_assistant" / "VERSION"
CACHE = paths.LOCAL / "update.json"

SKILL_DIRS = (".claude/skills/", ".agents/skills/")
FILE_DIRS = ("_assistant/tools/", "_assistant/setup/")
PACK_FILES = {".claude/settings.json", ".codex/rules/default.rules", "_assistant/RULES.md", "_assistant/VERSION",
              "README.md", "README.en.md", "CLAUDE.md", "LICENSE"}
BOOTSTRAP_MARK = "noch nicht eingerichtet"   # in the bootstrap AGENTS.md shipped with the pack
HOOK = {"UserPromptSubmit": [{"hooks": [{"type": "command", "command": "pythonw",
                                         "args": ["${CLAUDE_PROJECT_DIR}/_assistant/tools/auto_check.py"],
                                         "timeout": 10}]}]}

UA = {"User-Agent": "StudyAssistant-update/1.0", "Accept": "application/vnd.github+json"}
try:  # same CA bundle as moodle_fetch.py
    import certifi
    SSL_CTX = ssl.create_default_context(cafile=certifi.where())
except ImportError:
    SSL_CTX = ssl.create_default_context()


class UpdateError(Exception):
    pass


def ver(s):
    """'v1.2.3' / '1.2.3' -> (1, 2, 3); anything unreadable -> (0,)."""
    try:
        return tuple(int(x) for x in s.strip().lstrip("vV").split("."))
    except (ValueError, AttributeError):
        return (0,)


def installed():
    try:
        return VERSION_FILE.read_text(encoding="utf-8").strip() or "0.0.0"
    except OSError:
        return "0.0.0"   # packs from before 1.0.0 have no VERSION file


def get(url, timeout=20):
    req = urllib.request.Request(url, headers=UA)
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=SSL_CTX) as r:
            return r.read()
    except Exception as e:  # noqa: BLE001 – one plain message for the student
        raise UpdateError(f"GitHub nicht erreichbar ({e.__class__.__name__}: {e}). Internet prüfen und später nochmal.")


def releases():
    """Published releases, newest first."""
    data = json.loads(get(f"{API}/releases?per_page=30"))
    rel = [r for r in data if not r.get("draft") and not r.get("prerelease")]
    return sorted(rel, key=lambda r: ver(r["tag_name"]), reverse=True)


# ---------------------------------------------------------------- --notes / --check
def cmd_notes():
    have = installed()
    rel = releases()
    if not rel:
        print(f"Installiert: v{have}. Es gibt noch keine veröffentlichte Version.")
        return
    newest = rel[0]["tag_name"].lstrip("vV")
    newer = [r for r in rel if ver(r["tag_name"]) > ver(have)]
    if not newer:
        print(f"Aktuell: v{have} ist die neueste Version – nichts zu tun.")
        return
    print(f"Installiert: v{have}   Neueste: v{newest}   ({len(newer)} neue Version(en))\n")
    for r in reversed(newer):  # oldest first, so the changes read in order
        date = (r.get("published_at") or "")[:10]
        print(f"## v{r['tag_name'].lstrip('vV')} ({date})\n{(r.get('body') or '').strip()}\n")


def cmd_check():
    """For the hook (runs detached): remember the newest version; auto_check.py announces it."""
    rel = releases()
    data = read_cache()
    data.update(checked=time.time(), latest=rel[0]["tag_name"].lstrip("vV") if rel else None)
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    CACHE.write_text(json.dumps(data), encoding="utf-8")


def read_cache():
    try:
        return json.loads(CACHE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


# ---------------------------------------------------------------- --apply
def is_pack_path(rel, agents_is_bootstrap):
    if rel.endswith("/"):
        return False
    if rel in PACK_FILES:
        return True
    if rel == "AGENTS.md":
        return agents_is_bootstrap
    if "/__pycache__/" in rel:
        return False
    return rel.startswith(SKILL_DIRS) or rel.startswith(FILE_DIRS)


def skill_folder(rel):
    """'.claude/skills/klausur/SKILL.md' -> '.claude/skills/klausur'."""
    for d in SKILL_DIRS:
        if rel.startswith(d):
            return d + rel[len(d):].split("/", 1)[0]
    return None


def backup(paths, old):
    dest = ROOT / "_assistant" / "backup" / f"vor-update-v{old}-{datetime.now():%Y%m%d-%H%M}.zip"
    dest.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(dest, "w", zipfile.ZIP_DEFLATED) as z:
        for rel in sorted(paths):
            p = ROOT / rel
            if p.is_file():
                z.write(p, rel)
    return dest


def migrate_hook():
    """Packs before 1.0.0 kept the Moodle hook in .claude/settings.json, which an update replaces.
    Move it to .claude/settings.local.json (personal, never replaced), in the shell-free form."""
    shared = ROOT / ".claude" / "settings.json"
    local = ROOT / ".claude" / "settings.local.json"
    try:
        old = json.loads(shared.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    hooks = old.get("hooks")
    if not hooks:
        return None
    try:
        loc = json.loads(local.read_text(encoding="utf-8")) if local.exists() else {}
    except ValueError:
        raise UpdateError(".claude/settings.local.json ist kein gültiges JSON – bitte erst reparieren, dann nochmal.")
    if loc.get("hooks"):
        return None  # already personal hooks there – leave them
    loc["hooks"] = HOOK if "auto_check.py" in json.dumps(hooks) else hooks
    local.write_text(json.dumps(loc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return local


def cmd_apply():
    have = installed()
    rel = releases()
    if not rel or ver(rel[0]["tag_name"]) <= ver(have):
        print(f"Aktuell: v{have} ist die neueste Version – nichts zu tun.")
        return
    tag = rel[0]["tag_name"].lstrip("vV")
    asset = next((a for a in rel[0].get("assets", []) if a.get("name") == ASSET), None)
    if not asset:
        raise UpdateError(f"Version v{tag} hat keine Datei {ASSET} – bitte später nochmal versuchen.")
    blob = get(asset["browser_download_url"], timeout=120)
    try:
        z = zipfile.ZipFile(io.BytesIO(blob))
    except zipfile.BadZipFile:
        raise UpdateError("Die heruntergeladene Datei ist kein gültiges Zip – nichts verändert.")
    names = z.namelist()
    if not all(n.startswith(PREFIX) for n in names):
        raise UpdateError("Unerwarteter Aufbau der Zip – nichts verändert.")
    shipped = z.read(PREFIX + "_assistant/VERSION").decode("utf-8").strip() if PREFIX + "_assistant/VERSION" in names else ""
    if ver(shipped) != ver(tag):
        raise UpdateError(f"Versionsnummer in der Zip ({shipped or '–'}) passt nicht zu v{tag} – nichts verändert.")

    agents = ROOT / "AGENTS.md"
    agents_text = agents.read_text(encoding="utf-8") if agents.exists() else ""
    agents_is_bootstrap = (not agents_text) or BOOTSTRAP_MARK in agents_text
    new = {n[len(PREFIX):]: n for n in names if is_pack_path(n[len(PREFIX):], agents_is_bootstrap)}
    for r in new:
        if ".." in Path(r).parts or Path(r).is_absolute():
            raise UpdateError("Unsicherer Pfad in der Zip – nichts verändert.")

    # what will be replaced or removed: every file in a shipped skill folder, plus the shipped files
    folders = {skill_folder(r) for r in new if skill_folder(r)}
    old_files = set(new)
    for f in folders:
        d = ROOT / f
        if d.is_dir():
            old_files |= {p.relative_to(ROOT).as_posix() for p in d.rglob("*") if p.is_file()}
    saved = backup(old_files, have)

    moved = migrate_hook()               # before settings.json is replaced
    for f in folders:                    # skill folders: replaced as a whole (removed files vanish)
        d = ROOT / f
        if d.is_dir():
            for p in sorted(d.rglob("*"), reverse=True):
                p.unlink() if p.is_file() else p.rmdir()
    for r, n in sorted(new.items()):
        dest = ROOT / r
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(z.read(n))

    print(f"Aktualisiert: v{have} → v{tag}. {len(new)} Pack-Dateien ersetzt.")
    print(f"Sicherung der alten Pack-Dateien: {saved.relative_to(ROOT).as_posix()}")
    if moved:
        print(f"Moodle-Hook nach {moved.relative_to(ROOT).as_posix()} verschoben (bleibt bei künftigen Updates erhalten).")
    if not agents_is_bootstrap and "_assistant/RULES.md" not in agents_text:
        print("AGENTS_UMBAU_NÖTIG: AGENTS.md ist noch im alten Format (persönliche Angaben + alle Regeln in einer Datei).")
    print("Unverändert: AGENTS.md (persönlich), Einstellungen in settings.local.json, Unterlagen, Lernstand, Notizen.")


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    arg = sys.argv[1] if len(sys.argv) > 1 else "--notes"
    try:
        {"--notes": cmd_notes, "--apply": cmd_apply, "--check": cmd_check}[arg]()
    except KeyError:
        print(__doc__)
        sys.exit(2)
    except UpdateError as e:
        print(f"Fehler: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
