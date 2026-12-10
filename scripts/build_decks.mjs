import fs from "node:fs/promises";
import path from "node:path";
import { spawnSync } from "node:child_process";
import { randomUUID } from "node:crypto";
import { fileURLToPath, pathToFileURL } from "node:url";
const project = path.dirname(path.dirname(fileURLToPath(import.meta.url)));
const isV3 = process.env.TRADE_EDITION === "v3";
const { deckContent } = await import(isV3 ? "./v3/deck_content.mjs" : "./content/deck_content.mjs");
const outputDir = process.env.TRADE_OUTPUT_DIR ?? path.join(project, "deliverables");
const staging = path.join(project, ".research", ...(isV3 ? ["v3", "build"] : ["build"]));
const modules = process.env.RUNTIME_NODE_MODULES;
const skillDir = process.env.PRESENTATION_SKILL_DIR;
const python = process.env.RUNTIME_PYTHON;
if (!modules || !skillDir || !python) throw new Error("Set RUNTIME_NODE_MODULES, PRESENTATION_SKILL_DIR and RUNTIME_PYTHON.");
const helper = name => pathToFileURL(path.join(skillDir, "container_tools", name)).href;
const { Presentation, PresentationFile } = await import(pathToFileURL(path.join(modules, "@oai/artifact-tool/dist/artifact_tool.mjs")).href);
const { defineLayoutSlot, fillLayoutSlot, addSlideNumber } = await import(helper("native_layout_slots.mjs"));
const { makeSpeakerNotesParagraphs, applyPresentationChartFont, finalizePresentation } =
  await import(helper("artifact_tool_utils.mjs"));

const colors = {
  ink: "#172B37", muted: "#4D626D", paper: "#FBFCFB", white: "#FFFFFF",
  line: "#D4E1E1", pale: "#ECF4F2", cover: "#12362F", mint: "#B9E2D1",
  teal: "#157364", navy: "#344D71", gold: "#B17A33", rust: "#A54434",
};
const font = "Arial";
const L = 65;
const W = 1150;
const shapeLine = { style: "solid", fill: "none", width: 0 };
const bounds = (left, top, width, height) => ({ left, top, width, height });

function text(slide, name, value, frame, options = {}) {
  const shape = slide.shapes.add({ name, geometry: "textbox", position: frame, fill: "none", line: shapeLine });
  shape.text = value;
  shape.text.style = { typeface: font, fontSize: "17pt", color: colors.ink,
    verticalAlignment: "top", autoFit: "none", wrap: "square", insets: 0, ...options };
  return shape;
}

function rectangle(slide, name, frame, fill) {
  return slide.shapes.add({ name, geometry: "rect", position: frame, fill, line: shapeLine });
}

function makeLayouts(presentation) {
  const coverMaster = presentation.masters.add("Cover");
  const cover = presentation.layouts.add("Cover");
  cover.setParentLayoutId(coverMaster.id);
  const master = presentation.masters.add("Research body");
  const body = presentation.layouts.add("Research body");
  body.setParentLayoutId(master.id);
  const standard = { typeface: font, color: colors.ink, verticalAlignment: "top", insets: 0, autoFit: "none" };
  const title = defineLayoutSlot(body, { name: "Title", type: "title", index: 0,
    position: bounds(L, 48, W, 62), style: { ...standard, fontSize: "32pt", bold: true, wrap: "none" } });
  const subtitle = defineLayoutSlot(body, { name: "Subtitle", type: "subtitle", index: 1,
    position: bounds(L, 119, W, 48), style: { ...standard, fontSize: "17pt", color: colors.muted } });
  const foot = defineLayoutSlot(body, { name: "Source footer", type: "body", index: 2,
    position: bounds(L, 659, W - 48, 38), style: { ...standard, fontSize: "10pt", color: colors.muted, italic: true } });
  addSlideNumber(master, { position: bounds(1170, 659, 46, 28),
    style: { ...standard, fontSize: "10pt", color: colors.muted, alignment: "right" } });
  return { cover, body, title, subtitle, foot };
}

function renderCover(slide, spec, photo, lang) {
  slide.background.fill = colors.cover;
  slide.images.add({ blob: photo, contentType: "image/jpeg", fit: "cover",
    alt: "Tanjung Priok container terminal photographed in 2006", position: bounds(632, 0, 648, 720) });
  rectangle(slide, "Accent", bounds(65, 110, 54, 4), colors.mint);
  text(slide, "Year range", "2020–2026", bounds(65, 62, 300, 33),
    { fontSize: "15pt", color: colors.mint, bold: true });
  text(slide, "Title", spec.h, bounds(65, 151, 530, 270),
    { fontSize: "49pt", color: colors.white, bold: true });
  text(slide, "Subtitle", spec.s, bounds(67, 438, 485, 84),
    { fontSize: "20pt", color: colors.mint });
  text(slide, "Data cutoff", spec.cutoff ?? (lang === "id" ? "Batas data 8 Desember 2026" : "Data cutoff 8 December 2026"),
    bounds(67, 611, 464, 32), { fontSize: "13pt", color: colors.mint, italic: true });
}

