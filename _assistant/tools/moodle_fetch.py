"""Pull new course material from Moodle (address in _assistant/config.json) into the term folders.

Uses Moodle's mobile-app web service (the same access the official Moodle app has), so it
works with the university's Single-Sign-On login. The access token is stored outside the study
folder (see paths.py; Windows: %APPDATA%/StudyAssistant/moodle_token.txt) and never printed.

  python _assistant/tools/moodle_fetch.py --setup     one-time: get a token via browser SSO login
  python _assistant/tools/moodle_fetch.py --courses   list Moodle courses, (re)build course -> folder mapping
  python _assistant/tools/moodle_fetch.py --dry-run   show what would be downloaded
  python _assistant/tools/moodle_fetch.py             download new/updated files, then run sync.py

Behaviour:
- Files land in <course folder>/<Moodle section>/..., like the Moodle download center.
- Files already present from manual downloads (same name or same size) are recognised, not re-downloaded.
- A file updated on Moodle replaces the local copy only if that copy wasn't edited locally (e.g. notes
  written into a PDF); otherwise the new version is saved next to it as "<name> (Moodle-Update <date>)".
- Announcements (+ attachments) and external links are written to <course folder>/Moodle-Infos.md.
- So are own assignments and quizzes (due/close date, submission status, grade, lecturer feedback) and gradebook entries;
  feedback files (annotated submissions) land in <course folder>/Feedback/<assignment>/.
  Open/overdue assignments and newly graded ones are listed in last-run.md.
- Downloaded files get the Moodle modification time as their file date.
"""
import base64
import html
import hashlib
import json
import os
import re
import secrets
import shutil
import ssl
import subprocess
import sys
import time
import urllib.parse
import urllib.request
import webbrowser
from datetime import datetime
from difflib import SequenceMatcher
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import paths  # noqa: E402

if sys.stdout is None:  # started via pythonw.exe (scheduled task, no console) → log to file
    _log = paths.LOCAL / "moodle_fetch.log"
    _log.parent.mkdir(parents=True, exist_ok=True)
    sys.stdout = sys.stderr = open(_log, "a", encoding="utf-8")
    print(f"\n===== {datetime.now():%Y-%m-%d %H:%M}")

import sync  # noqa: E402  (shares ROOT, ASSISTANT, long-path helper, HTML stripper)

CONFIG = json.loads((sync.ASSISTANT / "config.json").read_text(encoding="utf-8"))
SITE = CONFIG["moodle_url"].rstrip("/")
EN = CONFIG.get("language", "de") != "de"  # language of Moodle-Infos.md and last-run.md


def t(de, en):
    return en if EN else de


UA = {"User-Agent": "StudyAssistant-moodle-fetch/1.0"}
try:  # own CA bundle: some Windows stores keep an expired ISRG Root X2 cross-cert that breaks verification
    import certifi
    SSL_CTX = ssl.create_default_context(cafile=certifi.where())
except ImportError:
    SSL_CTX = ssl.create_default_context()
TOKEN_FILE = paths.APP / "moodle_token.txt"
MOODLE_DIR = sync.ASSISTANT / "moodle"
COURSES_FILE = MOODLE_DIR / "courses.json"
STATE_FILE = MOODLE_DIR / "state.json"
RECENT_DAYS = 150  # courses that started within this window are enabled by default
NEWS_FORUM = re.compile(r"ankündigung|announcement|news|nachricht|neuigkeit", re.I)
HASH_SUFFIX = re.compile(r"_[0-9a-f]{32}(?=\.[^.]+$)")  # download-center adds these to file names
# Not study material: installers/archives of software, and anything that looks like credentials
# (e.g. a folder of VPN keys for the whole class) – never copy those into Drive or the index.
SKIP_FILE = re.compile(r"\.(exe|msi|dmg|pkg|iso|deb|rpm|appimage|tar\.gz|tgz|conf|ovpn|pem|key)$", re.I)
SKIP_PATH = re.compile(r"access.?key|zugangsdaten|passw(or)?d|credential|installer|wireguard.?key", re.I)
MAX_SIZE = 150 * 1024 * 1024


