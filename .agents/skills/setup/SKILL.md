---
name: setup
description: First-time setup of the study assistant in this folder – installs Python and libraries, connects Moodle, creates the course folders (also for subjects outside Moodle), personalises AGENTS.md, sorts in Altklausuren, runs the first download and index, and gives a tour. Use when the student types /setup, says "setup"/"richte mich ein", when AGENTS.md still says the assistant is not set up, or when they want to add a new semester, a subject or Altklausuren later.
---

# /setup – Studien-Assistent einrichten

**Language:** the student's own. `/setup` usually arrives as a bare command, so until the student writes a real
sentence use the PC's display language (`(Get-UICulture).Name`, on a Mac `defaults read -g AppleLocale`: `de-*` → German, `en-*` → English, otherwise that
language). From their first sentence on, mirror the language they write in. The example wordings below are German –
translate them. Everything written for the student (AGENTS.md prose stays English, but lernstand headings, STATUS,
messages) follows their language; record it in `_assistant/memory/lernvorlieben.md`.
If it is not German, also add `"language": "en"` to `_assistant/config.json` before the first download: the generated
`Moodle-Infos.md` and `last-run.md` are then written in English. The command names stay German – when you first name
one, say what it means (`/klausur` = exam, `/lernzettel` = study sheet, `/hilfe` = help, `/praesi` = slides).

**Which app:** this pack runs in Claude Code (Claude desktop app, tab Code) and in Codex (ChatGPT desktop app). Commands
are `/name` in Claude Code; in ChatGPT the student just writes the name
without a sign ("setup", "klausur KoRe") or picks it with `@` – whenever you name a command to the student, use the form of
the app you are running in. "the app" below means that app.

Plain words, no jargon. **One step per message**; wait for the answer where you ask something. Re-runnable: before
each step check whether it is already done and skip it with one line ("Python ist schon da ✔"). The student never
types in a terminal – you run every command.

Before each command that will show an "Allow"/"Erlauben" prompt for something that changes the PC (installing Python,
cloning a repository, the optional scheduled task), say in one line what it does and that they should click allow.

## 0. System-Check
PowerShell: `$env:OS` prints `Windows_NT` → go on. No PowerShell: `uname` prints `Darwin` → a Mac: say in one line that the
Mac version is a beta ("wenn etwas hängt, sag mir genau, was du siehst"), then go on with the **Mac** lines below.
Anything else → "Der Assistent läuft im Moment nur unter Windows und (Beta) am Mac." and stop.

**Mac, for the whole setup:** `python` is `python3` in every command. Skip everything about winget, PATH, the Store stub and
the 4-hour task.

## 1. Begrüßung (one message)
- What this is, 3 lines: Moodle-Unterlagen landen automatisch in Ordnern pro Fach, alles wird durchsuchbar, und Claude
  trainiert mit dir im Format der echten Klausur und merkt sich, wo du stehst.
- Setup dauert ~15–20 Minuten plus der erste Download. Ein paar Mal fragt Claude um Erlaubnis – das ist normal.
- Then ask, in one message, **with no defaults or examples of a specific school**: Wie soll ich dich nennen? Was
  studierst du, und an welcher Hochschule? In welchem Semester bist du gerade? Willst du auch die Unterlagen früherer
  Semester haben?
- Moodle address: `_assistant/config.json` holds `moodle_url`. If their school's Moodle is a different one, ask for
  the address of the page where they log in to Moodle (e.g. copied from the browser's address bar, without
  `/login/…` or `/my/…` at the end; a folder such as `https://school.edu/moodle` stays) and write it there. If their school has no Moodle, skip steps 3 and the Moodle part
  of 4 and 7 – every subject is then set up as in step 4b.

## 2. Python
- Check: `python --version` and `(Get-Command python).Source`. A path containing `WindowsApps` is the Store stub = missing.
- **Mac:** first `xcode-select -p`. If that fails and `which python3` says `/usr/bin/python3` (or nothing), do not run python3 – it
  would only open Apple's developer-tools installer. Give the link https://www.python.org/downloads/macos/ with these steps:
  the newest "macOS 64-bit universal2 installer" herunterladen, öffnen, durchklicken. Then a new session and `/setup` again.
  Otherwise check `python3 --version` (3.9 or newer). If pip answers "externally-managed-environment" (Homebrew), use the
  python.org installer as well.
