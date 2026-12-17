# Slide spec for `build_deck.js`

One JSON file describes the whole deck. A complete worked example is `examples/bergsport.json`
(an English role-play case, 9 slides plus the sources and ai appendix). Copy it and change the content, which is faster than starting empty.

```jsonc
{
  "title": "BergSport website performance review",      // file metadata
  "footer": "BergSport GmbH  ·  Website performance review", // small text on every content slide (optional)
  "lang": "en",                                         // "de" (default) or "en": labels of the sources and ai slides
  "clicks": false,                                      // true: click animations + slide transitions (see below)
  "theme": {
    "name": "BergSport Forest", "headFontFace": "Cambria", "bodyFontFace": "Calibri",
    "colors": { "dk1": "1E261D", "lt1": "FFFFFF", "dk2": "24502A", "lt2": "EEF3E7",
                "accent1": "24502A", "accent2": "8DB35A", "accent3": "E0762B", "accent4": "5B7C99",
                "accent5": "C9A227", "accent6": "8A8F87", "hlink": "24502A", "folHlink": "5B7C99" }
  },
  "slides": [ ... ]
}
```

**What the colours do:**
- `dk2` is the background of the dark slides and the colour of the titles.
- `lt2` tints the cards.
- `accent3` is the highlight: big numbers, the number circles, "Below target" in tables.
- `accent1`–`accent6` are the chart series colours, in that order.
- `dk1` is body text, `lt1` the page background (keep it `FFFFFF`).

Every slide may have `"section"` (a section name in PowerPoint), `"notes"` (speaker notes, plain text) and
`"duration"` ("1.5 min", shown in the notes header of a deck with clicks).

In a deck with `"clicks": true` the notes of every slide start with "Folie 3 von 11 – title | ca. 1.5 min" and
one line per click ("[Klick 1] Has the website been successful?", a chart that builds lists its categories), then
the notes text. Without clicks the notes are the text alone.

## Slide types

| type | fields | use for |
|---|---|---|
| `title` | `title`, `subtitle` | opening slide (dark) |
| `closing` | `title`, `subtitle` | Q&A / thank-you (dark) |
| `points` | `title`, `cards: [{head, text}]` (2–3), optional `side: {head, bullets: []}` | purpose, the questions to answer, situation |
| `chart` | `title`, `chart` (below), optional `stats: [{value, label, muted?}]` (max 2), optional `note` | one slide per graph, with its 2 key numbers |
| `table` | `title`, `columns`, `rows`, optional `statusColumn` (index), `stats`, `note`, `colW` | KPI scorecard: current vs. target |
| `stats` | `title`, `stats` (2–4), optional `box: [{text, bold?, italic?}]` | investment / ROI / summary in big numbers |
| `steps` | `title`, `items: [{head, text}]` (2–4) | recommendations, next steps |
| `code` | `title`, `code` (string, `\n` line breaks, ≤ ~20 lines), optional `fontSize` (default 14), optional `side: {head, bullets}` | a short code excerpt (Consolas) with explanation |
| `tours` | `title`, `panels` (1–2), optional `caption` | graphs/routes drawn as native shapes (e.g. TSP tours, before/after) |
| `image` | `title`, `image` (png/jpg/svg, path relative to spec.json), `caption`, `source`, optional `side: {head, bullets}` | an original figure from the material, or a diagram drawn as SVG |
| `sources` | `entries: ["APA string", ...]`, optional `title` (default "Quellen"/"References") | reference list after the closing slide |
| `ai` | `tool`, optional `model`, `period`, `use: []`, optional `reviewedBy`, `prompts: [{purpose?, prompt}]` (0–6), optional `title` | AI documentation, last slide |

**`image`**
- The picture keeps its aspect ratio and is centred; under it the script writes "Abb. N: caption" (numbered through
  the deck) and "Quelle: source" ("Fig."/"Source" in English). `source` is required: "Eigene Darstellung" for a
  diagram you drew, otherwise the short source; the full reference also goes into the `sources` slide.
- SVG: crop the viewBox tightly around the drawing (empty margins push the caption away), use the theme's hex
  colours and its body font. The script adds a real PNG fallback through Edge, so the slide also shows in Google
  Slides and older PowerPoint.

**Source lines under pictures and charts** (`source` on `image` and `chart`): the short citation, and the full
entry goes into the `sources` slide.
- Someone else's work: `Martin (2017)`, with a page `Martin (2017, S. 42)`, three or more authors `Müller et al. (2024)`.
- Drawn yourself: `Eigene Darstellung`; after a model: `Eigene Darstellung in Anlehnung an Martin (2017)`.
- Data: own data `Eigene Erhebung (2026)`; someone else's `Daten: Statistik Austria (2025)`. A worksheet or case is a
  source too: `Fallstudie <Name> (2026), S. 3`.
- With a `source`, the chart title moves out of the chart into the caption, numbered together with the pictures.

