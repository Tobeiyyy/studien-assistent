"""Clean-copy test: walk through what /setup runs, as a brand-new user, against a fake Moodle on this PC.

    python dev/test_fresh.py [zip]        default: dist/Studien-Assistent.zip (run dev/build_release.py first)

Unzips the pack into a temp folder whose name has spaces and umlauts, points APPDATA/LOCALAPPDATA/HOME at temp folders
(no real login, no real settings are read or written) and runs the pack's scripts as separate processes, the way the
assistant does. The browser is replaced by this script. On Windows the login test registers its own throw-away link
type "sa-test-moodle://" (HKCU) and checks that it is gone afterwards; the real "moodlemobile://" is never touched.
Nothing leaves this PC.
"""
import base64
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import urllib.parse
import urllib.request
import zipfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
TOKEN = "f4k3t0k3nf4k3t0k3nf4k3t0k3n00000"
NOW = int(time.time())
FAILS = []


def check(cond, msg, detail=""):
    print(("  ok   " if cond else "  FAIL ") + msg)
    if not cond:
        FAILS.append(msg)
        if detail:
            print("       | " + str(detail).strip()[-900:].replace("\n", "\n       | "))


# ---------------------------------------------------------------- test files
def zipped(files):
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w") as z:
        for n, t in files.items():
            z.writestr(n, t)
    return b.getvalue()


