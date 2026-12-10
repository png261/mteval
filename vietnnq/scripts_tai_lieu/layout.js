// Shared Word layout of the project documents (A4, Arial, headings, tables, boxes, code, references).
// Blocks: h1/h2/h3, p, bullets, numbered, code, note, info, ok, table, refs, pagebreak.
// Inline markup inside any text: **bold**, `code`, _italic_.
const fs = require("fs");
const JSZip = require("jszip");                  // installed together with docx
const {
  AlignmentType, BorderStyle, Document, Footer, Header, HeadingLevel, LevelFormat, Packer, PageBreak,
  PageNumber, Paragraph, ShadingType, Table, TableCell, TableRow, TextRun, WidthType,
} = require("docx");

const FONT = "Arial";
const MONO = "Consolas";
const PAGE_W = 11906, MARGIN = 1134;            // A4, 2 cm margins
const CONTENT_W = PAGE_W - 2 * MARGIN;           // 9638 DXA
const C = { accent: "1F4E79", soft: "EAF1F8", note: "FFF4E5", noteBorder: "E08A00", ok: "E8F5E9",
            okBorder: "2E7D32", code: "F2F2F2", head: "D9E2F3", grid: "A6A6A6" };

// ------------------------------------------------------------------ inline text
function runs(text, base = {}) {
  const out = [];
  // _italic_ only at word boundaries, so identifiers such as t_a or TLP_w stay intact
  const re = /(\*\*[^*]+\*\*|`[^`]+`|(?<![\p{L}\p{N}])_[^_]+_(?![\p{L}\p{N}]))/gu;
  let last = 0, m;
  while ((m = re.exec(text)) !== null) {
    if (m.index > last) out.push(new TextRun({ text: text.slice(last, m.index), font: FONT, ...base }));
    const tok = m[0];
    if (tok.startsWith("**")) out.push(new TextRun({ text: tok.slice(2, -2), font: FONT, ...base, bold: true }));
    else if (tok.startsWith("`")) out.push(new TextRun({ ...base, text: tok.slice(1, -1), font: MONO, size: 19 }));
    else out.push(new TextRun({ text: tok.slice(1, -1), font: FONT, ...base, italics: true }));
    last = m.index + tok.length;
  }
  if (last < text.length) out.push(new TextRun({ text: text.slice(last), font: FONT, ...base }));
  return out;
}

// ------------------------------------------------------------------ blocks
const para = (text, opts = {}) => new Paragraph({ children: runs(text, opts.run || {}),
  spacing: { after: 120, line: 300 }, alignment: opts.align || AlignmentType.LEFT, ...(opts.p || {}) });

function heading(text, level) {
  const lv = { 1: HeadingLevel.HEADING_1, 2: HeadingLevel.HEADING_2, 3: HeadingLevel.HEADING_3 }[level];
  return new Paragraph({ heading: lv, children: [new TextRun({ text, font: FONT })] });
}

function bullets(items, ref = "bullets") {
  return items.map((it) => {
    const level = typeof it === "string" ? 0 : it.level || 0;
    const text = typeof it === "string" ? it : it.text;
    return new Paragraph({ numbering: { reference: ref, level }, children: runs(text),
                           spacing: { after: 60, line: 288 } });
  });
}

function numbered(items, instance) {
  return items.map((text) => new Paragraph({ numbering: { reference: "numbers", level: 0, instance },
                                             children: runs(text), spacing: { after: 60, line: 288 } }));
}

function code(lines) {
  return lines.map((ln, i) => new Paragraph({
    children: [new TextRun({ text: ln.length ? ln : " ", font: MONO, size: 18 })],
    shading: { type: ShadingType.CLEAR, color: "auto", fill: C.code },
    spacing: { before: i === 0 ? 60 : 0, after: i === lines.length - 1 ? 140 : 0 },
    indent: { left: 170, right: 170 },
  }));
}

function box(title, lines, kind = "note") {
  const fill = kind === "ok" ? C.ok : kind === "info" ? C.soft : C.note;
  const border = kind === "ok" ? C.okBorder : kind === "info" ? C.accent : C.noteBorder;
  const b = { style: BorderStyle.SINGLE, size: 18, color: border, space: 6 };
  const shade = { type: ShadingType.CLEAR, color: "auto", fill };
  const out = [new Paragraph({ children: runs(title, { bold: true, color: border }), shading: shade, keepNext: true,
                               border: { left: b }, spacing: { before: 120, after: 40 }, indent: { left: 170 } })];
  lines.forEach((ln, i) => out.push(new Paragraph({ children: runs(ln), shading: shade, border: { left: b },
    spacing: { after: i === lines.length - 1 ? 160 : 40, line: 288 }, indent: { left: 170 } })));
  return out;
}