function figures(slide, items, x, width, firstTop, stride) {
  items.forEach((item, index) => {
    const top = firstTop + index * stride;
    rectangle(slide, "Evidence marker " + index, bounds(x, top, 41, 3), item.accent ? colors.rust : colors.teal);
    const size = item.value.length > 15 ? "28pt" : item.value.length > 12 ? "32pt" : "40pt";
    text(slide, "Evidence value " + index, item.value, bounds(x, top + 19, width, 74),
      { fontSize: size, bold: true, color: item.accent ? colors.rust : colors.teal, wrap: "none" });
    text(slide, "Evidence explanation " + index, item.copy, bounds(x, top + 91, width, 100),
      { fontSize: "16pt", color: colors.ink });
  });
}

function makeTable(slide, spec) {
  const { values, widths, size } = spec;
  const rowHeight = values.length > 8 ? 38 : values.length > 4 ? 56 : 67;
  const frameWidth = widths.reduce((n, w) => n + w, 0);
  const table = slide.tables.add({ rows: values.length, columns: widths.length, left: L, top: 187,
    width: frameWidth, height: rowHeight * values.length, columnWidths: widths,
    values: values.map(row => row.map(v => String(v ?? "—"))) });
  table.styleOptions = { bandedRows: false, headerRow: false };
  for (let i = 0; i < values.length; i++) {
    table.rows[i].height = rowHeight;
    for (let j = 0; j < widths.length; j++) {
      const cell = table.getCell(i, j);
      cell.fill = i === 0 ? colors.cover : i % 2 ? colors.pale : colors.white;
      const leftColumn = spec.leftColumns ? spec.leftColumns.includes(j) : widths.length === 5 ? j === 1 : j === 0;
      cell.text.style = { typeface: font, fontSize: `${size}pt`, color: i === 0 ? colors.white : colors.ink,
        bold: i === 0, alignment: leftColumn ? "left" : "right", verticalAlignment: "middle" };
    }
  }
  return frameWidth;
}

function makeChart(slide, spec) {
  const style = { typeface: font, fontSize: "11pt", fill: colors.muted };
  const values = spec.values.map(series => {
    const color = colors[series.color];
    const item = { name: series.name, values: series.values.map(value => Number(value.toFixed(4))), fill: color };
    if (spec.type === "line") {
      item.smooth = false;
      item.line = { style: "solid", fill: color, width: 3.3 };
      item.marker = { symbol: "circle", size: 6, fill: color, line: { style: "solid", fill: color, width: 1 } };
    } else if (spec.values.length === 1 && series.values.some(value => value < 0)) {
      item.points = series.values.map((v, idx) => ({ idx, fill: v < 0 ? colors.rust : color }));
    }
    return item;
  });
  const pct = spec.unit === "%";
  const chart = slide.charts.add(spec.type, {
    position: bounds(L, 185, 760, 416), categories: spec.categories, series: values,
    hasLegend: spec.legend !== false, legend: { position: "top", overlay: false,
      textStyle: { typeface: font, fontSize: "11pt", fill: colors.ink } },
    plotAreaFill: colors.paper, chartAreaFill: colors.paper,
    ...(spec.type === "bar" ? { barOptions: { direction: "column", grouping: spec.grouping ?? "clustered", gapWidth: 72 } } :
      { lineOptions: { smooth: false } }),
    xAxis: { textStyle: style, tickLabelPosition: "low",
      line: { style: "solid", fill: colors.line, width: 1 } },
    yAxis: { min: spec.min ?? 0, max: spec.max, majorUnit: spec.major, textStyle: style,
      numberFormatCode: pct ? '0"%"' : "0",
      majorGridlines: { style: "solid", fill: colors.line, width: 1 } },
  });
  applyPresentationChartFont(chart, { fontFamily: font });
  return 760;
}

function makePanels(slide, panels) {
  const columns = panels.length;
  const width = columns === 2 ? 535 : 350;
  const gap = columns === 2 ? 80 : 50;
  panels.forEach((panel, index) => {
    const x = L + index * (width + gap);
    rectangle(slide, "Panel divider " + index, bounds(x, 199, 54, 3), colors.teal);
    text(slide, "Panel heading", panel.title, bounds(x, 220, width, 60),
      { fontSize: "22pt", bold: true });
    const rowHeight = panel.text.length === 3 ? 103 : 135;
    panel.text.forEach((line, row) => text(slide, "Panel detail " + row, line,
      bounds(x, 289 + rowHeight * row, width - 8, rowHeight - 9), { fontSize: "18pt" }));
  });
}

function sourcesText(keys, sources) {
  return keys.map(key => {
    const [author, released, title, locator, url] = sources[key];
    return `${author}. ${title}. ${released}. ${locator}. ${url}`;
  });
}

