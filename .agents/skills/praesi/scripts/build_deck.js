// Build a structured, editable consulting-style .pptx from a JSON slide spec.
//
//   node build_deck.js spec.json out.pptx
//
// pptxgenjs is loaded from the per-machine cache %LOCALAPPDATA%\StudyAssistant\praesi-node (outside
// the study folder, so node_modules never lands in a synced Drive/OneDrive folder). Install once:
//   npm install --prefix "%LOCALAPPDATA%\StudyAssistant\praesi-node" pptxgenjs@3.12.0
// The spec format is documented in ../references/spec.md.
const fs = require("fs");
const path = require("path");

const CACHE = path.join(process.env.LOCALAPPDATA || path.join(require("os").homedir(), "AppData", "Local"),
  "StudyAssistant", "praesi-node", "node_modules");
function load(mod) {
  try { return require(require.resolve(mod, { paths: [CACHE, __dirname] })); }
  catch (e) {
    console.error(`Cannot load ${mod}. Install once:\n  npm install --prefix "${path.dirname(CACHE)}" pptxgenjs@3.12.0`);
    process.exit(3);
  }
}
const pptxgen = load("pptxgenjs");
const JSZip = require(require.resolve("jszip", { paths: [require.resolve("pptxgenjs", { paths: [CACHE, __dirname] })] }));

const [specPath, OUT] = process.argv.slice(2);
if (!specPath || !OUT) { console.error("usage: node build_deck.js spec.json out.pptx"); process.exit(2); }
const spec = JSON.parse(fs.readFileSync(specPath, "utf8"));

// ---------- theme
const SLOTS = ["dk1", "lt1", "dk2", "lt2", "accent1", "accent2", "accent3", "accent4", "accent5", "accent6", "hlink", "folHlink"];
const THEME = Object.assign({ name: "Deck", headFontFace: "Cambria", bodyFontFace: "Calibri" }, spec.theme || {});
const H = THEME.colors;
for (const k of SLOTS) if (!/^[0-9A-Fa-f]{6}$/.test(String(H && H[k]))) {
  console.error(`theme.colors.${k} must be six hex digits without "#" (got ${JSON.stringify(H && H[k])})`); process.exit(2);
}
const GRID = spec.gridColor || "DDE3D6";

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.333 x 7.5 in
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = spec.title || "Presentation";
if (spec.author) pres.author = spec.author;
const C = pres.SchemeColor;

// ---------- layouts
pres.defineSlideMaster({
  title: "DARK",
  background: { color: H.dk2 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.8, y: 2.0, w: 11.7, h: 1.9, fontSize: 44, bold: true,
      color: C.background1, valign: "bottom", align: "left", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.8, y: 4.15, w: 11.7, h: 1.6, fontSize: 20,
      color: C.background2, valign: "top", align: "left", margin: 0 }, text: "" } },
  ],
});
pres.defineSlideMaster({
  title: "CONTENT",
  background: { color: H.lt1 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.35, w: 12.1, h: 0.95, fontSize: 34, bold: true,
      color: C.text2, valign: "middle", margin: 0 }, text: "" } },
    ...(spec.footer ? [{ text: { text: spec.footer, options: { x: 0.6, y: 6.95, w: 9, h: 0.35, fontSize: 10, color: C.accent6, margin: 0 } } }] : []),
  ],
  slideNumber: { x: 12.2, y: 6.95, w: 0.5, h: 0.35, fontSize: 10, color: H.accent6, align: "right" },
});

// ---------- helpers
const tb = (o) => Object.assign({ margin: 0, isTextBox: true, valign: "top" }, o);
function card(s, x, y, w, h, name) {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.12, fill: { color: C.background2 },
    line: { color: C.background2 }, objectName: name });
}
function stat(s, x, y, w, st, name) {
  card(s, x, y, w, 1.75, name + " card");
  s.addText(st.value, tb({ x: x + 0.3, y: y + 0.2, w: w - 0.6, h: 0.85, fontSize: 40, bold: true, fontFace: THEME.headFontFace,
    color: st.muted ? C.text2 : C.accent3, valign: "middle", objectName: name + " value" }));
  s.addText(st.label, tb({ x: x + 0.3, y: y + 1.05, w: w - 0.6, h: 0.6, fontSize: 14, color: C.text1, objectName: name + " label" }));
}
function statColumn(s, stats, note, x, w) {
  (stats || []).slice(0, 2).forEach((st, i) => stat(s, x, 1.6 + i * 2.0, w, st, "stat " + (i + 1)));
  if (note) s.addText(note, tb({ x, y: 5.6, w, h: 0.9, fontSize: 15, italic: true, color: C.text2, objectName: "takeaway" }));
}
function numCircle(s, x, y, n, name = "number " + n) {
  s.addShape(pres.shapes.OVAL, { x, y, w: 0.6, h: 0.6, fill: { color: C.accent3 }, line: { color: C.accent3 }, objectName: name });
  s.addText(String(n), tb({ x, y, w: 0.6, h: 0.6, fontSize: 20, bold: true, color: C.background1, align: "center", valign: "middle",
    objectName: name + " text" }));
}