- Windows, missing → check `winget --version`. With winget: say "Jetzt wird Python installiert (kostenlose Programmiersprache,
  die die Helfer-Skripte brauchen)", then
  `winget install -e --id Python.Python.3.13 --scope user --accept-source-agreements --accept-package-agreements`.
  The new PATH is not visible to this session yet: use `$env:LOCALAPPDATA\Programs\Python\Python313\python.exe` as
  the full path for the rest of this setup (check it exists) and add the PATH entry for this session with
  `$env:Path = "$env:LOCALAPPDATA\Programs\Python\Python313;$env:LOCALAPPDATA\Programs\Python\Python313\Scripts;$env:Path"`
  in every later PowerShell command of this setup. Tell the student: after setup, close the app completely once
  and open it again, so `python` is found everywhere.
- No winget → give the link https://www.python.org/downloads/ with exactly these steps: "Download Python" klicken,
  Datei öffnen, **Haken bei "Add python.exe to PATH" setzen**, "Install Now". Then: die App ganz schließen, neu öffnen,
  in diesem Ordner eine neue Session starten und wieder `/setup` tippen. Stop here.
- Libraries: `python -m pip install --user --quiet --disable-pip-version-check --prefer-binary pymupdf python-pptx python-docx certifi pypdf`
  Run the two pip commands of this step exactly as written (no extra packages or flags): in Claude Code
  they are pre-approved; any other pip install asks the student first, on purpose.
- Self-test: `python -c "import lxml.etree, pymupdf, pptx, docx, certifi, pypdf"`. If it fails with a DLL error in lxml:
  `python -m pip install --user --quiet --force-reinstall --no-cache-dir lxml` and test again; if it still fails, say
  Word/PowerPoint are read through a built-in fallback (same text) and go on.

## 3. Moodle verbinden
- Skip if `python _assistant/tools/moodle_fetch.py --courses` works without "Kein Moodle-Token"/"Token ungültig"
  (then go straight to step 4 with its output).
- Explain: "Jetzt öffnet sich dein Browser. Melde dich wie immer bei Moodle an. Am Ende fragt der Browser, ob er einen
  Link mit einer App öffnen soll – auf **Link öffnen** klicken. Dein Zugang bleibt nur auf diesem PC, ich sehe ihn nie."
- Run `python _assistant/tools/moodle_fetch.py --setup` **in the background** and wait for it to finish (max. 5 min).
  Success line: "OK – angemeldet als <Name>". On failure show the script's message and offer to try again. If the
  school's Moodle refuses app access (error about the mobile service), say so plainly and continue as "no Moodle" (4b).
- **Mac:** the browser asks whether to open "Studien-Assistent Login" – a tiny helper app the script builds for this one login
  and deletes afterwards. Same click: allow/open.
- The scripts print German; pass everything on in the student's language.
- Never read, print or copy the login file `moodle_token.txt` (Windows: `%APPDATA%\StudyAssistant`, Mac:
  `~/Library/Application Support/StudyAssistant`).
- In ChatGPT (Codex) the login and the downloads need internet and write outside this folder (`%APPDATA%`, a temporary
  registry entry for the browser link). The pack's `.codex/rules` allow its own scripts once the student trusts this
  project. If a command is still blocked by the sandbox (no network, access denied), say in one line what it needs and
  ask the student to approve it with full access for this one command.

## 4. Fächer
### 4a. Aus Moodle
- Run `python _assistant/tools/moodle_fetch.py --courses` and read the table (ID, start date, Moodle name).
- Show **every** course that could be this semester's – including ones with another programme's code or a prefix like
  "VT:" (lectures are often shared between programmes, and such courses can have old start dates). Never drop a
  course silently: list unsure ones under "Vielleicht – gehört eins davon zu dir?". Leave out only clear non-courses
  (department info pools, admin courses) and say so in one line.
