"""Incremental text index for the study folder.

Extracts text from PDF/PPTX/DOCX/HTML/IPYNB/TXT into _assistant/text/ (one .md per
source file, with page/slide markers), tracks changes in manifest.json, and
regenerates INDEX.md (overview), FILES.md (full catalogue) and CHANGELOG.md.

Only new or modified files are processed, so re-running is cheap.
Usage:  python _assistant/tools/sync.py [--full]
"""
import hashlib
import html
import io
import json
import os
import re
import sys
import time
from datetime import datetime
from html.parser import HTMLParser
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import paths  # noqa: E402

for _s in (sys.stdout, sys.stderr):
    if _s and hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8")

ASSISTANT = Path(__file__).resolve().parent.parent
ROOT = ASSISTANT.parent
TEXT_DIR = ASSISTANT / "text"
MANIFEST = ASSISTANT / "manifest.json"

# Folders never walked (build output, IDE caches, private paperwork, this tool itself)
SKIP_DIRS = {".vs", "bin", "obj", ".idea", "cmake-build-debug", "node_modules", ".git",
             "_assistant", ".claude", ".agents", ".codex", "Organisatorisches", "__pycache__",
             ".obsidian", ".trash"}  # Obsidian vault settings and its bin of deleted notes
TEXT_EXT = {".pdf", ".pptx", ".docx", ".html", ".htm", ".ipynb", ".txt", ".md"}
IMAGE_EXT = {".jpg", ".jpeg", ".png", ".heic", ".webp"}
SCANNED_CHARS_PER_PAGE = 80  # below this a PDF is treated as scanned / image-only


def lp(p):
    """Windows extended-length path, so files deeper than 260 chars still work."""
    s = os.path.abspath(str(p))
    return "\\\\?\\" + s if os.name == "nt" and not s.startswith("\\\\") else s


def read_bytes(p):
    with open(lp(p), "rb") as f:
        return io.BytesIO(f.read())


def extract_pdf(path):
    import pymupdf
    parts, chars = [], 0
    with pymupdf.open(stream=read_bytes(path), filetype="pdf") as doc:
        n = doc.page_count
        for i, page in enumerate(doc, 1):
            t = page.get_text().strip()
            chars += len(t)
            parts.append(f"\n\n## Seite {i}\n\n{t}")
    meta = {"pages": n, "scanned": n > 0 and chars / n < SCANNED_CHARS_PER_PAGE}
    return "".join(parts), meta


def _xml_paragraphs(xml, para_tag, text_tag):
    paras = []
    for p in re.findall(rf"<{para_tag}[ >].*?</{para_tag}>", xml, re.S):
        t = "".join(re.findall(rf"<{text_tag}(?: [^>]*)?>(.*?)</{text_tag}>", p, re.S))
        if t.strip():
            paras.append(html.unescape(t))
    return paras


def extract_pptx_raw(path):
    """Fallback without python-pptx/lxml (e.g. a PC with a broken lxml build): read slide XML directly."""
    import zipfile
    with zipfile.ZipFile(read_bytes(path)) as z:
        names = set(z.namelist())
        slides = sorted((int(m.group(1)), n) for n in names
                        if (m := re.fullmatch(r"ppt/slides/slide(\d+)\.xml", n)))
        parts = []
        for i, (num, name) in enumerate(slides, 1):
            lines = _xml_paragraphs(z.read(name).decode("utf-8", "replace"), "a:p", "a:t")
            rels = f"ppt/slides/_rels/slide{num}.xml.rels"
            if rels in names:
                m = re.search(r'Target="\.\./notesSlides/(notesSlide\d+\.xml)"', z.read(rels).decode("utf-8", "replace"))
                if m and f"ppt/notesSlides/{m.group(1)}" in names:
                    notes = _xml_paragraphs(z.read(f"ppt/notesSlides/{m.group(1)}").decode("utf-8", "replace"), "a:p", "a:t")
                    notes = [n for n in notes if not n.strip().isdigit()]  # drop slide-number placeholder
                    if notes:
                        lines.append("\n> Notizen: " + " ".join(notes))
            parts.append(f"\n\n## Folie {i}\n\n" + "\n".join(lines))
    return "".join(parts), {"pages": len(slides)}


def extract_pptx(path):
    try:
        from pptx import Presentation
        prs = Presentation(read_bytes(path))
    except Exception:
        return extract_pptx_raw(path)
    parts = []
    for i, slide in enumerate(prs.slides, 1):
        lines = []
        for shape in slide.shapes:
            if shape.has_text_frame:
                lines += [p.text for p in shape.text_frame.paragraphs if p.text.strip()]
            if getattr(shape, "has_table", False) and shape.has_table:
                for row in shape.table.rows:
                    lines.append(" | ".join(c.text for c in row.cells))
        if slide.has_notes_slide:
            notes = slide.notes_slide.notes_text_frame.text.strip()
            if notes:
                lines.append(f"\n> Notizen: {notes}")
        parts.append(f"\n\n## Folie {i}\n\n" + "\n".join(lines))
    return "".join(parts), {"pages": len(prs.slides)}


