---
name: praesi
description: Build a consulting-style PowerPoint (.pptx) from a course case, worksheet or data set – native editable charts, stat cards, KPI scorecard, recommendations, speaker notes – for any course in this study folder. Use whenever the student asks for a presentation, slides, a deck or a pptx about a worksheet, case study, role play ("ich bin Student 1", "make me a pptx", "mach mir eine Präsentation zu …", "Folien für das Referat"), or wants to present data/graphs from course material, even if they do not say "PowerPoint". Not for reading or summarising an existing lecture deck (that is /lernzettel).
argument-hint: <worksheet/file | topic> [Student N / role]
---

# /praesi – case worksheet → presentation deck

The goal is a deck the student can present in class right away: one message per slide, the numbers they need to say
out loud, real PowerPoint charts they can still edit, and speaker notes that use the course's own phrases.
The reference result is `examples/bergsport.json` (an English role-play case: 9 slides).

`<skill>` below is this skill's folder: `.claude/skills/praesi` in Claude Code, `.agents/skills/praesi` in
ChatGPT/Codex. Commands are run from the study folder. On a Mac `python` is `python3`.

## 0. Tools on this PC (once per machine)

- **Node.js:** `node --version`. Missing → say in one line that presentations need Node.js (free, about 2 minutes)
  and ask before installing: `winget install -e --id OpenJS.NodeJS.LTS` (Mac: the student installs it from https://nodejs.org). Afterwards a new session may be needed so
  `node` is found.
- **pptxgenjs:** the build script tells you when it is missing. Install it once into a cache outside the study folder
  (so `node_modules` never lands in a synced Drive/OneDrive folder):
  `npm install --prefix "$env:LOCALAPPDATA\StudyAssistant\praesi-node" pptxgenjs@3.12.0` in PowerShell
  (Git Bash: `$LOCALAPPDATA/…`; Mac: `~/Library/Application Support/StudyAssistant/praesi-node`)
- **PowerPoint** (desktop Office on Windows) is used to check the slides in step 5. Without it, and always on a Mac, the deck is still built – say so
  and ask the student to open it once and look through it.

## 1. Find the source and the student's role

- Find the file. Use the path they name or grep `_assistant/text/` for the worksheet. If it says "Student 1/2" or
  scenario A/B, use their part only (they say which, or ask in one line).
- Read the text from `_assistant/text/<path>.md`. Then pull the images out, because charts in worksheets are usually pictures:
  `python <skill>/scripts/extract_images.py "<file>" "<scratch>/img"`. Look at every image.
  `<scratch>` is a temporary folder outside the study folder (your scratchpad, or `$env:TEMP\praesi`).
- **Values read off a picture are estimates.** Round them sensibly and label the chart "(approx.)" in its title. Only
  numbers printed in a table count as exact. Mixing the two up silently is the one mistake that hurts them in class.
- Collect the lecture's **useful phrases** for this lesson (e.g. "This graph illustrates…", "There appears to be a
  … correlation"). They go into the speaker notes, because the lecturer listens for them.
- Language: the course's language (an English course → English; most other courses → German, with the lecture's terms).

## 2. Graded or in-class?

Check `_assistant/lernstand/<Kurs>.md` (top) and `Moodle-Infos.md` for an AI rule (e.g. "KI nur für Rechtschreibung
und Grammatik" for submissions). If the deck is itself **a graded submission** under such a rule, say so in one line,
naming the rule, and ask whether they want the full deck or only structure + data. **Their answer decides**: if they
say build it, build it without further warnings. In-class practice decks (role plays, worksheets) are built right away.

## 3. Storyline first (in your head, not as a message)

Typical flow for a case, adapted to the material (6–9 slides, about 1.5 min each for a 3–5 min talk):

1. `title`: the question the deck answers ("Was the €120,000 worth it?")
2. `points`: purpose / the questions management asked / the situation
3. one `chart` slide per graph: the chart plus its 2 key numbers as stat cards plus a one-line takeaway (often the caveat)
4. `table`: KPI scorecard current vs. target, with status
5. `stats`: investment, ROI or overall result in big numbers, and what data is still missing
6. `steps`: 2–4 recommendations
7. `closing`: "Questions?" plus a one-line summary

When the talk explains a procedure (an algorithm, a process, how a number comes about), draw it instead of listing
it: a `flow` slide (2–4 cards with arrows, a small drawing in each) or `tours` with a side list. Draw from the case's
real data or from a tiny example you calculate yourself, and check it, so every number on the drawing is true. The
title slide may carry the deck's own data as line art (`graph`). No clip art, no decoration without content.

Slide titles state the message ("Slower pages, fewer purchases"), not the topic ("Scatter plot").
Calculate what the worksheet asks for (growth %, shares, ROI, totals) and check the arithmetic once more.
A worked number on a slide beats an adjective.

## 4. Write the spec and build

- Write `<scratch>/deck/spec.json` following `<skill>/references/spec.md`. Copying `<skill>/examples/bergsport.json`
  and replacing the content is the fastest route.
- Pick a palette that fits the topic, not default blue: outdoor → forest/orange, finance → navy/gold,
  health → teal. `dk2` is the dark background and the titles, `accent3` the highlight.
- Build: `node <skill>/scripts/build_deck.js "<scratch>/deck/spec.json" "<scratch>/deck/deck.pptx"`
  If it says pptxgenjs is missing, install it (step 0) and build again.

## 5. Look at every slide

```
powershell -NoProfile -ExecutionPolicy Bypass -File <skill>/scripts/render.ps1 -Deck "<scratch>/deck/deck.pptx" -Out "<scratch>/deck/png"
```

PowerPoint itself renders (LibreOffice is not needed). If PowerPoint fails to open the file, the deck is broken: fix
the spec and rebuild. Then read every PNG with fresh eyes and check for:
- text that overflows or wraps badly: shorten it, don't shrink it
- large empty areas or crowded cards
- a number split from its unit
- chart labels that are unreadable

Fix in the spec, rebuild, and re-render only the slides you changed (`-Slides "3,5"`, quoted).
(PowerPoint shows chart axis numbers in the Windows locale, e.g. "32 000" or "4,5". That is fine, so leave it.)
No PowerPoint on this PC, or a Mac → skip this step and say so in the hand-over.

## 6. Save and hand over

- Copy the deck to `_assistant/notes/<Kurs>/<Lesson/Thema> – <Kurzname> Präsentation.pptx`. Keep `spec.json` next to it
  with the same name and `.spec.json`, so it can be changed later. Never write into the course folders.
- Show or send the file to the student (in Claude Code: SendUserFile with `display: attach`) and add one line to
  `_assistant/lernstand/<Kurs>.md` linking it.
- Reply in a few lines:
  - the slide list
  - which numbers are estimates
  - the 2–3 numbers they must be able to say without looking
  - "speaker notes contain the phrases from slide N"

## Changing an existing deck

Edit its `.spec.json`, rebuild, re-render the changed slides, and overwrite the deck in `_assistant/notes/`.
Don't hand-edit the .pptx XML.