- Start dates are only a hint (a course can open months early). Term label: start Aug–Jan → `WS YYYY-YY`,
  Feb–Jul → `SS YYYY`. Propose folder names `Semester N (<Term>)/<Kurs>` with a clean course name (drop codes like
  "(WIN-B - 243336)" and prefixes like "VT:", keep the lecture's wording). Earlier terms only if the student wanted them.

### 4b. Fächer ohne Moodle
In the same message ask: **"Fehlt ein Fach? Manche Fächer laufen nicht über Moodle – z.B. über GitHub, Teams oder
E-Mail."** For each missing subject create the folder too and ask once where its material comes from:
- **GitHub/Git link** → check `git --version`. With git: `git clone <link> "<Kursordner>/<repo-name>"` (one line before:
  what cloning does). Without git: tell them to download the repo as ZIP (on GitHub: **Code** → **Download ZIP**) into
  the folder; `/sync` offers to unzip.
- **Teams, OneDrive, SharePoint, a website or other link** → note the link; the student drops files into the folder.
- **Nothing online / slides by e-mail** → the student drops files into the folder.
Record the source per subject in the course table (step 6). Nothing here is fixed: later `/sync` or `/setup` can add,
rename or re-source a subject.

- Show the final list, let the student correct it, then create the folders.
- Delete `_assistant/moodle/courses.json` (only during this first setup, so the new folders are matched fresh) and run
  `--courses` again. Check the mapping: every Moodle subject's folder has its course, `enabled` is true for every
  course whose folder you created (older terms are off by default – set them to true in `courses.json` if wanted); a
  course matched to a wrong folder → set its `folder` right or to null. Fix by editing `courses.json` (`folder` = path
  relative to this folder with `/`, `enabled` = true/false).

## 5. Altklausuren
Ask: "Hast du schon Altklausuren (alte Prüfungen) heruntergeladen? Wenn ja, wo liegen sie?"
- Yes → look at that folder, propose how its subfolders map to the subjects, and copy them into `Altklausuren/` keeping
  their structure (copy, don't move, unless the student says move). Note the mapping subject → Altklausuren subfolder.
  A subfolder that matches no subject → ask (it may be a subject missing from step 4).
- No → explain: where Altklausuren come from differs by programme and year – usually a shared folder passed around
  in the year group (Google Drive, OneDrive, Discord, WhatsApp) or something a lecturer put on Moodle. Ask older
  students or the year group; once they have them, put them (unzipped or as zip) into the `Altklausuren` folder here
  and type `/sync`. Never name a specific source as if it were certain.
  Carry on without – the assistant then works from the current slides until Altklausuren arrive.

## 6. AGENTS.md und Status schreiben
- Build `AGENTS.md` from `_assistant/setup/AGENTS.template.md`: replace every `{{…}}` (name, programme and school,
  layout lines, course table). Course table: Semester | Fach (folder name) | Kurzname | Quelle (Moodle / Git: link /
  Link: … / selbst ablegen) | Altklausuren folder (or –). Short names: the usual abbreviations or the first word.
  Remove the template's comment lines. Overwrite the bootstrap `AGENTS.md` with it. Leave `CLAUDE.md` as it is (it only
  imports `AGENTS.md`, so both apps read the same instructions).
- Build `_assistant/STATUS.md` from `_assistant/setup/STATUS.template.md` (term, subjects; dates follow in step 7).

## 7. Erster Download + Index
- Say it can take a while (many files; cloud folders are slower). Run `python _assistant/tools/moodle_fetch.py` in the
  background (it runs the indexer at the end; without Moodle run `python _assistant/tools/sync.py`). While it runs, do step 8.
- When done: report files per subject from `_assistant/moodle/last-run.md`, then fill `_assistant/STATUS.md`:
  open deadlines from every `<Fach>/Moodle-Infos.md`, and **exam dates from everything** – grep the whole text index
  (`_assistant/text/`) for Klausur/Prüfung/Exam/Test/Endprüfung near a date (slides of the first and last lectures,
  syllabus, "Allgemeines zur LV" files often have them). Mark guesses with ~, cite file and page, ignore dates from
  earlier years.
- Exam dates are often not on Moodle (they come from the school's exam registration / campus system or are announced
  in class). So for every subject still without a date, ask once: "Für <Fächer> habe ich noch keinen Prüfungstermin
  gefunden. Weißt du schon welche? Ein Screenshot deiner Prüfungsanmeldung geht auch." Enter what they give; the rest
  stays "?" – it can be added any time ("KoRe-Klausur ist am 28.1.").

## 8. Wie soll ich mit dir lernen? (while the download runs)
First show the defaults in one short message, so they know what they get without saying anything:
"So arbeite ich, wenn du nichts änderst:"
- kurze Nachrichten, ein Schritt pro Nachricht
- du rechnest und schreibst selbst – ich gebe erst Hinweise, die Lösung nach deinem Versuch
- jeder Fachblock startet mit ca. 10 Minuten Wiederholung: offene Fehler, Themen vom Vortag, ältere im Wechsel
- Prüfungsvorbereitung ab 14 Tage vorher, in der letzten Woche täglich eine Probeklausur
- ich sage dir direkt, wenn etwas falsch ist oder Zeitverschwendung wäre
- ich merke mir, was bei dir funktioniert, und passe mich an

Then ask with a multiple-choice question tool if the app has one (Claude Code: **AskUserQuestion**, recommended
option first; "Other" lets them type their own; it takes at most 4 questions per call, so 1–4 in one call and 5 right
after) – otherwise ask the same as one plain message with numbered options, answerable like "1a 2a 3b 4a 5a":
1. Nachrichten: "Kurz, Schritt für Schritt (Empfohlen)" / "Ausführlich am Stück" / "Je nach Thema"
2. Beim Üben: "Erst Hinweise, Lösung nach meinem Versuch (Empfohlen)" / "Lösung gleich zeigen, dann erklären"
3. Prüfungsstart: "14 Tage vorher (Empfohlen)" / "7 Tage vorher" / "3 Tage vorher"
4. Ton: "Direkt, mit Widerspruch wenn nötig (Empfohlen)" / "Freundlich und vorsichtig"
5. Wiederholung am Anfang jedes Fachblocks: "Ca. 10 Min – Fehler, Vortag, ältere im Wechsel (Empfohlen)" /
   "Ca. 5 Min – nur Fehler und Vortag" / "Ca. 20 Min – alle bisherigen Themen" / "Keine Wiederholung"
Then one open question in plain text: "Was nervt dich an KI-Tutoren oder Lern-Apps? (Darf auch 'nichts' sein.)"
If the tools `mcp__claude-artifacts__*` exist (check with ToolSearch; never in ChatGPT), ask in the same message: "Hast du ein
Tablet, am besten mit Stift? Dann bekommst du Aufgaben zum Zeichnen und Rechnen auf einem karierten Blatt, auf dem du direkt schreibst."
Write the answer to `_assistant/config.json` as `"rechenblatt": {"tablet": true}` or `false`. The page itself is created with
the first task for drawing or calculating (`/klausur`), nothing more to do here.
Write everything else to `_assistant/memory/lernvorlieben.md` (frontmatter `name`, `description`, `metadata.type: user`;
plus the language from above; only deviations from the defaults and the annoyances, each as a rule) and keep the line
in `_assistant/memory/MEMORY.md`. Then say in one line what you will do differently because of their answers (nothing changed → skip this).
Tell them it can be changed any time – just say "ab jetzt bitte …".

## 9. Neues automatisch holen (no question)
Switch on the background check (also without Moodle – it checks for assistant updates too): it runs `auto_check.py`
on every message the student sends, starts a Moodle pull when the last one is older than 6 hours, and once a day
looks for a new version of the assistant. The pack ships without it on purpose – before Python is installed, every
message would show a hook error. Skip whatever is already there.
- One line first: "Ich schalte jetzt den automatischen Abruf ein – dafür lege ich eine persönliche Einstellungsdatei
  in diesem Ordner an. Bitte erlauben."
- `.claude/settings.local.json` (Claude Code; personal – `/update` never replaces it, unlike `.claude/settings.json`,
  which you leave as it is): create it, or add next to what is there,
  `"hooks": {"UserPromptSubmit": [{"hooks": [{"type": "command", "command": "pythonw", "args": ["${CLAUDE_PROJECT_DIR}/_assistant/tools/auto_check.py"], "timeout": 10}]}]}`
  Keep this exact form (`command` + `args`, `pythonw`): Claude Code then starts Python directly, with no shell in
  between, so it works the same whether the PC has Git Bash or only PowerShell; `pythonw` never opens a console
  window, and its one line of output still reaches Claude. **Mac:** there is no `pythonw`; as `command` write the full path
  that `python3 -c "import sys; print(sys.executable)"` prints.
- `.codex/hooks.json` (ChatGPT): `{"hooks": {"UserPromptSubmit": [{"hooks": [{"type": "command", "command": "python _assistant/tools/auto_check.py"}]}]}}`
  (Mac: `python3`.) ChatGPT protects the `.codex` folder, so it asks before writing there. It also skips a new hook until the
  student has approved it: tell them in one line to click **Review hooks** at the input field (or Settings → Hooks) and
  trust it. It is this folder's own `auto_check.py`.
Write both files whichever app you run in, so the student can switch apps later. If Python was just
installed, the check works once the app has been restarted (step 10 reminds them).

Tell the student, one short message: "Du musst nichts tun: Immer wenn du mir schreibst und der letzte Moodle-Abruf
älter als 6 Stunden ist, hole ich im Hintergrund das Neue – egal ob in einer neuen oder einer alten Session. Und mit
`/sync` jederzeit sofort. Gibt es eine neue Version von mir, sage ich es dir einmal – `/update` zeigt dann, was neu
ist, und installiert erst, wenn du ja sagst."
(Without Moodle, leave out the Moodle part of that message.)
Only if the student says their PC runs all day anyway, offer the extra 4-hour pull: say it creates a Windows "geplante
Aufgabe", then run `powershell -ExecutionPolicy Bypass -File "_assistant\tools\auto_fetch.ps1"`.

## 10. Rundgang (finish)
"Fertig ✔" and then one overview message in four short blocks, everything filled with *their* subjects and short names.
Also write the same overview to `ANLEITUNG.md` in this folder so they can reread it.

**Was ich kann**
- Moodle-Unterlagen, Ankündigungen, Abgaben und Noten holen – von selbst, sobald der letzte Abruf älter als 6 Stunden ist
- jede Folie, jede Übung, jede Altklausur in Sekunden finden und als Link öffnen
- erklären, mit kleinen Beispielen, Schritt für Schritt
- herausfinden, was in einer Prüfung wahrscheinlich drankommt (aktuelle Unterlagen vor alten Klausuren)
- mit dir üben im Format der echten Prüfung, Probeklausuren schreiben und korrigieren – auch Fotos deiner Handschrift
- dich auf deinem Abfrageblatt abfragen, am Handy, PC oder Tablet: Lückentexte, Begriffe, Bilder beschriften, Auswahlfragen
- (nur mit Tablet) Aufgaben zum Zeichnen und Rechnen auf dein Rechenblatt drucken: mit dem Stift lösen, auf Fertig tippen, ich korrigiere
- Lernzettel und Lernpläne bis zum Prüfungstermin, Termine und Abgaben im Blick behalten
- mir merken, wo du stehst, welche Fehler du machst und was bei dir funktioniert

**Wie es funktioniert**
- Alles liegt in diesem Ordner: deine Unterlagen in `Semester …/<Fach>/`, Ankündigungen/Abgaben in `<Fach>/Moodle-Infos.md`,
  alles, was ich für dich mache, in `_assistant/notes/<Fach>/`, dein Fortschritt in `_assistant/lernstand/`.
- **Pro Fach eine Session:** in der App eine neue Session/einen neuen Chat in diesem Ordner starten, z.B. `/klausur <Kurzname>`. Die Session
  kannst du offen lassen und immer wieder weitermachen – oder schließen: der Stand liegt im Ordner, eine neue Session
  macht genau dort weiter.
- Für Allgemeines ("Was ist fällig?", "Was gibt's Neues?") eine kurze neue Session im Ordner öffnen – so bleiben
  die Fach-Sessions beim Thema.
- Sag mir einfach, wenn dich etwas stört ("ab jetzt bitte …") – ich merke es mir.

**Befehle – kannst du nutzen, musst du nicht** (table: Befehl | wofür | Beispiel aus ihren Fächern): `/hilfe`, `/sync`,
`/klausur <Fach>`, `/klausur <Fach> analyse|plan|quiz|probe|auswerten`, `/lernzettel <Fach/Datei>`, `/praesi <Arbeitsblatt/Thema>`, `/setup`, `/update`.
Then: "Ohne Befehl geht genauso alles – einfach normal fragen, z.B.:" and 5–6 examples with their subjects:
'Was ist bis nächste Woche alles fällig?', 'Fass mir die Folien von heute in <Fach> zusammen', 'Was gibt's Neues?',
'Erklär mir …', 'Wo war die Folie zu …?', 'Mach mir eine Probeklausur für <Fach>'.

**Nächster Schritt** – run `/hilfe`'s state part (next exams/deadlines + one concrete recommendation).
If Python was installed in step 2: reminder to close and reopen the app once.
