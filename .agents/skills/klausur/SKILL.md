---
name: klausur
description: Exam preparation for one course – analyse past exams, build a study plan to the exam date, run an interactive quiz, generate a mock exam, or grade/record an attempt. Use when the student wants to prepare for, practise for, or reports results of an exam ("Klausur", "Nachklausur", "exam", "quiz me", "Probeklausur", "hier meine Ergebnisse").
argument-hint: <Kurs> [analyse|plan|quiz|probe|auswerten]
---

# /klausur – Prüfungsvorbereitung

## 0. Kontext laden (immer)

- Resolve the course via the course table in `AGENTS.md` (accept short names, e.g. SWE2, KoRe, IPD, OOP).
- Read `_assistant/STATUS.md` (exam date), `_assistant/memory/MEMORY.md` and `_assistant/lernstand/<Kurs>.md` if it exists.
- Collect exam material from **both** the course folder and its Altklausuren folder: Altklausuren, Demo-/Musterklausuren,
  Prüfungsthemen, Klausurvorbereitung, Fragenkataloge, Übungen. Use `_assistant/FILES.md` and grep `_assistant/text/`.
  Photos (`.jpeg`) and *gescannt* PDFs must be read visually.

If no mode is given: an attempt with "Korrektur ausständig" in the lernstand → offer **auswerten** first; otherwise
follow the course's practice preferences in its lernstand file; if there are none, ask which mode.

**Exam format per course.** Before practising, make sure the lernstand file's header records the course's exam format
(from Demo-/Altklausuren, Prüfungsthemen, syllabus): duration, points, task types, aids, how answers are given
(handwritten → paper + photos; MC/theory → typed in chat; calculations → show steps). If missing, determine it (analyse)
and write it there. Every quiz/probe/grading follows that format, not a generic one.

## Modi

### analyse → `_assistant/notes/<Kurs>/Klausuranalyse.md`
- Exam format: duration, points, task types (Theorie, Rechnen, Code schreiben/lesen, MC), aids allowed, lecturer.
- Weight sources by recency, per the ranking in AGENTS.md: current Demoklausur/Prüfungsthemen and current-term slides
  first, recent Altklausuren next, old ones (or other lecturers) least. Date every source (year, lecturer).
- Topic table: topic | in current material? | in Demoklausur/Prüfungsthemen? | in which Altklausuren (year) | typical task | points share | source.
- "Sicher dran" = stressed by current material/Demoklausur; "wahrscheinlich" = current slides + recent exams;
  "unwahrscheinlich" = only in old exams, not in current slides.
- **A demo task shows the format, not the content.** Never rate one demo example as "sicher dran" and downgrade the rest.
  List every enumeration in the current slides ("X Schritte", "X Aufgaben", "X Kriterien") and definitions, and drill
  them as cards – lecturers often ask exactly those.
- Keep it factual; cite files. Re-use and update this file on later runs instead of redoing it.

### plan → `_assistant/notes/<Kurs>/Lernplan.md` (only on request)
Default rhythm (unless the student's memory says otherwise): start **14 days before the exam**. Week 1: learn and
repeat the material – it must be done by the end of week 1; if time runs short, cut by exam relevance, never push
week 2. Week 2: no new material, repetition plus **one mock exam per day** in the real exam format.
Order topics by (exam frequency × weakness from lernstand). Daily blocks with concrete tasks (which slides, which
old-exam tasks). Account for other exams in STATUS.md running in parallel. When a new exam date lands in STATUS.md,
point out the start date (−14 days) and the switch to mock exams (−7 days) on your own.

### quiz (interaktiv, im Chat)
**Session-Ablauf:**
1. **Aufwärmen – kumulativ:** every session starts with a short repetition of (a) the open mistakes in the
   Fehlerprotokoll **and** (b) every topic covered on previous days (one quick task per topic, new numbers),
   before anything new. The repetition grows with the plan – nothing learned earlier gets dropped.
2. **Neues Thema:** short explanation (recipe + meaning, one small example, cite slides) → mini task with easy numbers →
   the **real Altklausur task** solved alone. Old-exam tasks are the core practice material.
3. Short messages (one step per message, no scrolling); split explanations over several turns.

- One question at a time, in the style of the real exam, weighted towards weak and frequent topics.
- Wait for the answer. Then: correct/partly/wrong, the model answer, *why*, source (clickable link, see AGENTS.md).
- Concrete numbers beat abstract recipes ("2⇄5⇄8, the 9 goes at the end – which arrows are new?").
- At most ~2 new topics per day. Signs of exhaustion (guessing, "ich gebe auf") → suggest a break, don't push on.
- Don't skip difficulty steps (guided → half-guided → alone on paper).
- Code tasks: let the student write the code, then review it like the grader would (compile errors, edge cases, style
  points). In code always use the real identifiers (`sum(root)`), never translated words (`sum(Wurzel)`).
- Every ~5 questions give a short score; at the end write results to the lernstand file.

### probe → `notes/<Kurs>/Probeklausur_<YYYY-MM-DD>.md` + `..._Loesung.md`
New mock exam mirroring format, length, and point distribution of the real ones (not copied tasks – varied numbers/scenarios).
Separate solution file with points per step. State the time limit; offer to grade when the student is done.

### auswerten
The student pastes or points to an attempt/result (e.g. from a cold exam in another session, or a photo of a solution).
Grade it against the solution/analysis, then update the lernstand file. This is also the entry point for importing
results that come from elsewhere.

## Lernstand-Datei `_assistant/lernstand/<Kurs>.md`

```markdown
# Lernstand <Kurs>
Prüfung: <Datum> · zuletzt aktualisiert: <Datum>
Prüfungsformat: <Dauer, Punkte, Aufgabentypen, Hilfsmittel, Abgabeform>

## ▶ Hier weitermachen
<aktueller Schritt, was noch fehlt, nächste 2–3 Schritte>

## Themen
| Thema | Stand (❌/🟡/✅) | Letzte Übung | Notiz |

## Fehlerprotokoll
- <Datum> – <Thema>: <konkreter Fehler / Missverständnis> → <richtige Idee>

## Versuche
- <Datum> – <Art (Kalt-Klausur/Probe/Quiz)>: <Punkte/Ergebnis>, <Kurzfazit>
```
Always update this after every finished step – it's what lets the next session pick up where this one stopped.