def extract_docx_raw(path):
    """Fallback for .docx files python-docx can't open (broken relationships): read the XML directly."""
    import zipfile
    with zipfile.ZipFile(read_bytes(path)) as z:
        xml = z.read("word/document.xml").decode("utf-8", errors="replace")
    return "\n\n".join(_xml_paragraphs(xml, "w:p", "w:t")), {}


def extract_docx(path):
    try:  # import inside try: on a PC with a broken lxml build, python-docx fails to import at all
        import docx
        d = docx.Document(read_bytes(path))
    except Exception:
        return extract_docx_raw(path)
    lines = []
    for p in d.paragraphs:
        if not p.text.strip():
            continue
        style = (p.style.name or "").lower() if p.style is not None else ""
        if style.startswith("heading") or style.startswith("überschrift"):
            level = re.sub(r"\D", "", style) or "2"
            lines.append("#" * min(int(level) + 1, 6) + " " + p.text)
        else:
            lines.append(p.text)
    for t in d.tables:
        for row in t.rows:
            lines.append(" | ".join(c.text.strip() for c in row.cells))
    return "\n\n".join(lines), {}


class _Strip(HTMLParser):
    def __init__(self):
        super().__init__()
        self.out, self._skip = [], 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self._skip += 1
        elif tag in ("p", "br", "li", "h1", "h2", "h3", "h4", "tr", "div"):
            self.out.append("\n")
        if tag == "a":
            href = dict(attrs).get("href")
            if href and not href.startswith("#"):
                self.out.append(f" [{href}] ")

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self._skip -= 1

    def handle_data(self, data):
        if not self._skip:
            self.out.append(data)


def extract_html(path):
    s = _Strip()
    s.feed(read_bytes(path).read().decode("utf-8", errors="replace"))
    text = html.unescape("".join(s.out))
    return re.sub(r"\n\s*\n+", "\n\n", text).strip(), {}


def extract_ipynb(path):
    nb = json.loads(read_bytes(path).read().decode("utf-8", errors="replace"))
    parts = []
    for c in nb.get("cells", []):
        src = "".join(c.get("source", []))
        parts.append(src if c.get("cell_type") == "markdown" else f"```\n{src}\n```")
    return "\n\n".join(parts), {}


def extract_txt(path):
    return read_bytes(path).read().decode("utf-8", errors="replace"), {}


EXTRACTORS = {".pdf": extract_pdf, ".pptx": extract_pptx, ".docx": extract_docx,
              ".html": extract_html, ".htm": extract_html, ".ipynb": extract_ipynb,
              ".txt": extract_txt, ".md": extract_txt}


def walk():
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for f in filenames:
            if f.startswith("~$") or f.startswith(".") or f in ("CLAUDE.md", "AGENTS.md", "README.md", "README.en.md", "ANLEITUNG.md", "LIESMICH.txt"):
                continue
            p = Path(dirpath) / f
            ext = p.suffix.lower()
            if ext in TEXT_EXT or ext in IMAGE_EXT:
                yield p, ext


def rel(p):
    return p.relative_to(ROOT).as_posix()


def mirror_path(r):
    return TEXT_DIR / (r + ".md")


HASH_CACHE = paths.LOCAL / "hashcache.json"


