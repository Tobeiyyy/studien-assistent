---
name: hilfe
description: Show an overview of the study assistant's commands plus the current state (next exams, days left, pending gradings) and recommend what to do now. Use when the student types /hilfe, asks "help", "what can you do", "what should I do now", "womit fang ich an", or opens a session without a concrete task.
---

# /hilfe – Überblick & nächster Schritt

If `AGENTS.md` still says the assistant is not set up yet, say so in one line and recommend `/setup` – nothing else.

Reply in the language the student is writing in. Keep it to one screen. Commands are
`/name` in Claude Code; in ChatGPT the
student just writes the name without a sign ("setup", "klausur KoRe") or picks it with `@` –
show them in the form of the app you are running in.

## 1. Stand (live, kurz)

Read `_assistant/STATUS.md` and every `_assistant/lernstand/*.md`. Show:
- next exams and deadlines with **days left from today** (sorted by date; mark estimated dates with ~)
- anything open: attempts marked "Korrektur ausständig", topics marked ❌
- last sync date (from the first line of `_assistant/INDEX.md`) – if older than ~7 days during the term, mention `/sync`
- new material since last session: `_assistant/moodle/last-run.md` (Moodle pull) – list new files per course
  and any new announcements; if it reports errors (e.g. token expired), say how to fix

## 2. Befehle

Print this table (German student: keep the wording; otherwise translate everything except the command names, which
stay as they are, and add what a German name means, e.g. `/klausur` = exam, `/lernzettel` = study sheet):

| Befehl | Wofür | Beispiel |
|---|---|---|
| `/hilfe` | Diese Übersicht + was jetzt dran ist | `/hilfe` |
| `/sync` | Neues von Moodle holen + neue Dateien erfassen | nach neuen Folien/Altklausuren |
| `/klausur <Fach>` | Prüfungstraining im Format der echten Klausur dieses Fachs | `/klausur <Fach>` |
| `/klausur <Fach> probe` | Neue Probeklausur (+ Lösung separat), dann korrigieren | |
| `/klausur <Fach> quiz` | Eine Aufgabe nach der anderen, gezielt auf Schwächen | |
| `/klausur <Fach> auswerten` | Lösung (Fotos/Text) oder Ergebnisse korrigieren & eintragen | Fotos anhängen |
| `/klausur <Fach> analyse` | Welche Themen sicher/wahrscheinlich kommen (aktuelle Unterlagen > alte Klausuren) | |
| `/klausur <Fach> plan` | Lernplan bis zum Prüfungstermin | |
| `/lernzettel <Fach/Datei>` | Klausurfokussierter Lernzettel aus Folien | |
| `/praesi <Arbeitsblatt/Thema>` | PowerPoint mit echten Diagrammen und Sprechernotizen (Referat, Fallstudie) | |
| `/setup` | Einrichtung wiederholen oder ergänzen (neues Semester, Altklausuren) | |
| `/update` | Neue Version des Assistenten: zeigen, was neu ist, nach Bestätigung installieren | |

Fill the example column with real short names from the course table in `AGENTS.md`.
Then one line: *Ohne Befehl geht auch alles – einfach fragen ("erklär mir AVL-Bäume", "wo war die Folie zu Deckungsbeitrag?").*
And one line: *Tipp: pro Fach eine eigene Session in diesem Ordner starten – dann bleibt jede Unterhaltung bei einem Fach.*
If `rechenblatt` in `_assistant/config.json` has a `link`, one more line: *Dein Rechenblatt zum Rechnen und Zeichnen: <link>*
The same for `abfrageblatt` with a `link`: *Dein Abfrageblatt zum Abfragen: <link>*

## 3. Empfehlung

End with **one** concrete recommendation, chosen in this order:
1. an attempt with "Korrektur ausständig" → `/klausur <Fach> auswerten`
2. an exam within 21 days → `/klausur <Fach>` (continue at the weakest topic from its lernstand)
3. index older than 7 days → `/sync`
4. otherwise → a `/lernzettel` or `/klausur … quiz` for the current-term course with the newest unseen deck