def pdf(*pages):
    """Minimal real PDF, one text line per page."""
    n = len(pages)
    objs = [b"<< /Type /Catalog /Pages 2 0 R >>",
            f"<< /Type /Pages /Count {n} /Kids [{' '.join(f'{4 + 2 * i} 0 R' for i in range(n))}] >>".encode(),
            b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"]
    for i, t in enumerate(pages):
        s = f"BT /F1 12 Tf 50 700 Td ({t}) Tj ET".encode("latin-1")
        objs += [f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents {5 + 2 * i} 0 R "
                 f"/Resources << /Font << /F1 3 0 R >> >> >>".encode(),
                 b"<< /Length %d >>\nstream\n" % len(s) + s + b"\nendstream"]
    out, offs = b"%PDF-1.4\n", []
    for i, o in enumerate(objs, 1):
        offs.append(len(out))
        out += b"%d 0 obj\n" % i + o + b"\nendobj\n"
    x = len(out)
    out += b"xref\n0 %d\n0000000000 65535 f \n" % (len(objs) + 1) + b"".join(b"%010d 00000 n \n" % o for o in offs)
    return out + b"trailer << /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF" % (len(objs) + 1, x)


LONG = "Deckungsbeitragsrechnung mit mehreren Produkten und Engpass, Stufenrechnung und kurzfristiger Erfolgsrechnung " * 2
PPTX = zipped({"ppt/slides/slide1.xml": '<p:sld><a:p><a:r><a:t>Vererbung in Java</a:t></a:r></a:p></p:sld>'})
DOCX = zipped({"word/document.xml": "<w:document><w:p><w:r><w:t>Übungsblatt Kostenträger</w:t></w:r></w:p></w:document>"})
FILES = {  # name on the fake Moodle -> bytes
    "vl1": pdf(LONG[:90] + " A", LONG[:90] + " B", LONG[:90] + " C"),
    "scan": pdf("x"),
    "pptx": PPTX, "docx": DOCX,
    "html": "<html><p>Klausur am 28.1.2027 &amp; Abgabe</p></html>".encode(),
    "exe": b"MZ", "feedback": pdf("Gut gemacht " + LONG[:80]),
}
STAMP = {k: NOW - 86400 for k in FILES}


# ---------------------------------------------------------------- fake Moodle
class Moodle(BaseHTTPRequestHandler):
    mode = "ok"        # ok | badtoken | html

    def log_message(self, *a):
        pass

    def reply(self, body, ctype="application/json"):
        body = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        if u.path.startswith("/file/"):
            self.reply(FILES[u.path.split("/")[2]], "application/octet-stream")
        else:
            self.reply(b"<html>login</html>", "text/html")

    def do_POST(self):
        q = dict(urllib.parse.parse_qsl(self.rfile.read(int(self.headers["Content-Length"])).decode()))
        if self.mode == "html":
            return self.reply(b"<html>404</html>", "text/html")
        if self.mode == "badtoken" or q.get("wstoken") != TOKEN:
            return self.reply({"exception": "x", "errorcode": "invalidtoken", "message": "Invalid token"})
        self.reply(self.answer(q["wsfunction"], q))

    def f(self, key, name, **kw):
        return {"type": "file", "filename": name, "fileurl": f"http://127.0.0.1:{self.server.server_port}/file/{key}",
                "filesize": len(FILES[key]), "timemodified": STAMP[key], **kw}

    def answer(self, fn, q):
        if fn == "core_webservice_get_site_info":
            return {"userid": 7, "fullname": "Mira Muster"}
        if fn == "core_enrol_get_users_courses":
            return [{"id": 11, "fullname": "Kosten- &amp; Leistungsrechnung (WIN-B - 243336)", "startdate": NOW - 60 * 86400},
                    {"id": 12, "fullname": "VT: Objektorientierte Programmierung", "startdate": NOW - 60 * 86400},
                    {"id": 13, "fullname": "Infopool Department", "startdate": NOW - 900 * 86400}]
        if fn == "core_course_get_contents" and q["courseid"] == "11":
            return [{"name": "Woche 1: Grundlagen / Begriffe", "modules": [
                {"modname": "resource", "name": "VL1", "contents": [self.f("vl1", "VL1 Einführung.pdf")]},
                {"modname": "resource", "name": "Setup", "contents": [self.f("exe", "tool.exe")]},
                {"modname": "folder", "name": "Übungen", "contents": [self.f("docx", "Blatt 1.docx", filepath="/Teil A/")]},
                {"modname": "page", "name": "Prüfung", "contents": [self.f("html", "index.html")]},
                {"modname": "url", "name": "Video", "contents": [{"type": "url", "fileurl": "https://example.org/v"}]},
                {"modname": "forum", "name": "Ankündigungen", "instance": 5}]}]
        if fn == "core_course_get_contents":
            return [{"name": "Ein sehr langer Abschnittsname " * 4, "modules": [
                {"modname": "folder", "name": "Noch ein langer Ordnername " * 4, "contents": [
                    self.f("pptx", "Foliensatz mit einem wirklich sehr langen Dateinamen für den Test.pptx", filepath="/")]},
                {"modname": "resource", "name": "Scan", "contents": [self.f("scan", "Scan.pdf")]}]}]
        if fn == "mod_forum_get_forum_discussions":
            return {"discussions": [{"name": "Raumänderung", "message": "<p>Neuer Raum 📍 ab Montag</p>", "userfullname": "Prof. X",
                                     "created": NOW - 3600}]}
        if fn == "mod_assign_get_assignments" and q["courseids[0]"] == "11":
            return {"courses": [{"assignments": [{"id": 1, "name": "Fallstudie", "duedate": NOW + 2 * 86400},
                                                 {"id": 2, "name": "Hausübung 1", "duedate": NOW - 5 * 86400}]}]}
        if fn == "mod_assign_get_submission_status" and q["assignid"] == "2":
            return {"lastattempt": {"submission": {"status": "submitted", "timemodified": NOW - 6 * 86400}},
                    "feedback": {"gradefordisplay": "9&nbsp;/ 10", "gradeddate": NOW - 86400, "plugins": [
                        {"fileareas": [{"files": [self.f("feedback", "Korrektur.pdf")]}]}]}}
        if fn == "mod_quiz_get_quizzes_by_courses" and q["courseids[0]"] == "11":
            return {"quizzes": [{"id": 3, "name": "Quizz 1", "timeclose": NOW + 3 * 86400}]}
        return {}


# ---------------------------------------------------------------- runner
class Pack:
    def __init__(self, zip_path, tmp, url):
        with zipfile.ZipFile(zip_path) as z:
            z.extractall(tmp)
        self.root = tmp / "Mein Studium (Müller)"
        (tmp / "Studien-Assistent").rename(self.root)
        self.a = self.root / "_assistant"
        (self.a / "config.json").write_text(json.dumps({"moodle_url": url}), encoding="utf-8")
        self.home = tmp / "home"
        self.app, self.local = self.home / "Roaming", self.home / "Local"
        for d in (self.app, self.local):
            d.mkdir(parents=True)
        import site
        self.env = dict(os.environ, APPDATA=str(self.app), LOCALAPPDATA=str(self.local), HOME=str(self.home),
                        PYTHONUSERBASE=site.getuserbase(), PYTHONDONTWRITEBYTECODE="1")  # libraries: this Python's own
        for k in ("PYTHONIOENCODING", "PYTHONUTF8"):
            self.env.pop(k, None)

    def run(self, *args, **kw):
        r = subprocess.run([sys.executable, *map(str, args)], cwd=self.root, env=self.env, stdin=subprocess.DEVNULL,
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=kw.get("timeout", 60))
        return r.returncode, r.stdout.decode("utf-8", "replace")

    def moodle(self, *args):
        return self.run("_assistant/tools/moodle_fetch.py", *args)

    def data(self, name):
        """Where the scripts keep per-user files, whichever base folder this version uses."""
        return next((p for p in self.home.rglob(name)), self.home / "missing" / name)


# Runs moodle_fetch.setup() with a stand-in browser: it "logs in" and opens the app link like a browser would.
# Mac: only the good login ("app") goes through the real login app, the others hand the link over directly. On GitHub's
# Macs every app start after the first can hang for minutes in the macOS icon service (Apple's TextEdit does, too).
LOGIN = r"""
import sys, os, base64, hashlib, urllib.parse, subprocess
sys.path.insert(0, "_assistant/tools")
import moodle_fetch as m
m.HANDLER_KEY = m.HANDLER_KEY.replace("moodlemobile", "sa-test-moodle")
m.MAC_SCHEME = "sa-test-moodle"
link = sys.argv[1]
def browser(url):
    q = dict(urllib.parse.parse_qsl(urllib.parse.urlparse(url).query))
    if link == "none":
        m.time.sleep = lambda s: None
        return True
    sig = hashlib.md5((m.SITE + q["passport"]).encode()).hexdigest()
    b64 = base64.b64encode(f"{sig}:::{link}:::x".encode()).decode()
    if os.name == "nt":
        os.startfile("sa-test-moodle://token=" + b64)
    elif sys.platform == "darwin" and sys.argv[2:] == ["app"]:
        subprocess.run(["open", "sa-test-moodle://token=" + b64], check=True)
    else:
        subprocess.Popen([sys.executable, m.__file__, "--receive", "moodlemobile://token=" + b64])
    return True
m.webbrowser.open = browser
try:
    m.setup()
except m.MoodleError as e:
    sys.exit(f"Moodle: {e}")
"""


def handler_gone(p):
    if list(p.home.rglob("*.app")):
        return False
    if os.name != "nt":
        return True
    import winreg
    try:
        winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Classes\sa-test-moodle")
        return False
    except OSError:
        return True


def wait_for(cond, secs=25):
    end = time.time() + secs
    while time.time() < end:
        if cond():
            return True
        time.sleep(0.3)
    return False


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    zip_path = Path(sys.argv[1]) if len(sys.argv) > 1 else REPO / "dist" / "Studien-Assistent.zip"
    srv = ThreadingHTTPServer(("127.0.0.1", 0), Moodle)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    # Mac: links never open an app that lies in the temp folder, so test in the home folder
    tmp = Path(tempfile.mkdtemp(prefix="sa-fresh-", dir=Path.home() if sys.platform == "darwin" else None))
    try:
        p = Pack(zip_path, tmp, f"http://127.0.0.1:{srv.server_port}")
        print(f"Python {sys.version.split()[0]} · {zip_path.name} v{(p.a / 'VERSION').read_text().strip()} · {p.root}")

        print("\n1. Before setup")
        json.loads((p.root / ".claude/settings.json").read_text(encoding="utf-8"))
        check("noch nicht eingerichtet" in (p.root / "AGENTS.md").read_text(encoding="utf-8"), "AGENTS.md is the bootstrap")
        tpl = re.sub(r"<!--.*?-->\n?", "", (p.a / "setup/AGENTS.template.md").read_text(encoding="utf-8"), flags=re.S)
        check(tpl.startswith("# ") and "-->" not in tpl, "AGENTS template is clean once its comments are removed", tpl[:200])
        cache = (p.home / "Library/Application Support" if sys.platform == "darwin" else p.local) / "StudyAssistant"
        cache.mkdir(parents=True)
        (cache / "update.json").write_text(json.dumps({"checked": time.time()}))  # stay offline
        code, out = p.run("_assistant/tools/auto_check.py")
        check(code == 0 and out == "", "hook is silent without a Moodle login", out)
        code, out = p.moodle("--courses")
        check(code == 1 and "Kein Moodle-Token" in out and "Traceback" not in out, "no login yet: clear message", out)

        print("\n2. Login")
        code, out = p.run("-c", LOGIN, "none")
        check(code != 0 and "Traceback" not in out, "browser closed without login: message, no traceback", out)
        check(handler_gone(p), "link handler removed after a failed login")
        code, out = p.run("-c", LOGIN, "wrongtoken")
        check(code != 0 and "Traceback" not in out and not p.data("moodle_token.txt").exists(), "refused token: nothing saved", out)
        Moodle.mode = "html"
        code, out = p.run("-c", LOGIN, TOKEN)
        check(code != 0 and "Traceback" not in out, "address is not a Moodle: message, no traceback", out)
        Moodle.mode = "ok"
        code, out = p.run("-c", LOGIN, TOKEN, "app", timeout=330)  # setup itself waits 5 minutes
        check(code == 0 and "OK – angemeldet als Mira Muster" in out, "login works through the link handler", out)
        check(TOKEN not in out, "token is never printed")
        check(handler_gone(p), "link handler removed after login")
        check(p.data("moodle_token.txt").exists() and p.root not in p.data("moodle_token.txt").parents, "token is outside the study folder")

        print("\n3. Courses")
        code, out = p.moodle("--courses")
        check(code == 0 and all(x in out for x in ("Kosten- & Leistungsrechnung", "VT: Objektorientierte", "Infopool")), "all courses listed", out)
        code, out = p.moodle()
        check("Traceback" not in out, "download with no folder yet does not crash", out)
        sem = p.root / "Semester 3 (WS 2026-27)"
        for c in ("Kosten- & Leistungsrechnung", "Objektorientierte Programmierung"):
            (sem / c).mkdir(parents=True)
        (p.root / "Semester 2 (SS 2026)" / "Mathematik").mkdir(parents=True)
        (p.a / "moodle" / "courses.json").unlink()
        code, out = p.moodle("--courses")
        m = json.loads((p.a / "moodle" / "courses.json").read_text(encoding="utf-8"))
        check(m["11"]["enabled"] and m["11"]["folder"].endswith("Leistungsrechnung"), "course 1 mapped", m)
        check(m["12"]["enabled"] and m["12"]["folder"].endswith("Programmierung"), 'course with prefix "VT:" mapped', m)
        check(not m["13"]["enabled"], "info pool stays off", m)

        for n in (9, 10):
            (p.root / f"Semester {n} (WS 2029-30)" / f"Seminar {n}").mkdir(parents=True)
        code, out = p.run("-c", "import sys; sys.path.insert(0, '_assistant/tools'); import moodle_fetch as m, time; "
                          "m.COURSES_FILE.unlink(); m.api = lambda t, f, **k: {'userid': 1} if 'site_info' in f else "
                          "[{'id': 1, 'fullname': 'Seminar 10', 'startdate': time.time()}]; m.save_json = lambda f, d: print(d); m.courses_cmd('x')")
        check("Semester 10 (WS 2029-30)/Seminar 10" in out, "semester 10 counts as newer than semester 9", out)
        for n in (9, 10):
            shutil.rmtree(p.root / f"Semester {n} (WS 2029-30)")
        (p.a / "moodle" / "courses.json").write_text(json.dumps(m), encoding="utf-8")

        print("\n4. First download and index")
        kore = sem / "Kosten- & Leistungsrechnung"
        code, out = p.moodle()
        check(code == 0 and "Traceback" not in out, "download runs through", out)
        w1 = kore / "Woche 1_ Grundlagen _ Begriffe"
        check((w1 / "VL1 Einführung.pdf").exists() and (w1 / "Übungen/Teil A/Blatt 1.docx").exists(), "files are in their sections",
              [str(x) for x in kore.rglob("*")])
        check(not list(kore.rglob("*.exe")), "installer skipped")
        check((kore / "Feedback/Hausübung 1/Korrektur.pdf").exists(), "feedback file saved")
        info = (kore / "Moodle-Infos.md").read_text(encoding="utf-8")
        check(all(x in info for x in ("Fallstudie", "Quiz: Quizz 1", "9 / 10", "Neuer Raum 📍", "https://example.org/v")), "Moodle-Infos.md complete", info)
        last = (p.a / "moodle" / "last-run.md").read_text(encoding="utf-8")
        check("0 Fehler" in last and "Fallstudie fällig" in last and "Hausübung 1 → 9 / 10" in last, "last-run.md: deadlines and grades", last)
        man = json.loads((p.a / "manifest.json").read_text(encoding="utf-8"))
        errs = {k: v["error"] for k, v in man.items() if v.get("error")}
        check(not errs, "index has no errors", errs)
        text = {k: (Path("\\\\?\\" + str(p.a / "text" / (k + ".md"))) if os.name == "nt" else p.a / "text" / (k + ".md"))
                .read_text(encoding="utf-8") for k, v in man.items() if not v.get("error")}
        joined = "\n".join(text.values())
        check(all(x in joined for x in ("## Seite 3", "Vererbung in Java", "Übungsblatt Kostenträger", "28.1.2027")), "PDF, PPTX, DOCX and HTML are searchable", list(text))
        check(any(len(str(p.root / k)) > 260 for k in man), "a path over 260 characters was handled")
        check("gescannt" in (p.a / "FILES.md").read_text(encoding="utf-8"), "scanned PDF flagged")
        check(not any(x in k for k in man for x in ("LIESMICH", "README", "AGENTS")), "the pack's own files are not indexed", list(man))

        print("\n5. Second download")
        code, out = p.moodle()
        check("0 neu, 0 aktualisiert, 0 Fehler" in out, "nothing new: nothing downloaded", out)
        STAMP["vl1"] += 3600
        STAMP["docx"] += 3600
        note = w1 / "Übungen/Teil A/Blatt 1.docx"
        note.write_bytes(zipped({"word/document.xml": "<w:p><w:t>meine Notizen</w:t></w:p>"}))
        os.utime(note, (NOW + 50, NOW + 50))
        code, out = p.moodle()
        check("0 neu, 2 aktualisiert, 0 Fehler" in out, "two updates on Moodle found", out)
        check("meine Notizen" in zipfile.ZipFile(note).read("word/document.xml").decode() and len(list(note.parent.iterdir())) == 2,
              "own notes kept, new version saved next to them", [x.name for x in note.parent.iterdir()])
        cfg = json.loads((p.a / "config.json").read_text(encoding="utf-8"))
        (p.a / "config.json").write_text(json.dumps({**cfg, "language": "en"}), encoding="utf-8")
        STAMP["pptx"] += 3600
        code, out = p.moodle()
        info = (kore / "Moodle-Infos.md").read_text(encoding="utf-8")
        last = (p.a / "moodle" / "last-run.md").read_text(encoding="utf-8")
        check("0 new, 1 updated, 0 errors" in last and "Fallstudie due" in last and "## Assignments & feedback" in info
              and "not submitted" in info and "Fällig" not in info, "English student: Moodle files in English", last + info)
        (p.a / "config.json").write_text(json.dumps(cfg), encoding="utf-8")
        Moodle.mode = "badtoken"
        code, out = p.moodle()
        check(code != 0 and "Token ungültig" in out and "Traceback" not in out, "expired login: clear message", out)
        Moodle.mode = "html"
        code, out = p.moodle()
        check(code != 0 and "Traceback" not in out, "Moodle down (HTML instead of data): message, no traceback", out)
        Moodle.mode = "ok"

        print("\n6. Hook in daily use")
        lr = p.a / "moodle" / "last-run.md"
        code, out = p.run("_assistant/tools/auto_check.py")
        check(code == 0 and out == "", "fresh download: silent", out)
        os.utime(lr, (NOW - 7 * 3600, NOW - 7 * 3600))
        t = time.time()
        code, out = p.run("_assistant/tools/auto_check.py")
        check("Moodle-Abruf im Hintergrund gestartet (letzter Abruf: vor 7 h)" in out, "7 hours old: starts a download", out)
        check(time.time() - t < 3, "hook returns at once")
        check(wait_for(lambda: time.time() - lr.stat().st_mtime < 3600), "background download finished", p.data("moodle_fetch.log").read_text(encoding="utf-8") if p.data("moodle_fetch.log").exists() else "")
        pyw = Path(sys.executable).with_name("pythonw.exe")
        if pyw.exists():  # exactly what /setup writes into settings.local.json
            os.utime(lr, (NOW - 7 * 3600, NOW - 7 * 3600))
            p.data("fetch.lock").unlink()
            r = subprocess.run([str(pyw), str(p.a / "tools/auto_check.py")], env=p.env, stdout=subprocess.PIPE, stdin=subprocess.DEVNULL)
            check("Moodle-Abruf" in r.stdout.decode("utf-8", "replace"), "pythonw hook output arrives", r.stdout)
            wait_for(lambda: time.time() - lr.stat().st_mtime < 3600)

        print("\n7. Other helpers")
        code, out = p.run("_assistant/tools/folien_auszug.py", "_assistant/notes/Auszug.pdf", f"{(w1 / 'VL1 Einführung.pdf').relative_to(p.root)}:2-3")
        check(code == 0 and out.startswith("2 "), "slide extract", out)
        code, out = p.run(".claude/skills/praesi/scripts/extract_images.py", note, tmp / "img")
        check("Traceback" not in out, "extract_images: Word file without pictures", out)
        (p.root / "Altklausuren" / "kaputt.pdf").write_bytes(b"kein PDF")
        code, out = p.run("_assistant/tools/sync.py")
        check(code == 0 and "1 Fehler" in out and "Traceback" not in out, "broken PDF: reported, index goes on", out)
    finally:
        srv.shutdown()
        shutil.rmtree("\\\\?\\" + str(tmp) if os.name == "nt" else tmp, ignore_errors=True)
    print(f"\n{'ALL OK' if not FAILS else f'{len(FAILS)} FAILED: ' + '; '.join(FAILS)}")
    sys.exit(1 if FAILS else 0)


if __name__ == "__main__":
    main()