class MoodleError(Exception):
    pass


# ---------------------------------------------------------------- API

def _flatten(params):
    out = {}
    for k, v in params.items():
        if isinstance(v, (list, tuple)):
            for i, x in enumerate(v):
                out[f"{k}[{i}]"] = x
        else:
            out[k] = v
    return out


def api(token, fn, **params):
    data = {"wstoken": token, "wsfunction": fn, "moodlewsrestformat": "json", **_flatten(params)}
    req = urllib.request.Request(f"{SITE}/webservice/rest/server.php",
                                 data=urllib.parse.urlencode(data).encode(), headers=UA)
    with urllib.request.urlopen(req, timeout=60, context=SSL_CTX) as r:
        body = r.read()
    try:
        res = json.loads(body)
    except ValueError:
        raise MoodleError(f"Unter {SITE} antwortet kein Moodle (oder es ist gerade in Wartung). Adresse in "
                          "_assistant/config.json prüfen, sonst später nochmal.")
    if isinstance(res, dict) and res.get("exception"):
        if res.get("errorcode") in ("invalidtoken", "accessexception"):
            raise MoodleError("Token ungültig/abgelaufen – `moodle_fetch.py --setup` erneut ausführen.")
        raise MoodleError(f"{fn}: {res.get('errorcode')} – {res.get('message')}")
    return res


def load_token():
    if not TOKEN_FILE.exists():
        sys.exit("Kein Moodle-Token. Einmalig ausführen:  python _assistant/tools/moodle_fetch.py --setup")
    return TOKEN_FILE.read_text(encoding="utf-8").strip()


def load_json(p, default):
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else default


def save_json(p, data):
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(tmp, p)


# ---------------------------------------------------------------- setup

INBOX = TOKEN_FILE.parent / "token_inbox.txt"
HANDLER_KEY = r"Software\Classes\moodlemobile"
MAC_SCHEME = "moodlemobile"
MAC_APP = TOKEN_FILE.parent / "Studien-Assistent Login.app"
LSREGISTER = ("/System/Library/Frameworks/CoreServices.framework/Frameworks/LaunchServices.framework/Support/lsregister")


def _register_handler():
    """Temporarily let moodlemobile:// links open this script (per-user, removed after setup)."""
    if sys.platform == "darwin":
        return _register_mac()
    import winreg
    pyw = Path(sys.executable).with_name("pythonw.exe")
    cmd = f'"{pyw if pyw.exists() else sys.executable}" "{Path(__file__).resolve()}" --receive "%1"'
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, HANDLER_KEY) as k:
        winreg.SetValueEx(k, "", 0, winreg.REG_SZ, "URL:moodlemobile (Study Assistant Setup)")
        winreg.SetValueEx(k, "URL Protocol", 0, winreg.REG_SZ, "")
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, HANDLER_KEY + r"\shell\open\command") as k:
        winreg.SetValueEx(k, "", 0, winreg.REG_SZ, cmd)


def _register_mac():
    """Mac: only an app can own a link type, so build a tiny AppleScript app that writes the link to INBOX."""
    import plistlib
    MAC_APP.parent.mkdir(parents=True, exist_ok=True)
    script = ("on open location theLink\n"
              f"do shell script \"umask 077; printf %s \" & quoted form of theLink & \" > \" & quoted form of \"{INBOX}\"\n"
              "end open location")
    subprocess.run(["osacompile", "-o", str(MAC_APP), "-e", script], check=True, capture_output=True)
    plist = MAC_APP / "Contents" / "Info.plist"
    info = plistlib.loads(plist.read_bytes())
    info.update(CFBundleIdentifier="studien-assistent.moodle-login", LSUIElement=True,
                CFBundleURLTypes=[{"CFBundleURLName": "Moodle Login", "CFBundleURLSchemes": [MAC_SCHEME]}])
    plist.write_bytes(plistlib.dumps(info))
    subprocess.run(["codesign", "--force", "--sign", "-", str(MAC_APP)], check=True, capture_output=True)
    subprocess.run([LSREGISTER, "-f", str(MAC_APP)], check=True, capture_output=True)


