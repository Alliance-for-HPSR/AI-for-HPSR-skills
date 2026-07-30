// Build the Word companion for an argument map.
// Usage: node make_docx.js <data.json> <out.docx> [--image map.png]
// Requires the `docx` npm package (preinstalled in most Claude environments).
const fs = require('fs');
const {
  Document, Packer, Paragraph, TextRun, HeadingLevel, Table, TableRow, TableCell,
  WidthType, ImageRun, ExternalHyperlink, BorderStyle, AlignmentType, ShadingType,
} = require('docx');

const args = process.argv.slice(2);
const dataPath = args[0], outPath = args[1];
const imgIdx = args.indexOf('--image');
const imgPath = imgIdx > -1 ? args[imgIdx + 1] : null;
if (!dataPath || !outPath) { console.error('usage: node make_docx.js <data.json> <out.docx> [--image map.png]'); process.exit(1); }
const DATA = JSON.parse(fs.readFileSync(dataPath, 'utf8'));

const STANCE_COLOR = { pro: '0072B2', con: 'D55E00', bridge: 'E69F00' };
const STANCE_TINT = { pro: 'E3EEF6', con: 'F9E9DE', bridge: 'FBF1DC' };
const EVIDENCE_LABEL = { strong: 'Strong', moderate: 'Moderate', contested: 'Contested', emerging: 'Emerging', values: 'Values-based' };
const label = s => (DATA.labels && DATA.labels[s]) || ({ pro: 'Supports action', con: 'Resists action', bridge: 'Bridging' })[s];

function pngDims(buf) { // width/height from IHDR
  return { w: buf.readUInt32BE(16), h: buf.readUInt32BE(20) };
}
const para = (text, opts = {}) => new Paragraph({ children: [new TextRun({ text, ...opts.run })], ...opts.p });
const link = (text, url) => new ExternalHyperlink({ children: [new TextRun({ text, style: 'Hyperlink' })], link: url });

const TABLE_W = 9638; // A4 width minus default margins, DXA
function cell(children, width, fill) {
  return new TableCell({
    width: { size: width, type: WidthType.DXA },
    shading: fill ? { type: ShadingType.CLEAR, fill } : undefined,
    margins: { top: 60, bottom: 60, left: 80, right: 80 },
    children,
  });
}
function headerRow(cols, widths) {
  return new TableRow({
    tableHeader: true,
    children: cols.map((c, i) => cell([para(c, { run: { bold: true, size: 18 } })], widths[i], 'EFF2F5')),
  });
}

function stanceSection(stance) {
  const nodes = DATA.nodes.filter(n => n.stance === stance);
  if (!nodes.length) return [];
  const widths = [3300, 2300, 1200, 2838];
  const rows = [headerRow(['Argument', 'Who advances it', 'Evidence', 'Sources'], widths)];
  for (const n of nodes) {
    rows.push(new TableRow({
      children: [
        cell([para(n.title, { run: { bold: true, size: 19 } }), para(n.summary || '', { run: { size: 18 } })], widths[0], STANCE_TINT[stance]),
        cell([para(n.holders || '', { run: { size: 18 } })], widths[1]),
        cell([para(EVIDENCE_LABEL[n.evidence] || n.evidence || '', { run: { size: 18 } })], widths[2]),
        cell((n.sources || []).map(s => new Paragraph({
          children: [s.url ? link(s.label, s.url) : new TextRun({ text: s.label, size: 18 })],
        })), widths[3]),
      ],
    }));
  }
  return [
    new Paragraph({ text: `${label(stance)} (${nodes.length})`, heading: HeadingLevel.HEADING_1 }),
    new Table({ width: { size: TABLE_W, type: WidthType.DXA }, columnWidths: widths, rows }),
    para(''),
  ];
}

function structureAtAGlance() {
  const byId = Object.fromEntries(DATA.nodes.map(n => [n.id, n]));
  const counts = { pro: 0, con: 0, bridge: 0 };
  DATA.nodes.forEach(n => counts[n.stance]++);
  const out = [new Paragraph({ text: 'Structure at a glance', heading: HeadingLevel.HEADING_1 })];
  out.push(para(`${DATA.nodes.length} arguments: ${counts.pro} ${label('pro').toLowerCase()}, ${counts.con} ${label('con').toLowerCase()}, ${counts.bridge} bridging. ${(DATA.edges || []).length} mapped relationships.`));
  const rel = (type, verb) => {
    const es = (DATA.edges || []).filter(e => e.type === type);
    if (!es.length) return;
    out.push(para(type === 'bridges' ? 'Where the bridges land:' : `Direct ${verb}:`, { run: { bold: true } }));
    es.forEach(e => out.push(para(`•  "${byId[e.source].title}" ${verb} "${byId[e.target].title}"${e.note ? ` — ${e.note}` : ''}`, { run: { size: 19 } })));
  };
  rel('counters', 'counters');
  rel('bridges', 'bridges to');
  return out;
}

