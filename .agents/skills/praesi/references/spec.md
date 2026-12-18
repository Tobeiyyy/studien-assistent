# Slide spec for `build_deck.js`

One JSON file describes the whole deck. A complete worked example is `examples/bergsport.json`
(an English role-play case, 9 slides). Copy it and change the content, which is faster than starting empty.

```jsonc
{
  "title": "BergSport website performance review",      // file metadata
  "footer": "BergSport GmbH  ·  Website performance review", // small text on every content slide (optional)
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

Every slide may have `"section"` (a section name in PowerPoint) and `"notes"` (speaker notes, plain text).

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
| `tours` | `title`, `panels` (1–2), optional `caption`, `side: {head, bullets, stat?}` (with one panel) | graphs/routes drawn as native shapes (e.g. TSP tours, before/after) 
| `flow` | `title`, `panels: [{head, visual, text}]` (2–4), optional `numbered: false`, `arrows: false` | a process or algorithm as a picture story: cards with arrows, a small drawing in each |

**`tours` panel:** `{ head, points: {id: [x, y]}, tour: [id, ...] (closed automatically), marked: [[a, b, "new"|"removed"]],
labels: true (letters/IDs in the nodes, small graphs only), thin: true (many nodes), markStart: true, caption }`.
y points up. Marked "new" edges of the tour are drawn thick in `accent3`; "removed" edges are drawn dashed in `accent3`.
Instead of `tour` a panel may have `edges: [[a, b], ...]` (open lines) or neither (dots only); `start: id` marks any node
orange, `startLabel: true` writes its ID next to it.
With one panel and `side`, the drawing sits on a card on the left and the bullets on the right; `side.stat`
(`{value, label}`) adds a big-number card under them.

**Drawings** (`tours`, `flow`, title `graph`) are native PowerPoint shapes: the student can move, recolour or delete
every line and dot. Draw only real data or a small example you have actually calculated (check that the numbers on
the drawing are right), never a made-up "illustrative" graph.
- `title` and `closing` may have `graph` (same fields as a panel): the deck's own data as light line art at the right;
  the title then wraps at 8.4 in, so keep it to two short lines.
- `flow` panel `visual` is one of: `{graph: {…panel fields…, dot?}, label?}` (drawn on white; `label` small at the
  bottom right, e.g. "Länge 8,79"), `{value: "42", size?, muted?, label?}` (big number), `{icon: "dice", label?}`
  (a die, for "random"). `text` under it: one or two short sentences.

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
  "showValues": true, "showPercent": true }
```

**Choosing the chart kind:**
- Development over time → `line`, or `bar` for few periods.
- Comparing groups or periods → `bar` (`hbar` for long labels).
- Parts of a whole → `doughnut`.
- Relationship between two measures → `scatter`.

## Limits that keep slides readable
- Titles: up to about 45 characters, so they fit on one line at 34 pt. The title is the slide's message ("Traffic grew every month"), not its topic ("Traffic").
- Stat labels: up to about 55 characters.
- `steps` text: up to about 110 characters per card.
- `note`: up to about 80 characters.
- Tables: up to 8 rows at full size. More rows shrink to 13 pt; past 10 rows, split into two slides.