def _unregister_handler():
    if sys.platform == "darwin":
        subprocess.run([LSREGISTER, "-u", str(MAC_APP)], capture_output=True)
        shutil.rmtree(MAC_APP, ignore_errors=True)
        return
    import winreg
    for sub in (r"\shell\open\command", r"\shell\open", r"\shell", ""):
        try:
            winreg.DeleteKey(winreg.HKEY_CURRENT_USER, HANDLER_KEY + sub)
        except OSError:
            pass


def receive(link):
    """Called by the browser via the moodlemobile:// handler – just hand the link to the waiting setup."""
    INBOX.parent.mkdir(parents=True, exist_ok=True)
    INBOX.write_text(link, encoding="utf-8")


def setup():
    passport = secrets.token_hex(8)
    url = (f"{SITE}/admin/tool/mobile/launch.php?service=moodle_mobile_app"
           f"&passport={passport}&urlscheme=moodlemobile")
    INBOX.unlink(missing_ok=True)
    auto = os.name == "nt" or sys.platform == "darwin"
    try:
        if auto:
            _register_handler()
        print("""
Moodle-Zugang einrichten (einmalig, ~1 Minute)

1. Gleich öffnet sich der Browser – mit dem Login deiner Hochschule (Single Sign On) anmelden.
2. Am Ende fragt der Browser, ob er den Link mit einer Anwendung öffnen soll
   ("moodlemobile" / pythonw, am Mac „Studien-Assistent Login“) → "Link öffnen" / "Öffnen" klicken.
3. Fertig – dieses Fenster übernimmt den Zugang automatisch.
""")
        print(f"Falls sich kein Browser öffnet, diese Adresse aufrufen:\n{url}\n")
        webbrowser.open(url)
        raw = None
        if auto:
            print("Warte auf die Anmeldung … (max. 5 Minuten, Strg+C zum Abbrechen)")
            for _ in range(300):
                if INBOX.exists():
                    raw = INBOX.read_text(encoding="utf-8")
                    INBOX.unlink(missing_ok=True)
                    break
                time.sleep(1)
        if raw is None:
            print("\nKein Link empfangen. Manuell: F12 → Netzwerk → launch.php (303) → Antwort-Header 'Location'"
                  " kopieren (moodlemobile://token=…) und hier einfügen.")
            try:
                raw = input("moodlemobile://token=… : ")
            except EOFError:  # started by the assistant, nobody can type here
                sys.exit("Anmeldung nicht abgeschlossen – bitte nochmal starten und am Ende im Browser auf "
                         "„Link öffnen“ klicken.")
    finally:
        if auto:
            _unregister_handler()
    raw = raw.strip().strip("'\"")
    b64 = raw.split("token=", 1)[-1].strip().rstrip("/")
    try:
        parts = base64.b64decode(b64 + "=" * (-len(b64) % 4)).decode().split(":::")
        token = parts[1]
    except Exception:
        sys.exit("Konnte den Link nicht lesen – bitte den kompletten moodlemobile://token=… Link einfügen.")
    if parts[0] != hashlib.md5((SITE + passport).encode()).hexdigest():
        print("Hinweis: Signatur passt nicht zu dieser Anmeldung (alter Link?). Teste Token trotzdem …")
    info = api(token, "core_webservice_get_site_info")
    TOKEN_FILE.parent.mkdir(parents=True, exist_ok=True)
    TOKEN_FILE.write_text(token, encoding="utf-8")
    TOKEN_FILE.chmod(0o600)  # Mac: readable for this user only; no effect on Windows
    print(f"\nOK – angemeldet als {info.get('fullname')}. Token gespeichert (außerhalb des Studienordners).")
    print("Nächster Schritt:  python _assistant/tools/moodle_fetch.py --courses")


# ---------------------------------------------------------------- course mapping

def _norm(s):
    s = re.sub(r"\(.*?\)|\[.*?\]", " ", s.lower())
    s = s.replace("&", " und ").replace("-", " ")
    return re.sub(r"[^a-z0-9äöüß ]", " ", re.sub(r"\s+", " ", s)).strip()