// ---------- labels of the appendix slides (spec.lang: "de" default, or "en")
const LABELS = {
  de: { sources: "Quellen", ai: "KI-Dokumentation", tool: "Werkzeug", period: "Zeitraum", use: "Einsatz",
        controlBy: "Kontrolle durch", controlOpen: "Kontrolle: noch offen", prompts: "Wichtigste Prompts", q: ["„", "“"] },
  en: { sources: "References", ai: "AI use", tool: "Tool", period: "Period", use: "Used for",
        controlBy: "Reviewed by", controlOpen: "Review: not yet done", prompts: "Key prompts", q: ["“", "”"] },
};
const L = LABELS[spec.lang || "de"];
if (!L) { console.error(`lang must be "de" or "en" (got ${JSON.stringify(spec.lang)})`); process.exit(2); }
// "*Title*" in an APA entry becomes italic
const apaRuns = (entry) => String(entry).split(/\*([^*]+)\*/).map((t, i) => ({ text: t, options: { italic: i % 2 === 1 } })).filter((r) => r.text);
const SOURCES_PER_SLIDE = 7;
Object.assign(LABELS.de, { fig: "Abb.", source: "Quelle", slide: "Folie", of: "von", click: "Klick", approx: "ca.", summary: "Zusammenfassung" });
Object.assign(LABELS.en, { fig: "Fig.", source: "Source", slide: "Slide", of: "of", click: "Click", approx: "approx.", summary: "Summary" });

