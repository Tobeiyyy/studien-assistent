"""Build dist/Studien-Assistent.zip from the committed state (git archive), check it, print the release notes.

    python dev/build_release.py            build + check
Then: git tag v<VERSION> && git push --tags && gh release create v<VERSION> dist/Studien-Assistent.zip --notes-file dist/notes.md
"""
import io
import re
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
PREFIX = "Studien-Assistent/"


def git(*args):
    return subprocess.run(["git", "-C", str(ROOT), *args], check=True, capture_output=True).stdout


def main():
    if git("status", "--porcelain").strip():
        sys.exit("Uncommitted changes – commit first, the zip is built from HEAD.")
    version = (ROOT / "_assistant" / "VERSION").read_text(encoding="utf-8").strip()
    blob = git("archive", "--format=zip", f"--prefix={PREFIX}", "HEAD")
    z = zipfile.ZipFile(io.BytesIO(blob))
    names = z.namelist()
    must = ["AGENTS.md", "CLAUDE.md", "README.md", "LICENSE", "_assistant/VERSION", "_assistant/RULES.md",
            "_assistant/tools/update.py", ".claude/skills/update/SKILL.md", ".agents/skills/update/SKILL.md"]
    missing = [m for m in must if PREFIX + m not in names]
    banned = [n for n in names if n[len(PREFIX):].startswith(("dev/", "CHANGELOG.md", ".git"))]
    if missing or banned:
        sys.exit(f"Bad zip – missing: {missing}, should not be there: {banned}")
    if z.read(PREFIX + "_assistant/VERSION").decode().strip() != version:
        sys.exit("VERSION in zip does not match working tree")
    # the two skill copies (Claude / ChatGPT) must be identical
    for n in names:
        if n.startswith(PREFIX + ".claude/skills/") and not n.endswith("/"):
            twin = n.replace("/.claude/skills/", "/.agents/skills/")
            if twin not in names or z.read(n) != z.read(twin):
                sys.exit(f"Skill copies differ: {n}")
    DIST.mkdir(exist_ok=True)
    (DIST / "Studien-Assistent.zip").write_bytes(blob)
    log = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    m = re.search(rf"^## {re.escape(version)}\b.*?\n(.*?)(?=^## |\Z)", log, re.S | re.M)
    if not m:
        sys.exit(f"CHANGELOG.md has no section for {version}")
    (DIST / "notes.md").write_text(m.group(1).strip() + "\n", encoding="utf-8")
    print(f"OK: dist/Studien-Assistent.zip (v{version}, {len(names)} entries, {len(blob)//1024} KB), dist/notes.md")


if __name__ == "__main__":
    main()