def courses_cmd(token):
    info = api(token, "core_webservice_get_site_info")
    courses = api(token, "core_enrol_get_users_courses", userid=info["userid"])
    mapping = load_json(COURSES_FILE, {})
    sems = sorted((p for p in sync.ROOT.glob("Semester *") if p.is_dir()),
                  key=lambda p: [int(x) for x in re.findall(r"\d+", p.name)])  # "Semester 10" after "Semester 9"
    current = [f for f in sems[-1].iterdir() if f.is_dir()] if sems else []
    every = [f for s in sems for f in s.iterdir() if f.is_dir()]
    now = time.time()
    for c in courses:
        cid = str(c["id"])
        if cid in mapping:
            mapping[cid]["moodle"] = html.unescape(c["fullname"])
            continue
        recent = (c.get("startdate") or 0) > now - RECENT_DAYS * 86400
        pool = current if recent else every
        best, score = None, 0.0
        for f in pool:
            r = SequenceMatcher(None, _norm(html.unescape(c["fullname"])), _norm(f.name)).ratio()
            if r > score:
                best, score = f, r
        ok = best is not None and score >= 0.6
        mapping[cid] = {"moodle": html.unescape(c["fullname"]),
                        "folder": best.relative_to(sync.ROOT).as_posix() if ok else None,
                        "enabled": bool(ok and recent),
                        "match": round(score, 2),
                        "start": datetime.fromtimestamp(c.get("startdate") or 0).strftime("%Y-%m-%d")}
    save_json(COURSES_FILE, mapping)
    print(f"{'ID':>6}  {'an':2}  {'Start':10}  {'Moodle-Kurs':55}  → Ordner")
    for cid, m in sorted(mapping.items(), key=lambda kv: kv[1].get("start", ""), reverse=True):
        print(f"{cid:>6}  {'✔' if m['enabled'] else '·':2}  {m.get('start',''):10}  {m['moodle'][:55]:55}  → {m['folder']}")
    print(f"\nZuordnung gespeichert in {COURSES_FILE.relative_to(sync.ROOT)} – dort 'folder'/'enabled' anpassen.")


# ---------------------------------------------------------------- download

def _safe(s, limit=120):
    s = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", html.unescape(html.unescape(s or ""))).strip().rstrip(". ")
    return (s or "_")[:limit]


def _items(sections, links):
    """Yield (relative path inside course folder, fileurl, size, timemodified) for every file."""
    for sec in sections:
        secname = _safe(sec.get("name") or f"Abschnitt {sec.get('section', '')}")
        for m in sec.get("modules", []):
            if not m.get("uservisible", True):
                continue
            kind, mname = m.get("modname"), _safe(m.get("name", ""))
            for f in m.get("contents", []) or []:
                if f.get("type") == "url" and kind == "url":
                    links.append((secname, m.get("name", ""), f.get("fileurl", "")))
                if f.get("type") != "file" or not f.get("fileurl"):
                    continue
                if kind == "folder":
                    sub = [_safe(p) for p in (f.get("filepath") or "/").strip("/").split("/") if p]
                    rel = Path(secname, mname, *sub, _safe(f["filename"]))
                elif kind == "page":
                    if f["filename"] != "index.html":
                        continue
                    rel = Path(secname, mname + ".html")
                elif kind == "resource":
                    rel = Path(secname, _safe(f["filename"]))
                else:
                    continue
                yield rel, f["fileurl"], f.get("filesize", -1), f.get("timemodified") or 0


def _strip_html(s):
    p = sync._Strip()
    p.feed(s or "")
    return re.sub(r"\n\s*\n+", "\n\n", "".join(p.out)).strip()