function table(head, rows, widthsPct) {
  const n = head.length;
  const pct = widthsPct || Array(n).fill(100 / n);
  const widths = pct.map((p) => Math.floor((CONTENT_W * p) / 100));
  widths[n - 1] += CONTENT_W - widths.reduce((a, b) => a + b, 0);
  const border = { style: BorderStyle.SINGLE, size: 4, color: C.grid };
  const borders = { top: border, bottom: border, left: border, right: border };
  // a cell is a string, or { text, fill } to shade that one cell (e.g. a status column of a checklist)
  const cell = (c, i, isHead) => {
    const obj = c !== null && typeof c === "object";
    const fill = isHead ? C.head : obj ? c.fill : undefined;
    return new TableCell({
      width: { size: widths[i], type: WidthType.DXA }, borders,
      shading: fill ? { type: ShadingType.CLEAR, color: "auto", fill } : undefined,
      margins: { top: 60, bottom: 60, left: 100, right: 100 },
      children: String(obj ? c.text : c).split("\n").map((ln) => new Paragraph({
        children: runs(ln, isHead ? { bold: true } : {}), spacing: { after: 0, line: 264 } })),
    });
  };
  return [new Table({
    width: { size: CONTENT_W, type: WidthType.DXA }, columnWidths: widths,
    rows: [new TableRow({ tableHeader: true, children: head.map((h, i) => cell(h, i, true)) }),
           ...rows.map((r) => new TableRow({ children: r.map((c, i) => cell(c, i, false)) }))],
  }), new Paragraph({ children: [], spacing: { after: 120 } })];
}

// reference list: "[n] text" with a hanging indent; numbering continues across refs blocks via `start`
function refs(items, start = 1) {
  return items.map((text, i) => new Paragraph({ children: runs(`[${start + i}]\t${text}`),
    tabStops: [{ type: "left", position: 600 }], indent: { left: 600, hanging: 600 },
    spacing: { after: 70, line: 276 } }));
}

function render(block) {
  switch (block.t) {
    case "h1": return [heading(block.text, 1)];
    case "h2": return [heading(block.text, 2)];
    case "h3": return [heading(block.text, 3)];
    case "p": return [para(block.text)];
    case "bullets": return bullets(block.items);
    case "numbered": return numbered(block.items, block.instance || 1);
    case "code": return code(block.lines);
    case "note": return box(block.title || "Ghi chú", block.lines, "note");
    case "info": return box(block.title || "Giải thích", block.lines, "info");
    case "ok": return box(block.title || "Kết luận", block.lines, "ok");
    case "table": return table(block.head, block.rows, block.widths);
    case "refs": return refs(block.items, block.start || 1);
    case "pagebreak": return [new Paragraph({ children: [new PageBreak()] })];
    default: throw new Error("unknown block " + block.t);
  }
}

// ------------------------------------------------------------------ document
function writeDoc({ title, shortTitle, description, blocks, outPath }) {
  const children = blocks.flatMap(render);
  const hstyle = (id, name, size, color, before, after, outlineLevel) => ({
    id, name, basedOn: "Normal", next: "Normal", quickFormat: true,
    run: { font: FONT, size, bold: true, color },
    paragraph: { spacing: { before, after }, keepNext: true, keepLines: true, outlineLevel } });
  const doc = new Document({
    creator: "IT5440", title, description: description || title,
    styles: {
      default: { document: { run: { font: FONT, size: 21 } } },
      paragraphStyles: [
        hstyle("Heading1", "Heading 1", 32, C.accent, 360, 160, 0),
        hstyle("Heading2", "Heading 2", 26, C.accent, 280, 120, 1),
        hstyle("Heading3", "Heading 3", 22, "404040", 200, 80, 2),
      ],
    },
    numbering: { config: [
      { reference: "bullets", levels: [
        { level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT,
          style: { paragraph: { indent: { left: 540, hanging: 270 } } } },
        { level: 1, format: LevelFormat.BULLET, text: "–", alignment: AlignmentType.LEFT,
          style: { paragraph: { indent: { left: 1000, hanging: 270 } } } }] },
      { reference: "numbers", levels: [
        { level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT,
          style: { paragraph: { indent: { left: 540, hanging: 320 } } } }] },
    ] },
    sections: [{
      properties: { page: { margin: { top: MARGIN, bottom: MARGIN, left: MARGIN, right: MARGIN } } },
      headers: { default: new Header({ children: [new Paragraph({ alignment: AlignmentType.RIGHT,
        children: [new TextRun({ text: shortTitle || title, font: FONT, size: 16, color: "808080" })] })] }) },
      footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [
        new TextRun({ children: ["Trang ", PageNumber.CURRENT, " / ", PageNumber.TOTAL_PAGES], font: FONT, size: 16,
                      color: "808080" })] })] }) },
      children,
    }],
  });
  // drop the ZIP's folder entries (Word has refused such files when opened through co-editing services)
  return Packer.toBuffer(doc)
    .then((buf) => JSZip.loadAsync(buf))
    .then(async (zip) => {
      const clean = new JSZip();               // zip.remove(folder) would also delete the folder's files
      for (const name of Object.keys(zip.files)) {
        if (!zip.files[name].dir) clean.file(name, await zip.files[name].async("nodebuffer"), { createFolders: false });
      }
      return clean.generateAsync({ type: "nodebuffer", compression: "DEFLATE" });
    })
    .then((buf) => { fs.writeFileSync(outPath, buf); return outPath; });
}

module.exports = { writeDoc };
