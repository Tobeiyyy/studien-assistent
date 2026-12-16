"""Hook helper, runs on every message (UserPromptSubmit hook in .claude/settings.local.json / .codex/hooks.json).

1. Once a day it starts a background check for a new version of the assistant (update.py --check) and, when one is
   out, tells Claude once per version – Claude mentions it in one line; installing stays the student's choice (/update).
2. When the last Moodle pull is older than 6 hours it starts moodle_fetch.py in the background.

It must be instant: it only compares file dates and starts detached processes. Prints one line for Claude when there
is something to say, nothing otherwise. Never fails loudly – a broken check must not block the student's message.
"""
import json
import os
import subprocess
import sys
import time
from pathlib import Path

MAX_AGE = 6 * 3600
LOCK_AGE = 30 * 60  # a pull that started less than 30 min ago is still running (or failed) – don't start another
UPDATE_EVERY = 24 * 3600

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent.parent
LAST_RUN = TOOLS.parent / "moodle" / "last-run.md"
APP = Path(os.environ.get("APPDATA", str(Path.home()))) / "StudyAssistant"
LOCAL = Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "StudyAssistant"
LOCK = LOCAL / "fetch.lock"
UPDATE_CACHE = LOCAL / "update.json"
UPDATE_LOCK = LOCAL / "update.lock"
FLAGS = 0x00000008 | 0x08000000 if os.name == "nt" else 0  # DETACHED_PROCESS | CREATE_NO_WINDOW


def say(text):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")  # hook output is read as UTF-8; Windows pipes default to cp1252
    print(text)


def start(args, log_name, label):
    pyw = Path(sys.executable).with_name("pythonw.exe")
    exe = str(pyw if pyw.exists() else sys.executable)
    log = open(LOCAL / log_name, "a", encoding="utf-8")
    log.write(f"\n===== {time.strftime('%Y-%m-%d %H:%M')} ({label})\n")
    log.flush()
    subprocess.Popen([exe, str(TOOLS / args[0])] + args[1:], cwd=str(ROOT),
                     stdin=subprocess.DEVNULL, stdout=log, stderr=log, creationflags=FLAGS, close_fds=True)


def ver(s):
    try:
        return tuple(int(x) for x in str(s).strip().lstrip("vV").split("."))
    except ValueError:
        return (0,)


def update_check(now):
    try:
        cache = json.loads(UPDATE_CACHE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        cache = {}
    if now - cache.get("checked", 0) > UPDATE_EVERY and not (
            UPDATE_LOCK.exists() and now - UPDATE_LOCK.stat().st_mtime < LOCK_AGE):
        UPDATE_LOCK.write_text(str(now), encoding="utf-8")
        start(["update.py", "--check"], "update.log", "auto_check")
    latest = cache.get("latest")
    try:
        have = (ROOT / "_assistant" / "VERSION").read_text(encoding="utf-8").strip()
    except OSError:
        have = "0.0.0"
    if latest and ver(latest) > ver(have) and cache.get("announced") != latest:
        cache["announced"] = latest
        UPDATE_CACHE.write_text(json.dumps(cache), encoding="utf-8")
        say(f"Update verfügbar: Studien-Assistent v{latest} (installiert: v{have}). Einmal kurz erwähnen, in einer "
            "Zeile: `/update` (ChatGPT: `$update`) zeigt, was neu ist, und installiert erst nach Bestätigung.")


def moodle_check(now):
    if not (APP / "moodle_token.txt").exists():
        return  # Moodle not set up (yet) – nothing to do
    last = LAST_RUN.stat().st_mtime if LAST_RUN.exists() else 0
    if now - last < MAX_AGE:
        return
    if LOCK.exists() and now - LOCK.stat().st_mtime < LOCK_AGE:
        return
    LOCK.write_text(str(now), encoding="utf-8")
    start(["moodle_fetch.py"], "moodle_fetch.log", "auto_check")  # same log the scheduled pull uses
    hours = "noch nie" if not last else f"vor {int((now - last) // 3600)} h"
    say(f"Moodle-Abruf im Hintergrund gestartet (letzter Abruf: {hours}). "
        "Neue Dateien stehen in ein paar Minuten in _assistant/moodle/last-run.md – kurz erwähnen, wenn relevant.")


def main():
    LOCAL.mkdir(parents=True, exist_ok=True)
    now = time.time()
    for check in (update_check, moodle_check):
        try:
            check(now)
        except Exception:
            pass


if __name__ == "__main__":
    main()
