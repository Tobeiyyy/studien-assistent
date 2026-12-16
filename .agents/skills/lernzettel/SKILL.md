---
name: lernzettel
description: Turn a lecture slide deck, chapter, or whole course into a compact, exam-focused study sheet (Lernzettel). Use when the student asks to summarise slides, make a Lernzettel/cheat sheet/Zusammenfassung, or after /sync finds a new deck and they accept the offer.
argument-hint: <Kurs | Datei | Thema>
---

# /lernzettel – Lernzettel aus Folien

1. **Quelle bestimmen.** A file → that file. A course → list its decks (from `_assistant/FILES.md`) and ask which, or all.
   A topic → grep `_assistant/text/` across the course to collect the relevant slides.
2. **Lesen.** Use the extracted text in `_assistant/text/…md`; open the original only for diagrams, formulas, tables,
   or *gescannt* files. Check `notes/<Kurs>/Klausuranalyse.md` (if present) and the course's Prüfungsthemen to know what's exam-relevant.
3. **Schreiben** → `_assistant/notes/<Kurs>/Lernzettel_<Thema oder Foliensatz>.md`, in the course's language, lecture terminology:
   - Kernaussagen in short bullets, definitions verbatim-precise (lecturers grade definitions strictly)
   - Formeln/Algorithmen/Code patterns with one tiny worked example each
   - Tables for comparisons (X vs. Y), small ASCII/mermaid diagrams where a process or structure matters
   - Every enumeration from the slides ("X Schritte", "X Kriterien") complete – they are typical exam questions
   - Mark exam relevance: **⚠ Klausur** for topics seen in past exams (name which), link slides (see AGENTS.md)
   - End with 5–10 self-test questions (answers collapsed below a `<details>` block)
   Aim for 1–2 pages per deck. Compress, don't transcribe.
4. Give the file path and the 2–3 things most likely to be asked.
