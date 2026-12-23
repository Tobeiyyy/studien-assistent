---
name: sync
description: Pull new Moodle material and index new or changed study material (new slide decks, Moodle downloads, Altklausuren) into the assistant's text index and report what's new. Use when the student says they added/downloaded new material, asks "what's new", or when a file they mention isn't in the index yet.
---

# /sync – neues Material erfassen

0. **Moodle abrufen** (if the course table in `AGENTS.md` has a subject with source `Moodle`):
   ```
   python _assistant/tools/moodle_fetch.py
   ```
   Downloads new/updated files from Moodle into the mapped course folders (`_assistant/moodle/courses.json`),
   writes `<Kurs>/Moodle-Infos.md` (announcements, links, assignments, grades) and runs the indexer itself – then skip step 2.
   Also read `_assistant/moodle/last-run.md` (the automatic pull may have fetched things since the last session).
   "Token ungültig" → run `python _assistant/tools/moodle_fetch.py --setup` yourself in the background and tell the
   student to log in in the browser that opens and click "Link öffnen" at the end. Never read, print or handle the token.
   A new Moodle course (new term) → run `--courses`, propose a folder `Semester N (<WS|SS> YYYY[-YY])/<Kurs>`, create it
   after the student confirms, run `--courses` again and add the course to the table in `AGENTS.md`.

0b. **Fächer außerhalb von Moodle** (column "Source" in the AGENTS.md course table):
   `Git: …` → `git -C "<Kursordner>/<repo>" pull` for each (the app asks the student to allow it; git missing → say so once, skip);
   `Link: …` → if a subject's folder got nothing new for 2+ weeks during the term, remind the student of the link in one line.

1. **Unentpackte Zips prüfen.** List `*.zip` files in the current term folder (see `_assistant/STATUS.md`) and in
   `Altklausuren/` whose contents are not already extracted next to them. If there are any, show them and ask whether
   to extract (`Expand-Archive`, don't overwrite existing files without asking). Leave the zip in place.

2. **Indexer laufen lassen:**
   ```
   python _assistant/tools/sync.py
   ```
   It is incremental. Lines starting `NEU` / `GEÄND` are the changes; the last lines give totals and errors.
   A first run or a run after a big download can take minutes (cloud folders stream files on demand) – run it in the background.

3. **Bericht** (short), grouped by course:
   - new/changed files, with page count; flag *gescannt* files (no text → must be read visually)
   - errors (usually a file still downloading or password-protected → retry later)
   - new files in a folder that isn't in the AGENTS.md course table → propose where it belongs
   - new Altklausuren → which course they belong to; add the folder to the course table if missing
   - exam dates or deadlines in **any** new or changed file or new announcement in `Moodle-Infos.md` (grep the new
     text for Klausur/Prüfung/Exam/fällig/Abgabe near a date) → write them into `_assistant/STATUS.md` right away with
     the source, and report the change in one line; a date that contradicts one already there → ask which is right
   - files saved as "(Moodle-Update …)" → the lecturer changed slides the student had annotated; point out what changed

4. **Angebot:** for each new lecture deck of the current term, offer a `/lernzettel`. Don't generate unasked.