def _announcements(token, sections):
    posts = []
    for sec in sections:
        for m in sec.get("modules", []):
            if m.get("modname") != "forum" or not NEWS_FORUM.search(m.get("name", "")):
                continue
            try:
                res = api(token, "mod_forum_get_forum_discussions", forumid=m["instance"],
                          sortorder=-1, page=0, perpage=30)
            except MoodleError:
                try:
                    res = api(token, "mod_forum_get_forum_discussions_paginated", forumid=m["instance"],
                              sortby="timemodified", sortdirection="DESC", page=0, perpage=30)
                except MoodleError:
                    continue
            posts += res.get("discussions", [])
    return posts


def _fmt_ts(ts, with_time=True):
    return datetime.fromtimestamp(ts).strftime("%Y-%m-%d %H:%M" if with_time else "%Y-%m-%d") if ts else "–"


def _assignments(token, cid, userid):
    """Own assignments of one course: due date, submission status, grade, feedback text + feedback files.
    Returns (rows, files, gradebook) – files are extra download items (lecturer's annotated feedback)."""
    rows, files, gradebook = [], [], []
    try:
        res = api(token, "mod_assign_get_assignments", courseids=[int(cid)])
    except MoodleError:
        return rows, files, gradebook
    for c in res.get("courses", []):
        for a in c.get("assignments", []):
            row = {"name": html.unescape(a.get("name", "")), "due": a.get("duedate") or 0,
                   "cutoff": a.get("cutoffdate") or 0, "status": "?", "submitted": 0, "subfiles": [],
                   "grade": None, "graded": 0, "feedback": "", "fbfiles": []}
            try:
                s = api(token, "mod_assign_get_submission_status", assignid=a["id"])
            except MoodleError:
                rows.append(row)
                continue
            sub = (s.get("lastattempt") or {}).get("submission") or {}
            row["status"] = sub.get("status") or "new"
            row["submitted"] = sub.get("timemodified") or 0 if row["status"] == "submitted" else 0
            row["subfiles"] = [f["filename"] for p in sub.get("plugins", []) or []
                               for fa in p.get("fileareas", []) or [] for f in fa.get("files", []) or []]
            fb = s.get("feedback") or {}
            if fb:
                row["grade"] = html.unescape(html.unescape(fb.get("gradefordisplay") or "")).replace("\xa0", " ") or None
                row["graded"] = fb.get("gradeddate") or 0
                texts = []
                for p in fb.get("plugins", []) or []:
                    for e in p.get("editorfields", []) or []:
                        if (e.get("text") or "").strip():
                            texts.append(_strip_html(e["text"]))
                    for fa in p.get("fileareas", []) or []:
                        for f in fa.get("files", []) or []:
                            if f.get("fileurl"):
                                rel = Path("Feedback", _safe(row["name"]), _safe(f["filename"]))
                                row["fbfiles"].append(rel.as_posix())
                                files.append((rel, f["fileurl"], f.get("filesize", -1),
                                              f.get("timemodified") or row["graded"]))
                row["feedback"] = "\n\n".join(texts)
            rows.append(row)
    rows += _quizzes(token, cid)
    try:
        g = api(token, "gradereport_user_get_grade_items", courseid=int(cid), userid=userid)
        for ug in g.get("usergrades", []):
            for it in ug.get("gradeitems", []):
                name = html.unescape(it.get("itemname") or "")
                val = it.get("gradeformatted") or "-"
                if it.get("itemtype") == "course":
                    name = name or "Kurs gesamt"
                if name and val not in ("-", ""):
                    gradebook.append((name, val, _strip_html(it.get("feedback"))))
    except MoodleError:
        pass
    rows.sort(key=lambda r: r["due"] or 9e12)
    return rows, files, gradebook


def _quizzes(token, cid):
    """Moodle quizzes of one course as assignment-like rows ("Quiz: <name>", due = close date, submitted = finished
    attempt), so deadlines and last-run.md treat them like assignments."""
    rows = []
    try:
        res = api(token, "mod_quiz_get_quizzes_by_courses", courseids=[int(cid)])
    except MoodleError:
        return rows
    for q in res.get("quizzes", []):
        row = {"name": "Quiz: " + html.unescape(q.get("name", "")), "due": q.get("timeclose") or 0, "cutoff": 0,
               "status": "new", "submitted": 0, "subfiles": [], "grade": None, "graded": 0, "feedback": "",
               "fbfiles": []}
        try:
            done = [a for a in api(token, "mod_quiz_get_user_attempts", quizid=q["id"], status="all").get("attempts", [])
                    if a.get("state") == "finished"]
        except MoodleError:
            done = []
        if done:
            row["status"], row["submitted"] = "submitted", max(a.get("timefinish") or 0 for a in done)
        rows.append(row)
    return rows