**`sources`**
- Only sources the deck really uses and that you have opened or that are in the student's material. Never invent an author, a
  year, a page or a DOI; a detail you cannot verify stays out or is asked for.
- One APA 7 string per entry. Put the italic part in asterisks: `"Muster, A. (2024). *Titel des Buchs*. Verlag."`
- Patterns: book `Nachname, V. (Jahr). *Titel: Untertitel* (2. Aufl.). Verlag.` · article
  `Nachname, V., & Nachname, V. (Jahr). Titel. *Zeitschrift, 12*(3), 45–60. https://doi.org/…` · web page
  `Organisation. (Jahr, 3. Mai). *Titel der Seite*. Seitenname. URL` · no year `(o. J.)` · no author: the title
  first · two works of one author in one year: `2017a`, `2017b`, the same on the slide.
- The script sorts the entries alphabetically and sets a hanging indent. More than 7 entries continue on a second
  slide, titled "(1/2)", "(2/2)".

**`ai`**
- `prompts` are the student's own words, quoted verbatim. Never invent or polish a prompt.
- `reviewedBy` only when the student said they have checked the content. Without it the slide says "Kontrolle: noch offen" /
  "Review: not yet done", because at build time nobody has checked anything yet.

**Clicks and transitions** (`"clicks": true` at the top, or per slide)
- `points`, `steps` and `stats` then show one card per click (fade, 0.4 s). A `stats` box comes after the last number.
- Every slide gets a transition: push at the first slide of a new `section`, fade otherwise.
- `"clicks": false` on a single slide switches its clicks off. Titles, tables and code are always visible at once.
- A chart is visible at once too, unless it has `"build": true`: then axes and stat cards show first and each
  category (bar or line point) fades in on its own click. Only for `bar`, `hbar` and `line`; the script ignores it
  elsewhere with a warning.

**`tours` panel:** `{ head, points: {id: [x, y]}, tour: [id, ...] (closed automatically), marked: [[a, b, "new"|"removed"]],
labels: true (letters/IDs in the nodes, small graphs only), thin: true (many nodes), markStart: true, caption }`.
y points up. Marked "new" edges of the tour are drawn thick in `accent3`; "removed" edges are drawn dashed in `accent3`.

**Table rows**
- A row is either a plain array of cells or `{ "cells": [...], "ok": true|false, "highlight": true }`.
- With `statusColumn` set, that column is coloured green when `ok` is true and orange when it is false.
- `highlight` puts the first two cells in bold. Use it for the KPIs you talk about.

**`stat`**
- `value` is the big number, kept short: "+167%", "≈ €87k", "4.5%".
- `label` is one line of explanation.
- `muted: true` shows the number in the title colour instead of the highlight colour. Use it for the second, contrasting number.

## `chart`

```jsonc
{ "kind": "bar" | "hbar" | "line" | "doughnut" | "pie" | "scatter",
  "title": "Monthly unique visitors (Jan–May approx.)",
  "labels": ["Jan", "Feb"],                                    // categories (not for scatter)
  "series": [{ "name": "Visitors", "values": [12000, 15000] }],  // one or more; more than one shows a legend
  "x": [1.0, 1.2],                                              // scatter only: x values; series[i].values are the y values
  "xTitle": "Loading time (seconds)", "yTitle": "Conversion rate (%)",
  "format": "#,##0",                                            // number format for bar/line labels and axis
  "yMin": 0, "yMax": 5, "xMin": 0.5, "xMax": 4,                 // optional axis ranges
  "showValues": true, "showPercent": true,
  "build": true,                                               // with clicks on: one click per category (bar, hbar, line)
  "source": "Statistik Austria (2025)" }                       // optional: caption "Abb. N: title" + "Quelle: …" under the chart
```

**Choosing the chart kind:**
- Development over time → `line`, or `bar` for few periods.
- Comparing groups or periods → `bar` (`hbar` for long labels).
- Parts of a whole → `doughnut`.
- Relationship between two measures → `scatter`.

## Limits that keep slides readable
`build_deck.js` checks these before it builds and stops with a list of every breach. Shorten the text in
`spec.json` (detail goes into the notes) and rebuild; never raise a limit to get a deck through.
- Titles: 50 characters on content slides (one line at 34 pt), 70 on the title and closing slide. The title is the
  slide's message ("Traffic grew every month"), not its topic ("Traffic").
- Stat value 8 characters, stat label 60.
- `points`: 2–3 cards; card head 45 characters with a `side` list, 80 without; card text 110.
- `steps`: 2–4 items; head 40 characters, text 120 (90 with four items).
- `stats` slide: 2–4 numbers; `chart` and `table`: at most 2 stat cards.
- `note` 90 characters, picture and chart captions 90, code 20 lines, `ai` prompts 6.
- Tables: up to 8 rows at full size, more shrink to 13 pt, more than 10 stop the build: split into two slides.
