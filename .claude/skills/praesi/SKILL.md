---
name: praesi
description: Build a consulting-style PowerPoint (.pptx) from a course case, worksheet or data set – native editable charts, stat cards, KPI scorecard, recommendations, speaker notes – for any course in this study folder. Use whenever the student asks for a presentation, slides, a deck or a pptx about a worksheet, case study, role play ("ich bin Student 1", "make me a pptx", "mach mir eine Präsentation zu …", "Folien für das Referat"), or wants to present data/graphs from course material, even if they do not say "PowerPoint". Not for reading or summarising an existing lecture deck (that is /lernzettel).
argument-hint: <worksheet/file | topic> [Student N / role]
---

# /praesi – case worksheet → presentation deck

The goal is a deck the student can present in class right away: one message per slide, the numbers they need to say
out loud, real PowerPoint charts they can still edit, and speaker notes that use the course's own phrases.
The reference result is `examples/bergsport.json` (an English role-play case: 9 slides plus sources and AI slide).

`<skill>` below is this skill's folder: `.claude/skills/praesi` in Claude Code, `.agents/skills/praesi` in
ChatGPT/Codex. Commands are run from the study folder.

## 0. Tools on this PC (once per machine)

- **Node.js:** `node --version`. Missing → say in one line that presentations need Node.js (free, about 2 minutes)
  and ask before installing: `winget install -e --id OpenJS.NodeJS.LTS`. Afterwards a new session may be needed so
  `node` is found.
- **pptxgenjs:** the build script tells you when it is missing. Install it once into a cache outside the study folder
  (so `node_modules` never lands in a synced Drive/OneDrive folder):
  `npm install --prefix "$LOCALAPPDATA/StudyAssistant/praesi-node" pptxgenjs@3.12.0`
- **PowerPoint** (desktop Office) is used to check the slides in step 5. Without it the deck is still built – say so
  and ask the student to open it once and look through it.
- **Microsoft Edge** is only needed for SVG pictures (it makes the PNG fallback); it is part of Windows.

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
8. appendix, after the closing slide: `sources` (APA) when the material names sources, and always an `ai` slide
   (tool, period, use, the student's own prompts quoted verbatim). Set `reviewedBy` only once they say they checked
   the content.

Slide titles state the message ("Slower pages, fewer purchases"), not the topic ("Scatter plot").
Calculate what the worksheet asks for (growth %, shares, ROI, totals) and check the arithmetic once more.
A worked number on a slide beats an adjective.

Pictures only where the picture is the point, never as decoration: an `image` slide for an original figure from the
material that cannot be rebuilt as a chart (a model, a screenshot, a photo the case is about), or for a diagram you
draw as SVG when a flow or structure explains better than cards (process, architecture, before/after). A chart with
numbers is always rebuilt as a native `chart`. A drawn SVG counts as AI output: list it under `use` on the `ai` slide.
Pictures from the internet only with a clear licence, and never download photos of real people.
A chart or picture whose content comes from a source gets `source` (formats in `references/spec.md`), and the full
entry goes on the `sources` slide. Never invent a source detail you have not seen.

## 4. Write the spec and build

- Write `<scratch>/deck/spec.json` following `<skill>/references/spec.md`. Copying `<skill>/examples/bergsport.json`
  and replacing the content is the fastest route.
- Set `"lang"` to the deck's language. Set `"clicks": true` when the student will present it themselves with a
  clicker ("Referat", "vortragen", "Klicker"); a deck only handed in stays without clicks.
- With clicks on, decide per chart: `"build": true` when they tell the numbers one after another (a time series with
  a turning point, a before/after); not for a chart with one message, and never on doughnut, pie or scatter.
- Pick a palette that fits the topic, not default blue: outdoor → forest/orange, finance → navy/gold,
  health → teal. `dk2` is the dark background and the titles, `accent3` the highlight.
- Build: `node <skill>/scripts/build_deck.js "<scratch>/deck/spec.json" "<scratch>/deck/deck.pptx"`
  If it stops with a list of texts that are too long, shorten them in the spec (move detail into the notes) and rebuild.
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
No PowerPoint on this PC → skip this step and say so in the hand-over.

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
  - with clicks on: which slides build up by click, so they know where to click
  - that the AI slide says "Kontrolle: noch offen" until they tell you they have checked the content

## Changing an existing deck

Edit its `.spec.json`, rebuild, re-render the changed slides, and overwrite the deck in `_assistant/notes/`.
Don't hand-edit the .pptx XML.