// ---------- images: natural size (to keep the aspect ratio) and a real PNG fallback for SVG
const SPEC_DIR = path.dirname(path.resolve(specPath));
function imgSize(file) {
  const b = fs.readFileSync(file), ext = path.extname(file).toLowerCase();
  if (ext === ".png") return { w: b.readUInt32BE(16), h: b.readUInt32BE(20) };
  if (ext === ".jpg" || ext === ".jpeg") {
    for (let i = 2; i < b.length - 9;) {
      if (b[i] !== 0xff) { i++; continue; }
      const m = b[i + 1];
      if (m >= 0xc0 && m <= 0xcf && m !== 0xc4 && m !== 0xc8 && m !== 0xcc) return { w: b.readUInt16BE(i + 7), h: b.readUInt16BE(i + 5) };
      i += 2 + b.readUInt16BE(i + 2);
    }
  }
  if (ext === ".svg") {
    const s = b.toString("utf8"), vb = s.match(/viewBox="\s*[-\d.]+[\s,]+[-\d.]+[\s,]+([\d.]+)[\s,]+([\d.]+)/);
    const w = s.match(/<svg[^>]*\swidth="([\d.]+)/), h = s.match(/<svg[^>]*\sheight="([\d.]+)/);
    if (vb) return { w: +vb[1], h: +vb[2] };
    if (w && h) return { w: +w[1], h: +h[1] };
  }
  console.error(`${file}: cannot read the image size (use png, jpg or an svg with a viewBox)`); process.exit(2);
}
const EDGE = ["ProgramFiles(x86)", "ProgramFiles"].map((v) => process.env[v] && path.join(process.env[v], "Microsoft", "Edge", "Application", "msedge.exe"))
  .find((f) => f && fs.existsSync(f));
function svgToPng(svg, size) { // PowerPoint 2019+ draws the SVG; older viewers and Google Slides show this PNG
  if (!EDGE) return null;
  const out = path.join(require("os").tmpdir(), "praesi-" + process.pid + "-" + path.basename(svg, ".svg") + ".png");
  try {
    require("child_process").execFileSync(EDGE, ["--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=2",
      `--window-size=${Math.round(size.w)},${Math.round(size.h)}`, "--default-background-color=00000000", "--screenshot=" + out,
      "file:///" + svg.replace(/\\/g, "/")], { stdio: "ignore", timeout: 60000 });
    const png = fs.readFileSync(out); fs.unlinkSync(out); return png;
  } catch (e) { return null; }
}
const svgFallbacks = []; // { slide: n, svg: path, size }
let figNo = 0;

// ---------- clicks and transitions, applied to the XML after writing (pptxgenjs writes neither)
// A slide with clicks: shapes named "b<n>_…" appear together on the n-th click (fade, 0.4 s).
const slidePlan = []; // per written slide: { transition: "push" | "fade" | null }
const CLICK_TYPES = ["points", "steps", "stats"];
const axisFont = { catAxisLabelColor: H.dk1, valAxisLabelColor: H.dk1, catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt",
  catAxisLabelFontSize: 12, valAxisLabelFontSize: 12, dataLabelFontFace: "+mn-lt", dataLabelFontSize: 12, titleFontFace: "+mn-lt",
  legendFontFace: "+mn-lt", legendFontSize: 13, legendColor: H.dk1, titleFontSize: 14, titleColor: H.dk1 };
const palette = [H.accent1, H.accent2, H.accent3, H.accent4, H.accent5, H.accent6];

function addChart(s, ch, x, y, w, h, clicks = false) {
  const kind = (ch.kind || "bar").toLowerCase();
  // "build": true + clicks on → one click per category (bar/hbar/line only; a pie or scatter has no story in its order)
  const build = clicks && ch.build === true && ["bar", "column", "hbar", "line"].includes(kind);
  if (ch.build && !build && clicks) console.warn(`warning: "build" ignored on the ${kind} chart "${ch.title || ""}" (only bar, hbar, line)`);
  const name = (build ? `cb_${(ch.labels || []).length}_` : "") + (ch.title || kind) + " chart";
  // "source" → the title moves out of the chart into a numbered caption under it ("Abb. N: title" + "Quelle: …"),
  // numbered together with the pictures
  if (ch.source) {
    h -= 0.7; figNo++;
    s.addText([{ text: `${L.fig} ${figNo}: `, options: { bold: true } }, { text: ch.title || "", options: { breakLine: true } },
               { text: `${L.source}: ${ch.source}`, options: { fontSize: 11, color: C.accent6 } }],
      tb({ x, y: y + h + 0.08, w, h: 0.62, fontSize: 13, color: C.text1, objectName: "caption" }));
  }
  const base = Object.assign({ x, y, w, h, showTitle: !!ch.title && !ch.source, title: ch.title || "", objectName: name }, axisFont);
  const grid = { valGridLine: { color: GRID, size: 0.75 }, catGridLine: { style: "none" } };
  const axisTitles = {};
  if (ch.yTitle) Object.assign(axisTitles, { showValAxisTitle: true, valAxisTitle: ch.yTitle, valAxisTitleFontSize: 12, valAxisTitleColor: H.dk1, valAxisTitleFontFace: "+mn-lt" });
  if (ch.xTitle) Object.assign(axisTitles, { showCatAxisTitle: true, catAxisTitle: ch.xTitle, catAxisTitleFontSize: 12, catAxisTitleColor: H.dk1, catAxisTitleFontFace: "+mn-lt" });
  const range = {};
  if (ch.yMin !== undefined) range.valAxisMinVal = ch.yMin;
  if (ch.yMax !== undefined) range.valAxisMaxVal = ch.yMax;
  if (ch.xMin !== undefined) range.catAxisMinVal = ch.xMin;
  if (ch.xMax !== undefined) range.catAxisMaxVal = ch.xMax;
  const multi = (ch.series || []).length > 1;
  if (kind === "bar" || kind === "column" || kind === "hbar" || kind === "line") {
    const data = ch.series.map((sr) => ({ name: sr.name, labels: ch.labels, values: sr.values }));
    const isLine = kind === "line";
    s.addChart(isLine ? pres.charts.LINE : pres.charts.BAR, data, Object.assign(base, grid, axisTitles, range, {
      barDir: kind === "hbar" ? "bar" : "col", barGapWidthPct: 60,
      chartColors: multi ? palette.slice(0, data.length) : [isLine ? H.accent3 : H.accent1],
      showValue: ch.showValues !== false, dataLabelPosition: isLine ? "t" : "outEnd", dataLabelColor: H.dk1,
      dataLabelFormatCode: ch.format || "#,##0", valAxisLabelFormatCode: ch.format || "#,##0",
      lineSize: 3, lineDataSymbol: "circle", lineDataSymbolSize: 8, showLegend: multi, legendPos: "b",
    }));
  } else if (kind === "doughnut" || kind === "pie") {
    const sr = ch.series[0];
    s.addChart(kind === "pie" ? pres.charts.PIE : pres.charts.DOUGHNUT, [{ name: sr.name, labels: ch.labels, values: sr.values }],
      Object.assign(base, { holeSize: 55, chartColors: palette.slice(0, ch.labels.length), showPercent: ch.showPercent !== false,
        showValue: false, showLegend: true, legendPos: "r", dataLabelColor: "FFFFFF" }));
  } else if (kind === "scatter") {
    const data = [{ name: ch.xTitle || "x", values: ch.x }].concat(ch.series.map((sr) => ({ name: sr.name, values: sr.values })));
    s.addChart(pres.charts.SCATTER, data, Object.assign(base, grid, axisTitles, range, { lineSize: 0, lineDataSymbol: "circle",
      lineDataSymbolSize: 11, chartColors: multi ? palette : [H.accent3], showLegend: multi, legendPos: "b" }));
  } else { console.error("unknown chart kind: " + kind); process.exit(2); }
  return build;
}

// ---------- text limits, checked before anything is built (see references/spec.md "Limits"). Too long → shorten the
// text in spec.json and rebuild; never raise a limit or remove the check to get a deck through.
const LIMITS = { title: 50, titleDark: 70, statValue: 8, statLabel: 60, note: 90, stepHead: 40, stepText: 120, stepText4: 90,
  cardHead: 45, cardHeadWide: 80, cardText: 110, caption: 90, tableRows: 10, codeLines: 20, prompts: 6 };
{
  const errs = [], len = (t) => [...String(t || "")].length;
  const max = (where, what, t, n) => { if (len(t) > n) errs.push(`${where}: ${what} has ${len(t)} characters (max ${n}): "${t}"`); };
  const count = (where, what, arr, lo, hi) => { const n = (arr || []).length; if (n < lo || n > hi) errs.push(`${where}: ${n} ${what} (allowed ${lo}–${hi})`); };
  spec.slides.forEach((sl, i) => {
    const at = `slide ${i + 1} (${sl.type})`, dark = sl.type === "title" || sl.type === "closing";
    max(at, "title", sl.title, dark ? LIMITS.titleDark : LIMITS.title);
    for (const st of sl.stats || []) { max(at, "stat value", st.value, LIMITS.statValue); max(at, "stat label", st.label, LIMITS.statLabel); }
    max(at, "note", sl.note, LIMITS.note);
    if (sl.type === "points") {
      count(at, "cards", sl.cards, 2, 3);
      for (const c of sl.cards || []) { max(at, "card head", c.head, sl.side ? LIMITS.cardHead : LIMITS.cardHeadWide); max(at, "card text", c.text, LIMITS.cardText); }
    }
    if (sl.type === "steps") {
      count(at, "items", sl.items, 2, 4);
      for (const it of sl.items || []) { max(at, "step head", it.head, LIMITS.stepHead); max(at, "step text", it.text, (sl.items.length > 3 ? LIMITS.stepText4 : LIMITS.stepText)); }
    }
    if (sl.type === "stats") count(at, "stats", sl.stats, 2, 4);
    if (sl.type === "chart" || sl.type === "table") count(at, "stats", sl.stats, 0, 2);
    if (sl.type === "table" && (sl.rows || []).length > LIMITS.tableRows) errs.push(`${at}: ${sl.rows.length} table rows (max ${LIMITS.tableRows}) – split into two slides`);
    if (sl.type === "code" && String(sl.code || "").split("\n").length > LIMITS.codeLines) errs.push(`${at}: more than ${LIMITS.codeLines} code lines`);
    if (sl.type === "image") max(at, "caption", sl.caption, LIMITS.caption);
    if (sl.type === "chart" && sl.chart && sl.chart.source) max(at, "chart title (caption)", sl.chart.title, LIMITS.caption);
    if (sl.type === "ai") count(at, "prompts", sl.prompts, 0, LIMITS.prompts);
  });
  if (errs.length) { console.error("Text too long or wrong count – shorten in spec.json and rebuild:\n- " + errs.join("\n- ")); process.exit(1); }
}

// ---------- slides
let currentSection = null;
const notesQueue = []; // one entry per written slide, in order; notes are written after the loop, when the slide count is known
const newSlide = (dark, startsSection) => {
  slidePlan.push({ transition: spec.clicks ? (startsSection ? "push" : "fade") : null });
  return pres.addSlide(Object.assign({ masterName: dark ? "DARK" : "CONTENT" }, currentSection ? { sectionTitle: currentSection } : {}));
};
for (const sl of spec.slides) {
  let startsSection = false;
  if (sl.section && sl.section !== currentSection) { pres.addSection({ title: sl.section }); currentSection = sl.section; startsSection = true; }
  const dark = sl.type === "title" || sl.type === "closing";

  if (sl.type === "sources") { // APA list, sorted, hanging indent; more than SOURCES_PER_SLIDE entries continue on the next slide
    const entries = (sl.entries || []).slice().sort((a, b) => a.replace(/\*/g, "").localeCompare(b.replace(/\*/g, ""), "de"));
    if (!entries.length) { console.error("sources slide without entries"); process.exit(2); }
    const parts = Math.ceil(entries.length / SOURCES_PER_SLIDE);
    for (let k = 0; k < parts; k++) {
      const s = newSlide(false, startsSection && k === 0);
      s.addText((sl.title || L.sources) + (parts > 1 ? ` (${k + 1}/${parts})` : ""), { placeholder: "title" });
      const chunk = entries.slice(k * SOURCES_PER_SLIDE, (k + 1) * SOURCES_PER_SLIDE);
      const runs = [];
      chunk.forEach((e, i) => { const r = apaRuns(e); r[r.length - 1].options.breakLine = i < chunk.length - 1; runs.push(...r); });
      s.addText(runs, tb({ x: 0.6, y: 1.5, w: 12.1, h: 5.2, fontSize: 15, color: C.text1, paraSpaceAfter: 10, objectName: "sources list" }));
      notesQueue.push({ s, title: (sl.title || L.sources) + (parts > 1 ? ` (${k + 1}/${parts})` : ""), notes: sl.notes, clicks: [] });
    }
    continue;
  }

  const s = newSlide(dark, startsSection);
  const clicksOn = (sl.clicks ?? spec.clicks) === true && CLICK_TYPES.includes(sl.type);
  const K = (n, name) => (clicksOn ? `b${n}_${name}` : name); // name of a shape that appears on click n
  s.addText(sl.title || (sl.type === "ai" ? L.ai : ""), { placeholder: "title" });
  let chartBuilds = false;

  switch (sl.type) {
    case "image": { // one picture (png, jpg, svg), aspect ratio kept, numbered caption + source; optional bullets right
      if (!sl.image || !sl.caption || !sl.source) { console.error(`image slide "${sl.title}" needs image, caption and source`); process.exit(2); }
      const file = path.resolve(SPEC_DIR, sl.image);
      if (!fs.existsSync(file)) { console.error("image not found: " + file); process.exit(2); }
      const size = imgSize(file), boxW = sl.side ? 7.6 : 12.1, boxH = 4.55;
      const sc = Math.min(boxW / size.w, boxH / size.h), w = size.w * sc, h = size.h * sc;
      const x = 0.6 + (boxW - w) / 2, y = 1.45 + (boxH - h) / 2 + 0.2; // picture + caption centred as one group
      s.addImage({ path: file, x, y, w, h, objectName: "figure", altText: sl.caption });
      if (path.extname(file).toLowerCase() === ".svg") svgFallbacks.push({ slide: slidePlan.length, svg: file, size });
      figNo++;
      s.addText([{ text: `${L.fig} ${figNo}: `, options: { bold: true } }, { text: sl.caption, options: { breakLine: true } },
                 { text: `${L.source}: ${sl.source}`, options: { fontSize: 11, color: C.accent6 } }],
        tb({ x, y: y + h + 0.1, w: Math.max(w, Math.min(boxW, 6)), h: 0.65, fontSize: 13, color: C.text1, objectName: "caption" }));
      if (sl.side) {
        s.addText(sl.side.head, tb({ x: 8.6, y: 1.6, w: 4.1, h: 0.5, fontSize: 18, bold: true, color: C.text2 }));
        s.addText(sl.side.bullets.map((t, i, a) => ({ text: t, options: { bullet: true, breakLine: i < a.length - 1 } })),
          tb({ x: 8.6, y: 2.2, w: 4.1, h: 4.4, fontSize: 15, color: C.text1, paraSpaceAfter: 8 }));
      }
      break;
    }

    case "ai": { // AI documentation: tool, period, use, who reviewed it, the user's own key prompts
      const facts = [
        [L.tool, [sl.tool, sl.model].filter(Boolean).join(", ")],
        [L.period, sl.period],
        [L.use, (sl.use || []).join(", ")],
      ].filter((f) => f[1]);
      const lines = facts.map(([k, v]) => [{ text: k + ": ", options: { bold: true } }, { text: v }]);
      lines.push(sl.reviewedBy ? [{ text: L.controlBy + ": ", options: { bold: true } }, { text: sl.reviewedBy }]
                               : [{ text: L.controlOpen, options: { bold: true } }]);
      const runs = [];
      lines.forEach((ln, i) => { ln[ln.length - 1].options = Object.assign({}, ln[ln.length - 1].options, { breakLine: i < lines.length - 1 }); runs.push(...ln); });
      card(s, 0.6, 1.5, 12.1, 2.1, "ai facts card");
      s.addText(runs, tb({ x: 0.9, y: 1.65, w: 11.5, h: 1.8, fontSize: 16, color: C.text1, paraSpaceAfter: 4, valign: "middle", objectName: "ai facts" }));
      const prompts = sl.prompts || [];
      if (prompts.length) {
        s.addText(L.prompts, tb({ x: 0.6, y: 3.85, w: 12.1, h: 0.5, fontSize: 18, bold: true, color: C.text2 }));
        const pr = [];
        prompts.forEach((p, i) => {
          if (p.purpose) pr.push({ text: p.purpose + ": ", options: { bold: true } });
          pr.push({ text: L.q[0] + p.prompt + L.q[1], options: { italic: true, breakLine: i < prompts.length - 1 } });
        });
        s.addText(pr, tb({ x: 0.6, y: 4.4, w: 12.1, h: 2.3, fontSize: prompts.length > 4 ? 13 : 15, color: C.text1, paraSpaceAfter: 8, objectName: "ai prompts" }));
      }
      break;
    }

    case "title": case "closing":
      if (sl.subtitle) s.addText(sl.subtitle, { placeholder: "body" });
      break;

    case "points": { // 2-3 numbered cards on the left, optional bullet list on the right
      const cards = sl.cards || [];
      const wLeft = sl.side ? 7.3 : 12.1, hCard = cards.length > 2 ? 1.45 : 1.8, gap = cards.length > 2 ? 0.25 : 0.35;
      cards.forEach((c, i) => {
        const y = 1.6 + i * (hCard + gap);
        const n = i + 1;
        card(s, 0.6, y, wLeft, hCard, K(n, "point " + n));
        numCircle(s, 0.9, y + (hCard - 0.6) / 2, n, K(n, "number " + n));
        s.addText(c.head, tb({ x: 1.75, y: y + 0.2, w: wLeft - 1.45, h: 0.6, fontSize: 22, bold: true, color: C.text2, valign: "middle",
          objectName: K(n, "point " + n + " head") }));
        if (c.text) s.addText(c.text, tb({ x: 1.75, y: y + 0.85, w: wLeft - 1.45, h: hCard - 1.0, fontSize: 15, color: C.text1,
          objectName: K(n, "point " + n + " text") }));
      });
      if (sl.side) {
        s.addText(sl.side.head, tb({ x: 8.5, y: 1.6, w: 4.2, h: 0.5, fontSize: 18, bold: true, color: C.text2 }));
        s.addText(sl.side.bullets.map((t, i, a) => ({ text: t, options: { bullet: true, breakLine: i < a.length - 1 } })),
          tb({ x: 8.5, y: 2.2, w: 4.2, h: 4.2, fontSize: 15, color: C.text1, paraSpaceAfter: 8 }));
      }
      break;
    }

    case "chart": // chart left, up to two stat cards + takeaway right
      chartBuilds = addChart(s, sl.chart, 0.6, 1.45, sl.stats ? 7.6 : 12.1, 5.2, (sl.clicks ?? spec.clicks) === true);
      if (sl.stats) statColumn(s, sl.stats, sl.note, 8.7, 4.0);
      break;

    case "table": { // table left (status column coloured), stat cards right
      const cols = sl.columns, statusIdx = sl.statusColumn ?? -1;
      const head = cols.map((t) => ({ text: t, options: { bold: true, color: H.lt1, fill: { color: H.dk2 }, fontSize: 15 } }));
      const body = sl.rows.map((r, i) => {
        const cells = Array.isArray(r) ? r : r.cells, hot = !Array.isArray(r) && r.highlight;
        const fill = { color: i % 2 ? H.lt1 : H.lt2 };
        return cells.map((t, j) => {
          const st = j === statusIdx ? { bold: true, color: (r.ok ? H.accent1 : H.accent3) } : { color: H.dk1, bold: !!hot && j < 2 };
          return { text: String(t), options: Object.assign({ fill }, st) };
        });
      });
      const w = sl.stats ? 7.9 : 12.1;
      const colW = sl.colW || cols.map((_, j) => (j === 0 ? w * 0.38 : (w * 0.62) / (cols.length - 1)));
      const rowH = Math.min(0.6, 4.9 / (body.length + 1));
      s.addTable([head].concat(body), { x: 0.6, y: 1.5, w, colW, rowH, fontSize: body.length > 8 ? 13 : 15, valign: "middle",
        border: { type: "solid", pt: 0.75, color: GRID }, margin: 0.1, objectName: "table" });
      if (sl.stats) statColumn(s, sl.stats, sl.note, 9.0, 3.7);
      break;
    }

    case "stats": { // 2-4 big numbers in a row + optional summary box
      const n = sl.stats.length, w = (12.1 - (n - 1) * 0.3) / n;
      sl.stats.forEach((st, i) => stat(s, 0.6 + i * (w + 0.3), 1.6, w, st, K(i + 1, "stat " + (i + 1))));
      if (sl.box) { // the summary box comes after the last number
        card(s, 0.6, 3.9, 12.1, 2.5, K(n + 1, "summary"));
        s.addText(sl.box.map((l, i, a) => ({ text: l.text, options: { bold: !!l.bold, italic: !!l.italic, breakLine: i < a.length - 1 } })),
          tb({ x: 0.9, y: 4.1, w: 11.5, h: 2.1, fontSize: 16, color: C.text1, paraSpaceAfter: 8, valign: "middle", objectName: K(n + 1, "summary text") }));
      }
      break;
    }

    case "steps": { // 2-4 numbered cards side by side (recommendations, next steps)
      const n = sl.items.length, w = (12.1 - (n - 1) * 0.3) / n;
      sl.items.forEach((it, i) => {
        const x = 0.6 + i * (w + 0.3);
        const k = i + 1;
        card(s, x, 1.6, w, 4.0, K(k, "step " + k));
        numCircle(s, x + 0.3, 1.9, k, K(k, "number " + k));
        s.addText(it.head, tb({ x: x + 0.3, y: 2.75, w: w - 0.6, h: 1.0, fontSize: 20, bold: true, color: C.text2, objectName: K(k, "step " + k + " head") }));
        s.addText(it.text, tb({ x: x + 0.3, y: 3.85, w: w - 0.6, h: 1.6, fontSize: 15, color: C.text1, objectName: K(k, "step " + k + " text") }));
      });
      break;
    }

    case "code": { // monospace code on a card left, optional bullet list right
      const wCode = sl.side ? 7.6 : 12.1;
      card(s, 0.6, 1.5, wCode, 5.2, "code card");
      s.addText(sl.code, tb({ x: 0.85, y: 1.65, w: wCode - 0.5, h: 4.9, fontSize: sl.fontSize || 14, fontFace: "Consolas",
        color: C.text1, valign: "top", objectName: "code" }));
      if (sl.side) {
        s.addText(sl.side.head, tb({ x: 8.6, y: 1.6, w: 4.1, h: 0.5, fontSize: 18, bold: true, color: C.text2 }));
        s.addText(sl.side.bullets.map((t, i, a) => ({ text: t, options: { bullet: true, breakLine: i < a.length - 1 } })),
          tb({ x: 8.6, y: 2.2, w: 4.1, h: 4.4, fontSize: 15, color: C.text1, paraSpaceAfter: 8 }));
      }
      break;
    }

    case "tours": { // 1-2 panels, each a node set with a closed tour drawn as native shapes; optional marked edges
      const panels = sl.panels || [], nP = panels.length, pw = (12.1 - (nP - 1) * 0.4) / nP;
      panels.forEach((p, k) => {
        const px = 0.6 + k * (pw + 0.4), py = 1.45, ph = sl.caption && p.caption ? 4.3 : sl.caption || p.caption ? 4.75 : 5.25;
        s.addText(p.head, tb({ x: px, y: py, w: pw, h: 0.45, fontSize: 18, bold: true, color: C.text2, objectName: "panel " + (k + 1) + " head" }));
        const pts = p.points, xs = Object.values(pts).map((v) => v[0]), ys = Object.values(pts).map((v) => v[1]);
        const minX = Math.min(...xs), maxX = Math.max(...xs), minY = Math.min(...ys), maxY = Math.max(...ys);
        const box = { x: px + 0.3, y: py + 0.7, w: pw - 0.6, h: ph - 0.9 };
        const sc = Math.min(box.w / (maxX - minX || 1), box.h / (maxY - minY || 1));
        const ox = box.x + (box.w - (maxX - minX) * sc) / 2, oy = box.y + (box.h - (maxY - minY) * sc) / 2;
        const P = (id) => ({ x: ox + (pts[id][0] - minX) * sc, y: oy + (maxY - pts[id][1]) * sc }); // y up
        const key = (a, b) => [String(a), String(b)].sort().join("|");
        const marked = new Map((p.marked || []).map((e) => [key(e[0], e[1]), e[2] || "new"]));
        const line = (a, b, opt) => {
          const A = P(a), B = P(b), dx = B.x - A.x, dy = B.y - A.y;
          s.addShape(pres.shapes.LINE, { x: Math.min(A.x, B.x), y: Math.min(A.y, B.y), w: Math.abs(dx) || 0.001, h: Math.abs(dy) || 0.001,
            flipV: dx * dy < 0, line: opt });
        };
        const t = p.tour || [];
        for (let i = 0; i < t.length; i++) {
          const a = t[i], b = t[(i + 1) % t.length], m = marked.get(key(a, b));
          line(a, b, m ? { color: H.accent3, width: 4 } : { color: H.accent4, width: p.thin ? 1.25 : 2.5 });
        }
        for (const e of p.marked || []) if ((e[2] || "new") === "removed")
          line(e[0], e[1], { color: H.accent3, width: 3, dashType: "dash" });
        const r = p.labels ? 0.32 : 0.09;
        for (const id of Object.keys(pts)) {
          const c = P(id), start = String(id) === String(t[0]) && p.markStart;
          const rr = start ? Math.max(r, 0.17) : r;
          s.addShape(pres.shapes.OVAL, { x: c.x - rr / 2, y: c.y - rr / 2, w: rr, h: rr,
            fill: { color: start ? H.accent3 : H.dk2 }, line: { color: start ? H.accent3 : H.dk2 } });
          if (p.labels) s.addText(String(id), tb({ x: c.x - r / 2, y: c.y - r / 2, w: r, h: r, fontSize: 13, bold: true,
            color: C.background1, align: "center", valign: "middle" }));
        }
        if (p.caption) s.addText(p.caption, tb({ x: px, y: py + ph + 0.05, w: pw, h: 0.6, fontSize: 14, italic: true, color: C.text2, align: "center" }));
      });
      if (sl.caption) s.addText(sl.caption, tb({ x: 0.6, y: panels.some((p) => p.caption) ? 6.4 : 6.3, w: 12.1, h: 0.5, fontSize: 15, italic: true, color: C.text2, align: "center" }));
      break;
    }

    default: console.error("unknown slide type: " + sl.type); process.exit(2);
  }
  // what each click shows, for the speaker notes
  const clicks = [];
  if (clicksOn && sl.type === "points") (sl.cards || []).forEach((c) => clicks.push(c.head));
  if (clicksOn && sl.type === "steps") sl.items.forEach((it) => clicks.push(it.head));
  if (clicksOn && sl.type === "stats") { sl.stats.forEach((st) => clicks.push(`${st.value} – ${st.label}`)); if (sl.box) clicks.push(L.summary); }
  if (chartBuilds) sl.chart.labels.forEach((l) => clicks.push(String(l)));
  notesQueue.push({ s, title: sl.title || (sl.type === "ai" ? L.ai : ""), notes: sl.notes, clicks, duration: sl.duration });
}

// ---------- speaker notes. A deck with clicks gets a header ("Folie 3 von 11 – title | ca. 2 min") and one
// "[Klick n] …" line per click above the notes text, so the speaker knows when to click.
notesQueue.forEach((q, i) => {
  if (!spec.clicks) { if (q.notes) q.s.addNotes(q.notes); return; }
  const lines = [`${L.slide} ${i + 1} ${L.of} ${notesQueue.length} – ${q.title}` + (q.duration ? `  |  ${L.approx} ${q.duration}` : "")];
  if (q.clicks.length) lines.push("────────────", ...q.clicks.map((c, k) => `[${L.click} ${k + 1}] ${c}`));
  if (q.notes) lines.push("────────────", q.notes);
  q.s.addNotes(lines.join("\n"));
});

// ---------- per-slide XML: hanging indent for the sources list, transition, click animations
// a target is { spid } (a shape) or { spid, cat } (one category of a chart that builds by category)
const spTgt = (t) => t.cat === undefined ? `<p:spTgt spid="${t.spid}"/>`
  : `<p:spTgt spid="${t.spid}"><p:graphicEl><a:chart seriesIdx="-4" categoryIdx="${t.cat}" bldStep="category"/></p:graphicEl></p:spTgt>`;
function timingXml(groups) { // groups: [[target, ...], ...] in click order
  let id = 3;
  const clickPars = groups.map((targets) => {
    const effects = targets.map((t, j) => `<p:par><p:cTn id="${id++}" presetID="10" presetClass="entr" presetSubtype="0" fill="hold" grpId="0" nodeType="${j ? "withEffect" : "clickEffect"}"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst><p:set><p:cBhvr><p:cTn id="${id++}" dur="1" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst></p:cTn><p:tgtEl>${spTgt(t)}</p:tgtEl><p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst></p:cBhvr><p:to><p:strVal val="visible"/></p:to></p:set><p:animEffect transition="in" filter="fade"><p:cBhvr><p:cTn id="${id++}" dur="400"/><p:tgtEl>${spTgt(t)}</p:tgtEl></p:cBhvr></p:animEffect></p:childTnLst></p:cTn></p:par>`).join("");
    return `<p:par><p:cTn id="${id++}" fill="hold"><p:stCondLst><p:cond delay="indefinite"/></p:stCondLst><p:childTnLst><p:par><p:cTn id="${id++}" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>${effects}</p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par>`;
  }).join("");
  const seen = new Set(), bld = groups.flat().filter((t) => !seen.has(t.spid) && seen.add(t.spid)).map((t) => t.cat === undefined
    ? `<p:bldP spid="${t.spid}" grpId="0" animBg="1"/>`
    : `<p:bldGraphic spid="${t.spid}" grpId="0"><p:bldSub><a:bldChart bld="category" animBg="0"/></p:bldSub></p:bldGraphic>`).join("");
  return `<p:timing><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst><p:seq concurrent="1" nextAc="seek"><p:cTn id="2" dur="indefinite" nodeType="mainSeq"><p:childTnLst>${clickPars}</p:childTnLst></p:cTn><p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst><p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst></p:seq></p:childTnLst></p:cTn></p:par></p:tnLst><p:bldLst>${bld}</p:bldLst></p:timing>`;
}
function finishSlide(xml, plan) {
  // hanging indent (APA) on every paragraph of the sources list
  xml = xml.replace(/<p:sp>(?:(?!<\/p:sp>)[\s\S])*?name="sources list"[\s\S]*?<\/p:sp>/g, (sp) =>
    sp.replace(/<a:p>(?!<a:pPr)/g, "<a:p><a:pPr/>")
      .replace(/<a:pPr\b([^>]*?)(\/?)>/g, (_, attrs, close) =>
        `<a:pPr marL="457200" indent="-457200"${attrs.replace(/\s(?:marL|indent)="[^"]*"/g, "")}${close}>`));
  // click groups: shapes named b<n>_…
  const groups = {};
  for (const m of xml.matchAll(/<p:cNvPr id="(\d+)" name="b(\d+)_/g)) (groups[m[2]] ||= []).push({ spid: m[1] });
  const order = Object.keys(groups).map(Number).sort((a, b) => a - b).map((n) => groups[n]);
  // charts named cb_<categories>_…: one click per category, after the card clicks
  for (const m of xml.matchAll(/<p:cNvPr id="(\d+)" name="cb_(\d+)_/g))
    for (let c = 0; c < +m[2]; c++) order.push([{ spid: m[1], cat: c }]);
  let extra = "";
  if (plan.transition) extra += `<p:transition spd="med">${plan.transition === "push" ? '<p:push dir="u"/>' : "<p:fade/>"}</p:transition>`;
  if (order.length) extra += timingXml(order);
  if (extra) {
    xml = xml.replace(/<p:transition\b[\s\S]*?(?:\/>|<\/p:transition>)|<p:timing>[\s\S]*?<\/p:timing>/g, "");
    xml = xml.includes("</p:clrMapOvr>") ? xml.replace("</p:clrMapOvr>", "</p:clrMapOvr>" + extra) : xml.replace("</p:cSld>", "</p:cSld>" + extra);
  }
  return { xml, clicks: order.length };
}

// ---------- write, then put the theme colours into theme1.xml (pptxgenjs hard-codes Office's palette)
(async () => {
  await pres.writeFile({ fileName: OUT });
  const zip = await JSZip.loadAsync(fs.readFileSync(OUT));
  const part = "ppt/theme/theme1.xml";
  const esc = String(THEME.name).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  const scheme = `<a:clrScheme name="${esc}">` + SLOTS.map((k) => `<a:${k}><a:srgbClr val="${H[k].toUpperCase()}"/></a:${k}>`).join("") + "</a:clrScheme>";
  zip.file(part, (await zip.file(part).async("string")).replace(/<a:clrScheme\b[\s\S]*?<\/a:clrScheme>/, () => scheme)
    .replace(/(<a:(?:theme|fontScheme)\b[^>]*?\bname=")[^"]*"/g, (_, h) => `${h}${esc}"`));
  for (const name of Object.keys(zip.files)) {
    if (zip.files[name].dir) { delete zip.files[name]; continue; }
    if (!name.endsWith(".xml")) continue;
    const xml = await zip.file(name).async("string");
    const bad = xml.match(/<a:srgbClr val="((?![0-9A-Fa-f]{6}")[^"]*)"/);
    if (bad) { console.error(`${name}: colour "${bad[1]}" is not hex – a scheme colour went into a hex-only option`); process.exit(1); }
    if (xml.includes('<c:crossesAt val="autoZero"/>')) zip.file(name, xml.replaceAll('<c:crossesAt val="autoZero"/>', '<c:crosses val="autoZero"/>'));
    // Speaker notes: pptxgenjs gives the notes placeholders no size and idx values that do not match its notes master, so
    // PowerPoint shows an empty notes pane and presenter view. Give them a real size, and one paragraph per line.
    if (/^ppt\/notesSlides\/notesSlide\d+\.xml$/.test(name)) {
      const xfrm = (x, y, w, h) => `<p:spPr><a:xfrm><a:off x="${x}" y="${y}"/><a:ext cx="${w}" cy="${h}"/></a:xfrm></p:spPr>`;
      const fixed = xml
        .replace(/(<p:ph type="sldImg"[^>]*\/><\/p:nvPr><\/p:nvSpPr>)<p:spPr\/>/, (_, a) => a + xfrm(685800, 914400, 5486400, 3086100))
        .replace(/(<p:ph type="body"[^>]*\/><\/p:nvPr><\/p:nvSpPr>)<p:spPr\/>/, (_, a) => a + xfrm(685800, 4343400, 5486400, 6934200))
        .replace(/<a:t>([^<]*)<\/a:t>/g, (m, t) => !/[\r\n]/.test(t) ? m // pptxgenjs writes "\r\n"
          : `<a:t>${t.replace(/\r?\n$/, "").split(/\r?\n/).join('</a:t></a:r></a:p><a:p><a:r><a:rPr lang="de-DE" dirty="0"/><a:t>')}</a:t>`);
      zip.file(name, fixed);
    }
  }
  let clicks = 0;
  for (let i = 0; i < slidePlan.length; i++) {
    const part = `ppt/slides/slide${i + 1}.xml`;
    if (!zip.file(part)) continue;
    const r = finishSlide(await zip.file(part).async("string"), slidePlan[i]);
    clicks += r.clicks;
    zip.file(part, r.xml);
  }
  if (spec.clicks) console.log(`clicks: ${clicks}, transitions on ${slidePlan.length} slides`);
  // SVG: pptxgenjs writes a dummy PNG next to each SVG (image-<slide>-<n>.png before image-<slide>-<n+1>.svg); replace it
  const bySlide = {};
  for (const f of svgFallbacks) (bySlide[f.slide] ||= []).push(f);
  for (const [n, list] of Object.entries(bySlide)) {
    const svgs = Object.keys(zip.files).filter((k) => new RegExp(`^ppt/media/image-${n}-(\\d+)\\.svg$`).test(k))
      .sort((a, b) => +a.match(/-(\d+)\.svg$/)[1] - +b.match(/-(\d+)\.svg$/)[1]);
    svgs.forEach((k, i) => {
      const png = list[i] && svgToPng(list[i].svg, list[i].size), fb = k.replace(/-(\d+)\.svg$/, (_, d) => `-${d - 1}.png`);
      if (png && zip.file(fb)) zip.file(fb, png);
      else console.warn(`warning: no PNG fallback for ${list[i] ? path.basename(list[i].svg) : k} (Edge missing?) – fine in PowerPoint 2019+, broken elsewhere`);
    });
  }
  fs.writeFileSync(OUT, await zip.generateAsync({ type: "nodebuffer", compression: "DEFLATE" }));
  console.log("written " + OUT + " (" + slidePlan.length + " slides)");
})();
