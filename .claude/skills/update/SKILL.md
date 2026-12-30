---
name: update
description: Show what is new in the study assistant and install the newest version from GitHub after the student confirms – only the pack's own files change, never their material, progress, notes or personal setup. Use when the student types /update, asks for an update or "was ist neu", or when the hook reported "Update verfügbar".
---

# /update – neue Version holen

Reply in the student's language. Commands are `/name` in Claude Code; in ChatGPT the student just writes the name without a sign
("setup", "klausur KoRe") or picks it with `@` – use the
form of the app you run in. On a Mac `python` is `python3`. Short messages; the student never types in a terminal.

## 1. Was ist neu? (read-only)
Run `python _assistant/tools/update.py --notes`.
- "Aktuell: … neueste Version" → say so in one line and stop.
- "Fehler: …" → show the message in plain words (usually no internet) and stop.
- Otherwise: installed and newest version, then the changes **summarised for a student** in at most 6 bullets
  (what they will notice, not file names). Then, in one line each:
  - what stays untouched: their documents, Altklausuren, progress, notes, preferences, Moodle login and setup
  - that the old pack files are backed up to `_assistant/backup/` first
  - ask: "Jetzt aktualisieren?"
  Wait for the answer. No → stop.

## 2. Installieren
One line first: the next step replaces the assistant's own files – please allow it. Then run
`python _assistant/tools/update.py --apply` and show its result in two or three plain lines.
On "Fehler: …": nothing was changed – say so and stop.

## 3. Nur bei `AGENTS_UMBAU_NÖTIG` (packs from before 1.0.0)
Their `AGENTS.md` still holds personal data **and** all general rules in one file; from now on the general rules live
in `_assistant/RULES.md` (updated by /update) and `AGENTS.md` only holds the personal part.
- Copy the current `AGENTS.md` to `_assistant/backup/AGENTS-vor-update-<YYYY-MM-DD>.md`.
- Build the new `AGENTS.md` from `_assistant/setup/AGENTS.template.md` with **their** values taken from the old file:
  name, programme and school, the folder-layout lines, the full course table (every row unchanged), the source notes.
  Remove the template's comment lines.
- Personal rules in the old file that are not in the old pack's general text (things they asked for, e.g. a course's
  special handling) → keep them: course-specific ones stay in `AGENTS.md` under the course table, learning
  preferences go to `_assistant/memory/` as a short file plus a line in `MEMORY.md`. When unsure whether a line was
  personal, keep it in `AGENTS.md`.
- Tell them in one line what moved where, and that the backup is there.

## 4. Abschluss
- In one line: start a **new session** in this folder (in ChatGPT: a new chat in the project), so the new version is
  loaded – this session still runs on the old instructions.
- If `update.py` said the Moodle hook was moved, mention it in one line (nothing for them to do).
- Only if the changes name a new Rechenblatt or Abfrageblatt page **and** its entry (`rechenblatt`, `abfrageblatt`) in
  `_assistant/config.json` has a `slug`: upload that page again as in the last section of its README
  (`_assistant/tools/rechenblatt/` or `_assistant/tools/abfrageblatt/`). An update replaces the templates only, never the
  student's own pages.