def _local_index(target):
    by_name, by_size = {}, {}
    for dirpath, dirnames, filenames in os.walk(sync.lp(target)):
        dirnames[:] = [d for d in dirnames if d not in sync.SKIP_DIRS]
        for f in filenames:
            p = os.path.join(dirpath, f)
            size = os.stat(p).st_size
            by_name.setdefault(HASH_SUFFIX.sub("", f).lower(), []).append((p, size))
            by_size.setdefault((size, os.path.splitext(f)[1].lower()), []).append(p)
    return by_name, by_size


def _from_lp(p):
    return Path(p[4:] if p.startswith("\\\\?\\") else p)


def _download(url, token, dest, tmod):
    full = f"{url}{'&' if '?' in url else '?'}token={token}"
    os.makedirs(sync.lp(dest.parent), exist_ok=True)
    tmp = sync.lp(dest) + ".part"
    with urllib.request.urlopen(urllib.request.Request(full, headers=UA), timeout=300, context=SSL_CTX) as r:
        if "application/json" in r.headers.get("Content-Type", "") and not dest.suffix == ".json":
            raise MoodleError(f"Download verweigert: {r.read(300).decode(errors='replace')}")
        with open(tmp, "wb") as f:
            shutil.copyfileobj(r, f)
    os.replace(tmp, sync.lp(dest))
    if tmod:
        os.utime(sync.lp(dest), (tmod, tmod))
    return int(os.stat(sync.lp(dest)).st_mtime)