async function saveDeck(lang, facts, sources, photo) {
  const stem = lang === "id" ? "Perdagangan_Internasional_Indonesia_ID" : "Indonesia_International_Trade_EN";
  const filename = stem + (isV3 ? "_V3" : "") + ".pptx";
  const p = Presentation.create({ slideSize: { width: 1280, height: 720 } });
  const layouts = makeLayouts(p);
  const specs = deckContent(lang, facts);
  const tables = [];
  const charts = [];
  const workbookSources = {};
  for (const [idx, spec] of specs.entries()) {
    const slide = p.slides.add({ layoutId: (idx === 0 ? layouts.cover : layouts.body).id });
    if (idx === 0) {
      renderCover(slide, spec, photo, lang);
    } else {
      slide.background.fill = colors.paper;
      fillLayoutSlot(slide, layouts.title, spec.h);
      fillLayoutSlot(slide, layouts.subtitle, spec.s.replace(/\.$/, ""));
      if (spec.footer) fillLayoutSlot(slide, layouts.foot, spec.footer);
      if (spec.kind === "metrics") {
        spec.items.forEach((item, index) => figures(slide, [item], L + 385 * index, 345, 237, 0));
      } else if (spec.kind === "panels") {
        makePanels(slide, spec.panels);
      } else {
        const width = spec.kind === "table" ? makeTable(slide, spec) : makeChart(slide, spec);
        if (spec.kind === "table") {
          tables.push(idx + 1);
        } else {
          charts.push(idx + 1);
          const source = lang === "id" ? "Sumber" : "Source";
          const unit = lang === "id" ? "Satuan" : "Unit";
          workbookSources[idx + 1] = `${source} – ${spec.footer}. ${unit} – ${spec.unit}.`;
        }
        if (spec.items?.length) {
          const x = L + width + 42;
          figures(slide, spec.items, x, 1214 - x, spec.items.length === 2 ? 184 : 228, 196);
        }
      }
    }
    slide.speakerNotes.text = makeSpeakerNotesParagraphs({
      cues: spec.cue ? [spec.cue] : [],
      sources: sourcesText(spec.src, sources),
    });
  }
  const exported = path.join(staging, lang + "-exported.pptx");
  const draft = path.join(staging, lang + "-candidate.pptx");
  const finalPath = path.join(outputDir, filename);
  await (await PresentationFile.exportPptx(p)).save(exported);
  const workbookFormat = spawnSync(python,
    [path.join(project, "scripts", "format_chart_workbooks.py"), exported, draft, font,
      lang === "id" ? "Kategori" : "Category"],
    { input: Buffer.from(JSON.stringify(workbookSources), "utf8"), encoding: "utf8",
      env: { ...process.env, PYTHONIOENCODING: "utf-8" } });
  if (workbookFormat.error) throw workbookFormat.error;
  if (workbookFormat.status !== 0) throw new Error(workbookFormat.stderr || "Chart workbook formatting failed.");
  console.log(lang, "exported", specs.length, "slides with", tables.length, "tables and", charts.length, "charts");
  const result = await finalizePresentation({
    workspaceDir: project, candidatePath: draft, finalPath, pythonExecutable: python,
    integrityValidatorPath: path.join(skillDir, "container_tools", "inspect_presentation_package_integrity.py"),
    layoutValidatorPath: path.join(skillDir, "container_tools", "inspect_presentation_layout_geometry.py"),
    layoutArgs: ["--expected-slide-size-emu", "12192000,6858000",
      ...tables.flatMap(slide => ["--require-native-table-slide", String(slide)])],
    requestedContentSlideCount: isV3 ? specs.length - 1 : 23, maxTotalSlideCount: isV3 ? specs.length : 24,
    requiredNativeTableOwnerSlides: tables, requiredNativeChartOwnerSlides: charts,
    fontPolicy: { basis: "design", families: [font] },
    verifyArtifactToolImport: true,
    receiptPath: path.join(staging, lang + "-presentation-validation-" + randomUUID() + ".json"),
  });
  console.log(lang, result.finalPath ?? finalPath);
}

await fs.mkdir(outputDir, { recursive: true });
const facts = JSON.parse(await fs.readFile(path.join(staging, "facts.json"), "utf-8"));
const sources = JSON.parse(await fs.readFile(path.join(project, "data", "sources.json"), "utf-8"));
if (isV3) Object.assign(sources, JSON.parse(await fs.readFile(path.join(project, "data", "v3", "sources.json"), "utf-8")));
const original = await fs.readFile(path.join(project, "data", "assets", "tanjung-priok-2006.jpg"));
const photo = original.buffer.slice(original.byteOffset, original.byteOffset + original.byteLength);
for (const lang of process.argv.length > 2 ? process.argv.slice(2) : ["id", "en"]) {
  await saveDeck(lang, facts, sources, photo);
}