const children = [
  new Paragraph({ text: DATA.title, heading: HeadingLevel.TITLE }),
  para(DATA.question || '', { run: { size: 24, italics: true } }),
  para([DATA.context, DATA.date ? `Generated ${DATA.date}` : null].filter(Boolean).join(' · '), { run: { size: 18, color: '666666' } }),
  para(''),
];

if (imgPath && fs.existsSync(imgPath)) {
  const buf = fs.readFileSync(imgPath);
  const { w, h } = pngDims(buf);
  const width = 620; // px, fits A4 text block
  children.push(new Paragraph({
    alignment: AlignmentType.CENTER,
    children: [new ImageRun({ type: 'png', data: buf, transformation: { width, height: Math.round(h * width / w) } })],
  }));
  children.push(para('Static view of the interactive map. Open the HTML version to explore stakeholder perspectives, filters, and full sources. Equal node size shows structure, not equal weight or evidence — see the evidence grade on each argument.', { run: { size: 16, italics: true, color: '666666' }, p: { alignment: AlignmentType.CENTER } }));
  children.push(para(''));
}

if ((DATA.structure_summary || []).length) {
  children.push(new Paragraph({ text: 'How this debate hangs together', heading: HeadingLevel.HEADING_1 }));
  DATA.structure_summary.forEach(p => children.push(para(p)));
}

children.push(...structureAtAGlance());
children.push(...stanceSection('pro'), ...stanceSection('con'), ...stanceSection('bridge'));

// Method & audit trail
children.push(new Paragraph({ text: 'Method and audit trail', heading: HeadingLevel.HEADING_1 }));
if (DATA.methods_note) children.push(para(DATA.methods_note, { run: { size: 18 } }));

// Defensibility stamp — the report's seven-question test
const defRows = [
  ['Purpose', DATA.purpose],
  ['Framing', DATA.question ? `"${DATA.question}"${DATA.context ? ' — ' + DATA.context : ''}` : null],
  ['Evidence', `Every argument cites a source (${DATA.nodes.length} arguments, ${[...new Set(DATA.nodes.flatMap(n => (n.sources||[]).map(s => s.url||s.label)))].length} unique sources).`],
  ['Interpretation', 'Argument selection, edges and persona weights are analytical judgement.'],
  ['Balance', DATA.balance_note],
  ['Oversight', DATA.verification_level || null],
  ['Accountability', DATA.accountable],
].filter(r => r[1]);
if (defRows.length) {
  children.push(new Paragraph({ text: 'Defensibility', heading: HeadingLevel.HEADING_2 }));
  const dw = [1800, 7838];
  children.push(new Table({ width: { size: TABLE_W, type: WidthType.DXA }, columnWidths: dw,
    rows: defRows.map(r => new TableRow({ children: [
      cell([para(r[0], { run: { bold: true, size: 18 } })], dw[0], 'EFF2F5'),
      cell([para(String(r[1]), { run: { size: 18 } })], dw[1]),
    ] })) }));
  children.push(para(''));
}
const log = DATA.search_log || [];
if (log.length) {
  children.push(new Paragraph({ text: 'Searches run', heading: HeadingLevel.HEADING_2 }));
  const lw = [1100, 1900, 3600, 3038];
  const rows = [headerRow(['Date', 'Where', 'Query', 'Notes'], lw)];
  log.forEach(s => rows.push(new TableRow({
    children: [
      cell([para(s.date || '', { run: { size: 17 } })], lw[0]),
      cell([para(s.tool || '', { run: { size: 17 } })], lw[1]),
      cell([para(s.query || '', { run: { size: 17 } })], lw[2]),
      cell([para(s.note || '', { run: { size: 17 } })], lw[3]),
    ],
  })));
  children.push(new Table({ width: { size: TABLE_W, type: WidthType.DXA }, columnWidths: lw, rows }));
}
// Unique sources
const seen = new Map();
DATA.nodes.forEach(n => (n.sources || []).forEach(s => { const k = s.url || s.label; if (!seen.has(k)) seen.set(k, s); }));
if (seen.size) {
  children.push(new Paragraph({ text: 'Sources', heading: HeadingLevel.HEADING_2 }));
  [...seen.values()].forEach(s => children.push(new Paragraph({
    children: [new TextRun({ text: '•  ', size: 18 }), s.url ? link(s.label, s.url) : new TextRun({ text: s.label, size: 18 })],
  })));
}

const doc = new Document({
  styles: { default: { document: { run: { font: 'Aptos', size: 20 } } } },
  sections: [{ children }],
});
Packer.toBuffer(doc).then(buf => {
  fs.writeFileSync(outPath, buf);
  console.log(`wrote ${outPath} (${buf.length} bytes)`);
});