def file_hash(r, p, sig, cache):
    """SHA-1 of a file, cached per PC (keyed by this PC's size+mtime) so files aren't re-read every run."""
    c = cache.get(r)
    if c and c[0] == sig["size"] and c[1] == sig["mtime"]:
        return c[2]
    h = hashlib.sha1()
    with open(lp(p), "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    cache[r] = [sig["size"], sig["mtime"], h.hexdigest()]
    return cache[r][2]


def main(full=False):
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8")) if MANIFEST.exists() else {}
    try:
        hashes = json.loads(HASH_CACHE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        hashes = {}
    today = datetime.now().strftime("%Y-%m-%d")
    seen, added, changed, failed = set(), [], [], []
    t0 = time.time()

    for p, ext in walk():
        r = rel(p)
        seen.add(r)
        try:
            st = os.stat(lp(p))
        except OSError as e:
            print(f"FEHLER  {r}: {e}", flush=True)
            continue
        sig = {"size": st.st_size, "mtime": int(st.st_mtime)}
        old = manifest.get(r)
        if old and not full and not old.get("error") and old["size"] == sig["size"]:
            if old["mtime"] == sig["mtime"]:
                continue
            # Google Drive reports slightly different mtimes on different PCs for the same file –
            # same size + same content hash means unchanged.
            if old.get("sha1") and file_hash(r, p, sig, hashes) == old["sha1"]:
                continue
        entry = {**sig, "type": ext.lstrip("."), "added": old["added"] if old else today,
                 "updated": today}
        try:
            entry["sha1"] = file_hash(r, p, sig, hashes)
        except OSError:
            pass
        if ext in EXTRACTORS:
            try:
                text, meta = EXTRACTORS[ext](p)
                entry.update(meta)
                entry["chars"] = len(text)
                out = mirror_path(r)
                os.makedirs(lp(out.parent), exist_ok=True)
                header = f"# {p.name}\n\nQuelle: `{r}`\n"
                if meta.get("scanned"):
                    header += "\n> Gescanntes/Bild-PDF: kaum Text extrahierbar. Original direkt ansehen.\n"
                with open(lp(out), "w", encoding="utf-8") as f:
                    f.write(header + text)
            except Exception as e:  # corrupt / password-protected / online-only file / broken library
                err = f"{type(e).__name__}: {e}"[:200]
                failed.append((r, err))
                if old and not old.get("error"):
                    continue  # keep the last good extraction instead of overwriting it with an error
                entry["error"] = err
                if old:  # still failing – record, retry next run, but don't log it as a change again
                    manifest[r] = entry
                    continue
        manifest[r] = entry
        (changed if old else added).append(r)
        if (len(added) + len(changed)) % 25 == 0:  # checkpoint so a crash doesn't lose progress
            save_manifest(manifest)
        print(("NEU  " if not old else "GEÄND") + f"  {r}", flush=True)

    removed = [r for r in manifest if r not in seen]
    for r in removed:
        manifest.pop(r)
        m = mirror_path(r)
        if os.path.exists(lp(m)):
            os.remove(lp(m))

    try:
        HASH_CACHE.parent.mkdir(parents=True, exist_ok=True)
        HASH_CACHE.write_text(json.dumps(hashes), encoding="utf-8")
    except OSError:
        pass
    # Only rewrite shared files when something changed – both PCs run this, avoid needless Drive churn.
    if added or changed or removed or failed:
        save_manifest(manifest)
        write_files_md(manifest)
        write_index_md(manifest)
    if added or changed or removed:
        with open(ASSISTANT / "CHANGELOG.md", "a", encoding="utf-8") as f:
            f.write(f"\n## Sync {datetime.now():%Y-%m-%d %H:%M}\n")
            for label, items in (("Neu", added), ("Geändert", changed), ("Entfernt", removed)):
                for r in items:
                    f.write(f"- {label}: `{r}`\n")

    print(f"\nFertig in {time.time() - t0:.0f}s: {len(added)} neu, {len(changed)} geändert, "
          f"{len(removed)} entfernt, {len(failed)} Fehler, {len(manifest)} Dateien gesamt.")
    for r, err in failed:
        kept = " (alte Textversion behalten)" if not manifest.get(r, {}).get("error") else ""
        print(f"FEHLER  {r}: {err}{kept}")


def save_manifest(manifest):
    tmp = MANIFEST.with_suffix(".tmp")
    tmp.write_text(json.dumps(manifest, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")
    os.replace(tmp, MANIFEST)


def describe(e):
    bits = [e["type"].upper()]
    if "pages" in e:
        bits.append(f"{e['pages']} {'Folien' if e['type'] == 'pptx' else 'S.'}")
    if e.get("scanned"):
        bits.append("gescannt")
    if e.get("error"):
        bits.append("FEHLER")
    return ", ".join(bits)


def write_files_md(manifest):
    """Full catalogue grouped by directory; images collapsed per folder."""
    by_dir = {}
    for r, e in sorted(manifest.items()):
        d, _, name = r.rpartition("/")
        by_dir.setdefault(d, []).append((name, e))
    lines = ["# Dateikatalog (automatisch generiert – nicht bearbeiten)\n",
             "Pfade relativ zum Studienordner. Text-Kopie: `_assistant/text/<pfad>.md`.\n"]
    for d in sorted(by_dir):
        lines.append(f"\n## {d or '(Wurzel)'}")
        imgs = [n for n, e in by_dir[d] if e["type"] in {x.lstrip('.') for x in IMAGE_EXT}]
        for n, e in by_dir[d]:
            if n not in imgs:
                lines.append(f"- {n} — {describe(e)}")
        if imgs:
            lines.append(f"- {len(imgs)} Bilder/Fotos: {', '.join(imgs[:6])}{' …' if len(imgs) > 6 else ''}")
    (ASSISTANT / "FILES.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_index_md(manifest):
    """Short overview: counts per top folder + recently added files."""
    tops = {}
    for r, e in manifest.items():
        top = r.split("/")[0] if "/" in r else "(Wurzel)"
        t = tops.setdefault(top, {"n": 0, "latest": ""})
        t["n"] += 1
        t["latest"] = max(t["latest"], e["added"])
    recent = sorted(((e["added"], r) for r, e in manifest.items()), reverse=True)[:40]
    lines = [f"# Studienordner – Übersicht (Stand {datetime.now():%Y-%m-%d %H:%M})\n",
             "| Ordner | Dateien | zuletzt neu |", "|---|---:|---|"]
    for top in sorted(tops):
        lines.append(f"| {top} | {tops[top]['n']} | {tops[top]['latest']} |")
    lines += ["\n## Zuletzt hinzugefügt\n"]
    lines += [f"- {d} — `{r}`" for d, r in recent]
    (ASSISTANT / "INDEX.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(full="--full" in sys.argv)
