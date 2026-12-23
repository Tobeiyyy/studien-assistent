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

const CACHE = path.join(process.env.LOCALAPPDATA || path.join(require("os").homedir(), "Library", "Application Support"),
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
function numCircle(s, x, y, n) {
  s.addShape(pres.shapes.OVAL, { x, y, w: 0.6, h: 0.6, fill: { color: C.accent3 }, line: { color: C.accent3 }, objectName: "number " + n });
  s.addText(String(n), tb({ x, y, w: 0.6, h: 0.6, fontSize: 20, bold: true, color: C.background1, align: "center", valign: "middle" }));
}
const axisFont = { catAxisLabelColor: H.dk1, valAxisLabelColor: H.dk1, catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt",
  catAxisLabelFontSize: 12, valAxisLabelFontSize: 12, dataLabelFontFace: "+mn-lt", dataLabelFontSize: 12, titleFontFace: "+mn-lt",
  legendFontFace: "+mn-lt", legendFontSize: 13, legendColor: H.dk1, titleFontSize: 14, titleColor: H.dk1 };
const palette = [H.accent1, H.accent2, H.accent3, H.accent4, H.accent5, H.accent6];

// ---------- drawn graphs: nodes plus a closed tour or single edges, as native shapes the student can still edit
// g: { points: {id: [x, y]} (y up), tour: [id, ...] (closed) | edges: [[a, b], ...], marked: [[a, b, "new"|"removed"]],
//      start: id | markStart: true (first tour node), startLabel: true, labels: true, thin: true }
function drawGraph(s, g, box, o = {}) {
  const pts = g.points, ids = Object.keys(pts), xs = ids.map((i) => pts[i][0]), ys = ids.map((i) => pts[i][1]);
  const minX = Math.min(...xs), maxX = Math.max(...xs), minY = Math.min(...ys), maxY = Math.max(...ys);
  const sc = Math.min(box.w / (maxX - minX || 1), box.h / (maxY - minY || 1));
  const ox = box.x + (box.w - (maxX - minX) * sc) / 2, oy = box.y + (box.h - (maxY - minY) * sc) / 2;
  const P = (id) => ({ x: ox + (pts[id][0] - minX) * sc, y: oy + (maxY - pts[id][1]) * sc });
  const key = (a, b) => [String(a), String(b)].sort().join("|");
  const marked = new Map((g.marked || []).map((e) => [key(e[0], e[1]), e[2] || "new"]));
  const line = (a, b, opt) => {
    const A = P(a), B = P(b), dx = B.x - A.x, dy = B.y - A.y;
    s.addShape(pres.shapes.LINE, { x: Math.min(A.x, B.x), y: Math.min(A.y, B.y), w: Math.abs(dx) || 0.001, h: Math.abs(dy) || 0.001,
      flipV: dx * dy < 0, line: opt });
  };
  const t = g.tour || [], many = ids.length > 30;
  const edges = t.length ? t.map((a, i) => [a, t[(i + 1) % t.length]]) : (g.edges || []);
  for (const [a, b] of edges) {
    const m = marked.get(key(a, b));
    line(a, b, m ? { color: H.accent3, width: 4 } : { color: o.lineColor || H.accent4, width: o.width || (g.thin || many ? 1.25 : 2.5) });
  }
  for (const e of g.marked || []) if ((e[2] || "new") === "removed") line(e[0], e[1], { color: H.accent3, width: 3, dashType: "dash" });
  const start = g.start !== undefined ? String(g.start) : g.markStart && t.length ? String(t[0]) : null;
  const r = g.labels ? 0.32 : o.dot || (g.thin || many ? 0.09 : 0.15);
  for (const id of ids.filter((i) => i !== start).concat(start && pts[start] ? [start] : [])) { // start node on top
    const c = P(id), isStart = id === start, rr = isStart ? Math.max(r * 1.8, 0.17) : r, col = isStart ? H.accent3 : (o.dotColor || H.dk2);
    s.addShape(pres.shapes.OVAL, { x: c.x - rr / 2, y: c.y - rr / 2, w: rr, h: rr, fill: { color: col }, line: { color: col } });
    if (g.labels) s.addText(String(id), tb({ x: c.x - r / 2, y: c.y - r / 2, w: r, h: r, fontSize: 13, bold: true,
      color: C.background1, align: "center", valign: "middle" }));
    if (isStart && g.startLabel) s.addText(String(id), tb({ x: c.x + rr / 2 + 0.04, y: c.y - rr / 2 - 0.34, w: 0.6, h: 0.32,
      fontSize: 16, bold: true, color: C.accent3, objectName: "start label" }));
  }
}
const ARROW = pres.shapes.RIGHT_ARROW || "rightArrow";

function addChart(s, ch, x, y, w, h) {
  const kind = (ch.kind || "bar").toLowerCase();
  const base = Object.assign({ x, y, w, h, showTitle: !!ch.title, title: ch.title || "", objectName: (ch.title || kind) + " chart" }, axisFont);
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
}

// ---------- slides
let currentSection = null;
for (const sl of spec.slides) {
  if (sl.section && sl.section !== currentSection) { pres.addSection({ title: sl.section }); currentSection = sl.section; }
  const dark = sl.type === "title" || sl.type === "closing";
  const s = pres.addSlide(Object.assign({ masterName: dark ? "DARK" : "CONTENT" }, currentSection ? { sectionTitle: currentSection } : {}));
  s.addText(sl.title, Object.assign({ placeholder: "title" }, dark && sl.graph ? { w: 8.4 } : {})); // room for the drawing

  switch (sl.type) {
    case "title": case "closing": // optional "graph": the deck's own data as light line art on the right
      if (sl.subtitle) s.addText(sl.subtitle, Object.assign({ placeholder: "body" }, sl.graph ? { w: 8.4 } : {}));
      if (sl.graph) drawGraph(s, sl.graph, { x: 9.55, y: 1.9, w: 3.2, h: 3.7 }, { lineColor: H.accent2, dotColor: "FFFFFF", width: 1.5, dot: 0.1 });
      break;

    case "points": { // 2-3 numbered cards on the left, optional bullet list on the right
      const cards = sl.cards || [];
      const wLeft = sl.side ? 7.3 : 12.1, hCard = cards.length > 2 ? 1.45 : 1.8, gap = cards.length > 2 ? 0.25 : 0.35;
      cards.forEach((c, i) => {
        const y = 1.6 + i * (hCard + gap);
        card(s, 0.6, y, wLeft, hCard, "point " + (i + 1));
        numCircle(s, 0.9, y + (hCard - 0.6) / 2, i + 1);
        s.addText(c.head, tb({ x: 1.75, y: y + 0.2, w: wLeft - 1.45, h: 0.6, fontSize: 22, bold: true, color: C.text2, valign: "middle" }));
        if (c.text) s.addText(c.text, tb({ x: 1.75, y: y + 0.85, w: wLeft - 1.45, h: hCard - 1.0, fontSize: 15, color: C.text1 }));
      });
      if (sl.side) {
        s.addText(sl.side.head, tb({ x: 8.5, y: 1.6, w: 4.2, h: 0.5, fontSize: 18, bold: true, color: C.text2 }));
        s.addText(sl.side.bullets.map((t, i, a) => ({ text: t, options: { bullet: true, breakLine: i < a.length - 1 } })),
          tb({ x: 8.5, y: 2.2, w: 4.2, h: 4.2, fontSize: 15, color: C.text1, paraSpaceAfter: 8 }));
      }
      break;
    }

    case "chart": // chart left, up to two stat cards + takeaway right
      addChart(s, sl.chart, 0.6, 1.45, sl.stats ? 7.6 : 12.1, 5.2);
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
      sl.stats.forEach((st, i) => stat(s, 0.6 + i * (w + 0.3), 1.6, w, st, "stat " + (i + 1)));
      if (sl.box) {
        card(s, 0.6, 3.9, 12.1, 2.5, "summary");
        s.addText(sl.box.map((l, i, a) => ({ text: l.text, options: { bold: !!l.bold, italic: !!l.italic, breakLine: i < a.length - 1 } })),
          tb({ x: 0.9, y: 4.1, w: 11.5, h: 2.1, fontSize: 16, color: C.text1, paraSpaceAfter: 8, valign: "middle" }));
      }
      break;
    }

    case "steps": { // 2-4 numbered cards side by side (recommendations, next steps)
      const n = sl.items.length, w = (12.1 - (n - 1) * 0.3) / n;
      sl.items.forEach((it, i) => {
        const x = 0.6 + i * (w + 0.3);
        card(s, x, 1.6, w, 4.0, "step " + (i + 1));
        numCircle(s, x + 0.3, 1.9, i + 1);
        s.addText(it.head, tb({ x: x + 0.3, y: 2.75, w: w - 0.6, h: 1.0, fontSize: 20, bold: true, color: C.text2 }));
        s.addText(it.text, tb({ x: x + 0.3, y: 3.85, w: w - 0.6, h: 1.6, fontSize: 15, color: C.text1 }));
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
      const panels = sl.panels || [], nP = panels.length, side = sl.side && nP === 1;
      const pw = side ? 7.0 : (12.1 - (nP - 1) * 0.4) / nP;
      panels.forEach((p, k) => {
        const px = 0.6 + k * (pw + 0.4), py = 1.45, ph = sl.caption && p.caption ? 4.3 : sl.caption || p.caption ? 4.75 : 5.25;
        if (side) card(s, px, py, pw, ph + (p.caption ? 0.7 : 0), "panel card");
        const inset = side ? 0.3 : 0;
        if (p.head) s.addText(p.head, tb({ x: px + inset, y: py + inset * 0.5, w: pw - 2 * inset, h: 0.45, fontSize: 18, bold: true,
          color: C.text2, objectName: "panel " + (k + 1) + " head" }));
        drawGraph(s, p, { x: px + 0.3 + inset, y: py + (p.head ? 0.7 : 0.35), w: pw - 0.6 - 2 * inset, h: ph - (p.head ? 0.9 : 0.6) });
        if (p.caption) s.addText(p.caption, tb({ x: px + inset, y: py + ph + 0.05, w: pw - 2 * inset, h: 0.6, fontSize: 14, italic: true,
          color: C.text2, align: "center" }));
      });
      if (side) {
        const st = sl.side.stat, x = 8.0, w = 4.7;
        s.addText(sl.side.head, tb({ x, y: 1.5, w, h: 0.5, fontSize: 18, bold: true, color: C.text2 }));
        s.addText(sl.side.bullets.map((t, i, a) => ({ text: t, options: { bullet: true, breakLine: i < a.length - 1 } })),
          tb({ x, y: 2.1, w, h: st ? 2.5 : 4.4, fontSize: 16, color: C.text1, paraSpaceAfter: 8 }));
        if (st) stat(s, x, 4.85, w, st, "side stat");
      }
      if (sl.caption) s.addText(sl.caption, tb({ x: 0.6, y: panels.some((p) => p.caption) ? 6.4 : 6.3, w: 12.1, h: 0.5, fontSize: 15, italic: true, color: C.text2, align: "center" }));
      break;
    }

    case "flow": { // 2-4 cards side by side with arrows: a small drawing (graph, big value or dice) on top, text below
      const ps = sl.panels || [], n = ps.length, gap = 0.41, w = (12.1 - (n - 1) * gap) / n;
      if (n < 2 || n > 4) { console.error(`flow slide "${sl.title}" needs 2-4 panels`); process.exit(2); }
      ps.forEach((p, k) => {
        const x = 0.6 + k * (w + gap), numbered = sl.numbered !== false;
        card(s, x, 1.5, w, 5.2, "flow card " + (k + 1));
        if (numbered) numCircle(s, x + 0.25, 1.7, k + 1);
        const hx = numbered ? x + 1.0 : x + 0.25;
        s.addText(p.head, tb({ x: hx, y: 1.7, w: x + w - 0.15 - hx, h: 0.6, fontSize: n > 3 ? 17 : 20, bold: true, color: C.text2,
          valign: "middle", align: numbered ? "left" : "center", objectName: "flow head " + (k + 1) }));
        const v = p.visual || {}, vb = { x: x + 0.25, y: 2.55, w: w - 0.5, h: 2.45 };
        if (v.graph) {
          s.addShape(pres.shapes.RECTANGLE, { x: vb.x, y: vb.y, w: vb.w, h: vb.h, fill: { color: "FFFFFF" }, line: { color: "FFFFFF" } });
          drawGraph(s, v.graph, { x: vb.x + 0.25, y: vb.y + 0.22, w: vb.w - 0.5, h: vb.h - (v.label ? 0.6 : 0.44) }, { dot: v.graph.dot });
        } else if (v.value !== undefined) {
          s.addText(String(v.value), tb({ x: vb.x, y: vb.y, w: vb.w, h: vb.h - 0.35, fontSize: v.size || 60, bold: true,
            fontFace: THEME.headFontFace, color: v.muted ? C.text2 : C.accent3, align: "center", valign: "middle" }));
        } else if (v.icon === "dice") {
          const d = Math.min(1.15, vb.w * 0.5), dx = vb.x + (vb.w - d) / 2, dy = vb.y + (vb.h - 0.35 - d) / 2;
          s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: dx, y: dy, w: d, h: d, rectRadius: 0.18, fill: { color: H.dk2 }, line: { color: H.dk2 } });
          for (const [a, b] of [[0.25, 0.25], [0.75, 0.25], [0.5, 0.5], [0.25, 0.75], [0.75, 0.75]])
            s.addShape(pres.shapes.OVAL, { x: dx + a * d - d * 0.085, y: dy + b * d - d * 0.085, w: d * 0.17, h: d * 0.17, fill: { color: "FFFFFF" }, line: { color: "FFFFFF" } });
        }
        if (v.label) s.addText(v.label, tb({ x: vb.x + 0.1, y: vb.y + vb.h - 0.34, w: vb.w - 0.2, h: 0.3, fontSize: v.graph ? 12 : 14,
          color: v.graph ? C.accent6 : C.text1, align: v.graph ? "right" : "center" }));
        if (p.text) s.addText(p.text, tb({ x: x + 0.25, y: 5.15, w: w - 0.5, h: 1.45, fontSize: n > 3 ? 14 : 15, color: C.text1 }));
        if (k < n - 1 && sl.arrows !== false) s.addShape(ARROW, { x: x + w + (gap - 0.3) / 2, y: 3.6, w: 0.3, h: 0.36,
          fill: { color: H.accent3 }, line: { color: H.accent3 }, objectName: "arrow " + (k + 1) });
      });
      break;
    }

    default: console.error("unknown slide type: " + sl.type); process.exit(2);
  }
  if (sl.notes) s.addNotes(sl.notes);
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
      zip.file(name, xml
        .replace(/(<p:ph type="sldImg"[^>]*\/><\/p:nvPr><\/p:nvSpPr>)<p:spPr\/>/, (_, x) => x + xfrm(685800, 914400, 5486400, 3086100))
        .replace(/(<p:ph type="body"[^>]*\/><\/p:nvPr><\/p:nvSpPr>)<p:spPr\/>/, (_, x) => x + xfrm(685800, 4343400, 5486400, 6934200))
        .replace(/<a:t>([^<]*)<\/a:t>/g, (m, t) => !/[\r\n]/.test(t) ? m // pptxgenjs writes "\r\n"
          : `<a:t>${t.replace(/\r?\n$/, "").split(/\r?\n/).join('</a:t></a:r></a:p><a:p><a:r><a:rPr lang="de-DE" dirty="0"/><a:t>')}</a:t>`));
    }
  }
  fs.writeFileSync(OUT, await zip.generateAsync({ type: "nodebuffer", compression: "DEFLATE" }));
  console.log("written " + OUT + " (" + spec.slides.length + " slides)");
})();