def fetch(token, dry=False):
    mapping = load_json(COURSES_FILE, None)
    if not mapping:
        sys.exit("Noch keine Kurszuordnung – zuerst:  python _assistant/tools/moodle_fetch.py --courses")
    state = load_json(STATE_FILE, {"files": {}})
    today = datetime.now().strftime("%Y-%m-%d")
    new, updated, kept, errors = [], [], [], []
    due_soon, new_grades = [], []
    try:
        userid = api(token, "core_webservice_get_site_info")["userid"]
    except MoodleError as e:
        sys.exit(f"Moodle: {e}")

    for cid, c in mapping.items():
        if not c.get("enabled") or not c.get("folder"):
            continue
        target = sync.ROOT / c["folder"]
        try:
            sections = api(token, "core_course_get_contents", courseid=int(cid))
        except MoodleError as e:
            errors.append(f"{c['moodle']}: {e}")
            if "Token" in str(e):
                break
            continue
        links = []
        items = list(_items(sections, links))
        posts = _announcements(token, sections)
        assigns, fbfiles, gradebook = _assignments(token, cid, userid)
        items += fbfiles
        for d in posts:
            for a in d.get("attachments") or []:
                if a.get("fileurl"):
                    items.append((Path("Ankündigungen", _safe(a["filename"])), a["fileurl"],
                                  a.get("filesize", -1), a.get("timemodified") or d.get("timemodified") or 0))
        index, used, skipped = None, set(), 0
        for relp, url, size, tmod in items:
            if SKIP_FILE.search(relp.name) or SKIP_PATH.search(relp.as_posix()) or size > MAX_SIZE:
                skipped += 1
                continue
            while relp.as_posix().lower() in used:  # two Moodle files with the same name in one section
                m = re.match(r"(.*?)(?: \((\d+)\))?$", relp.stem)
                relp = relp.with_name(f"{m.group(1)} ({int(m.group(2) or 1) + 1}){relp.suffix}")
            used.add(relp.as_posix().lower())
            key = f"{cid}:{url.split('?')[0]}"
            known = state["files"].get(key)
            if known and known["timemodified"] >= tmod:
                continue
            dest = target / relp
            if not known:
                if index is None:
                    index = _local_index(target)
                hits = [p for p, s in index[0].get(HASH_SUFFIX.sub("", relp.name).lower(), [])
                        if s == size or size < 0]
                if not hits and size > 50_000:
                    hits = index[1].get((size, relp.suffix.lower()), [])
                if hits:  # already downloaded by hand
                    hp = _from_lp(hits[0])
                    state["files"][key] = {"path": hp.relative_to(sync.ROOT).as_posix(), "timemodified": tmod,
                                           "local_mtime": int(os.stat(hits[0]).st_mtime)}
                    continue
                if os.path.exists(sync.lp(dest)):  # different file with the same name
                    dest = dest.with_name(f"{dest.stem} (Moodle){dest.suffix}")
            else:
                dest = sync.ROOT / known["path"]
                if os.path.exists(sync.lp(dest)) and int(os.stat(sync.lp(dest)).st_mtime) != known.get("local_mtime"):
                    dest = dest.with_name(f"{dest.stem} (Moodle-Update {today}){dest.suffix}")
                    kept.append(known["path"])
            r = dest.relative_to(sync.ROOT).as_posix()
            if dry:
                print(("UPDATE " if known else "NEU    ") + r)
                continue
            try:
                mt = _download(url, token, dest, tmod)
            except Exception as e:
                errors.append(f"{r}: {e}")
                continue
            if not known or dest == sync.ROOT / known["path"]:
                state["files"][key] = {"path": r, "timemodified": tmod, "local_mtime": mt}
            else:  # saved next to an edited local copy – remember this version so it isn't fetched again
                known["timemodified"] = tmod
            (updated if known else new).append(r)
            print(("UPDATE " if known else "NEU    ") + r, flush=True)
        if skipped:
            print(f"(übersprungen in {c['folder']}: {skipped} Installer/Zugangsdaten/zu große Dateien)")
        if not dry:
            _write_infos(target, c["moodle"], posts, links, assigns, gradebook)
            for a in assigns:  # open assignments due within 7 days / overdue → into last-run.md
                if a["status"] != "submitted" and a["due"] and a["due"] < time.time() + 7 * 86400:
                    late = t(" – ÜBERFÄLLIG", " – OVERDUE") if a["due"] < time.time() else ""
                    due_soon.append(f"{c['folder'].split('/')[-1]}: {a['name']} {t('fällig', 'due')} {_fmt_ts(a['due'])}{late}")
                if a["grade"] and a["graded"] > state.setdefault("graded", {}).get(f"{cid}:{a['name']}", 0):
                    new_grades.append(f"{c['folder'].split('/')[-1]}: {a['name']} → {a['grade']}")
                    state["graded"][f"{cid}:{a['name']}"] = a["graded"]

    if dry:
        return
    save_json(STATE_FILE, state)
    stamp = datetime.now().strftime("%Y-%m-%d %H:%M")
    lines = [t(f"# Moodle-Abruf {stamp}", f"# Moodle download {stamp}"),
             t(f"{len(new)} neu, {len(updated)} aktualisiert, {len(errors)} Fehler",
               f"{len(new)} new, {len(updated)} updated, {len(errors)} errors"), ""]
    lines += [f"- {t('Neu', 'New')}: `{r}`" for r in new] + [f"- {t('Aktualisiert', 'Updated')}: `{r}`" for r in updated]
    lines += [f"- {t('Lokal bearbeitet, neue Version daneben gespeichert', 'Edited locally, new version saved next to it')}: `{r}`"
              for r in kept]
    lines += [f"- {t('FEHLER', 'ERROR')}: {e}" for e in errors]
    if due_soon:
        lines += ["", t("## Offene Abgaben (nächste 7 Tage / überfällig)", "## Open assignments (next 7 days / overdue)")] + [f"- {x}" for x in due_soon]
    if new_grades:
        lines += ["", t("## Neue Bewertungen", "## New grades")] + [f"- {x}" for x in new_grades]
    (MOODLE_DIR / "last-run.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    if new or updated:
        with open(MOODLE_DIR / "log.md", "a", encoding="utf-8") as f:
            f.write("\n" + "\n".join(lines[:1] + lines[3:]) + "\n")
    print("\n".join(lines[:2] + [f"FEHLER: {e}" for e in errors]))
    print("\nIndex aktualisieren …")
    sync.main()


def _write_infos(target, course, posts, links, assigns=(), gradebook=()):
    out = [f"# Moodle-Infos: {course}", "",
           t("_Automatisch von moodle_fetch.py erzeugt – wird bei jedem Abruf überschrieben._",
             "_Generated by moodle_fetch.py – overwritten on every download._"), ""]
    if assigns:
        status = {"submitted": t("abgegeben", "submitted"), "new": t("nicht abgegeben", "not submitted"),
                  "draft": t("Entwurf (nicht eingereicht)", "draft (not submitted)"), "reopened": t("wieder geöffnet", "reopened")}
        out += [t("## Aufgaben & Feedback", "## Assignments & feedback"), ""]
        for a in assigns:
            st = status.get(a["status"], a["status"])
            if a["status"] == "submitted":
                st += f" {_fmt_ts(a['submitted'])}"
                if a["due"] and a["submitted"] > a["due"]:
                    st += t(" (zu spät)", " (late)")
            elif a["due"] and a["due"] < time.time():
                st += t(" – ÜBERFÄLLIG", " – OVERDUE")
            out += [f"### {a['name']}",
                    f"- {t('Fällig', 'Due')}: {_fmt_ts(a['due'])}" + (f" ({t('Sperre', 'closes')}: {_fmt_ts(a['cutoff'])})" if a["cutoff"] else ""),
                    f"- Status: {st}" + (f" – {t('Dateien', 'files')}: {', '.join(a['subfiles'])}" if a["subfiles"] else ""),
                    f"- {t('Bewertung', 'Grade')}: {a['grade'] + ' (' + _fmt_ts(a['graded'], False) + ')' if a['grade'] else '–'}"]
            if a["fbfiles"]:
                out += [f"- {t('Feedback-Datei', 'Feedback file')}: `{p}`" for p in a["fbfiles"]]
            if a["feedback"]:
                out += ["", t("Feedback-Kommentar:", "Feedback comment:"), "", *("> " + l if l else ">" for l in a["feedback"].splitlines())]
            out += [""]
    if gradebook:
        out += [t("## Bewertungen (Gradebook)", "## Grades (gradebook)"), ""] + \
               [f"- {n}: {v}" + (f" – {' '.join(fb.split())[:200]}" if fb else "") for n, v, fb in gradebook] + [""]
    if posts:
        out += [t("## Ankündigungen", "## Announcements"), ""]
        for d in posts:
            when = datetime.fromtimestamp(d.get("created") or d.get("timemodified") or 0).strftime("%Y-%m-%d")
            out += [f"### {when} – {d.get('name') or d.get('subject')}",
                    f"_{d.get('userfullname', '')}_", "", _strip_html(d.get("message")), ""]
    if links:
        out += ["## Links", ""] + [f"- {s} › {n}: {u}" for s, n, u in links]
    if not posts and not links and not assigns and not gradebook:
        return
    text = "\n".join(out) + "\n"
    p = target / "Moodle-Infos.md"
    if not os.path.exists(sync.lp(p)) or open(sync.lp(p), encoding="utf-8").read() != text:
        os.makedirs(sync.lp(target), exist_ok=True)
        with open(sync.lp(p), "w", encoding="utf-8") as f:
            f.write(text)


if __name__ == "__main__":
    try:
        if "--receive" in sys.argv:
            receive(sys.argv[sys.argv.index("--receive") + 1])
        elif "--setup" in sys.argv:
            setup()
        elif "--courses" in sys.argv:
            courses_cmd(load_token())
        else:
            fetch(load_token(), dry="--dry-run" in sys.argv)
    except MoodleError as e:
        sys.exit(f"Moodle: {e}")
    except (OSError, subprocess.CalledProcessError) as e:
        sys.exit(f"Netzwerk/Datei-Fehler: {e}")
