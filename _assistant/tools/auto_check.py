"""Hook helper: start a background Moodle pull when the last one is older than 6 hours.

Runs on every message (UserPromptSubmit hook in .claude/settings.json), so it must be instant: it only compares
two file dates and, if needed, starts moodle_fetch.py detached. Prints one line for Claude when it starts a pull,
nothing otherwise. Never fails loudly – a broken check must not block the student's message.
"""
import os
import subprocess
import sys
import time
from pathlib import Path

MAX_AGE = 6 * 3600
LOCK_AGE = 30 * 60  # a pull that started less than 30 min ago is still running (or failed) – don't start another

TOOLS = Path(__file__).resolve().parent
LAST_RUN = TOOLS.parent / "moodle" / "last-run.md"
APP = Path(os.environ.get("APPDATA", str(Path.home()))) / "StudyAssistant"
LOCK = Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "StudyAssistant" / "fetch.lock"


def main():
    if not (APP / "moodle_token.txt").exists():
        return  # Moodle not set up (yet) – nothing to do
    now = time.time()
    last = LAST_RUN.stat().st_mtime if LAST_RUN.exists() else 0
    if now - last < MAX_AGE:
        return
    if LOCK.exists() and now - LOCK.stat().st_mtime < LOCK_AGE:
        return
    LOCK.parent.mkdir(parents=True, exist_ok=True)
    LOCK.write_text(str(now), encoding="utf-8")
    pyw = Path(sys.executable).with_name("pythonw.exe")
    exe = str(pyw if pyw.exists() else sys.executable)
    flags = 0x00000008 | 0x08000000 if os.name == "nt" else 0  # DETACHED_PROCESS | CREATE_NO_WINDOW
    log = open(LOCK.with_name("moodle_fetch.log"), "a", encoding="utf-8")  # same log the scheduled pull uses
    log.write(f"\n===== {time.strftime('%Y-%m-%d %H:%M')} (auto_check)\n")
    log.flush()
    subprocess.Popen([exe, str(TOOLS / "moodle_fetch.py")], cwd=str(TOOLS.parent.parent),
                     stdin=subprocess.DEVNULL, stdout=log, stderr=log,
                     creationflags=flags, close_fds=True)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")  # hook output is read as UTF-8; Windows pipes default to cp1252
    hours = "noch nie" if not last else f"vor {int((now - last) // 3600)} h"
    print(f"Moodle-Abruf im Hintergrund gestartet (letzter Abruf: {hours}). "
          "Neue Dateien stehen in ein paar Minuten in _assistant/moodle/last-run.md – kurz erwähnen, wenn relevant.")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
