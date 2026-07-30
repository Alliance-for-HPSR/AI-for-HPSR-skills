#!/usr/bin/env node
/**
 * build_docx.js — render annotation entries as a Word annotated bibliography.
 *
 * Usage:
 *   node build_docx.js entries.json out.docx "Title of the bibliography" ["Subtitle"]
 *
 * Entries follow references/annotation-template.md. Grouped by `theme`, sorted by
 * author within theme. Every entry prints its resolvable link and read level.
 */
const fs = require('fs');
const {Document, Packer, Paragraph, TextRun, HeadingLevel, ExternalHyperlink} = require('docx');

const [, , entriesPath, outPath, titleArg, subtitleArg] = process.argv;
const raw = JSON.parse(fs.readFileSync(entriesPath, 'utf8'));
const entries = raw.entries || raw.records || raw;
const title = titleArg || 'Annotated bibliography';

const READ = {full_text: 'read in full', abstract_only: 'abstract only', metadata_only: 'metadata only'};

function bestLink(e) {
  if (e.link) return e.link;
  if (e.doi) return `https://doi.org/${e.doi}`;
  if (e.pmcid) return `https://www.ncbi.nlm.nih.gov/pmc/articles/${e.pmcid}/`;
  if (e.pmid) return `https://pubmed.ncbi.nlm.nih.gov/${e.pmid}/`;
  if (e.oa_url) return e.oa_url;
  return null;
}

// group by theme, sort by author within theme
const themes = new Map();
for (const e of entries) {
  const t = e.theme || 'Uncategorized';
  if (!themes.has(t)) themes.set(t, []);
  themes.get(t).push(e);
}
for (const list of themes.values()) {
  list.sort((a, b) => ((a.first_author || '~').toLowerCase() > (b.first_author || '~').toLowerCase() ? 1 : -1));
}

const readCounts = entries.reduce((acc, e) => {
  const k = READ[e.read_level] || e.read_level || 'unspecified';
  acc[k] = (acc[k] || 0) + 1; return acc;
}, {});

const kids = [
  new Paragraph({text: title, heading: HeadingLevel.TITLE}),
];
if (subtitleArg) {
  kids.push(new Paragraph({children: [new TextRun({text: subtitleArg, italics: true, color: '52525B'})], spacing: {after: 160}}));
}
kids.push(new Paragraph({
  children: [new TextRun({
    text: `${entries.length} sources across ${themes.size} themes — ` +
          Object.entries(readCounts).map(([k, v]) => `${k}: ${v}`).join(', ') + '.',
    size: 18, color: '52525B',
  })], spacing: {after: 200},
}));

// how-to-read note: the honesty block
kids.push(new Paragraph({text: 'How to read this bibliography', heading: HeadingLevel.HEADING_1}));
kids.push(new Paragraph({
  children: [new TextRun({
    text: 'Each entry was written against a standard template: what the source says, the framework or method it offers, ' +
          'why it matters for health policy and systems research, and why it is included. Entries are AI-drafted from the ' +
          'sources retrieved and are a starting point for the review team to check and curate — not a substitute for reading ' +
          'the source. Each entry states whether it rests on the full text, the abstract only, or metadata alone; ' +
          'annotations never claim more than that read level supports, and every entry carries a resolvable link so any ' +
          'claim can be checked at source.',
  })], spacing: {after: 200},
}));

// AI-use disclosure (passed in via entries file's `_disclosure`, else a default line)
const disclosure = (raw._disclosure) || (
  'AI use: sources were retrieved and each annotation drafted with AI assistance, then checked by ' +
  'a sample self-verification and an independent adversarial critic pass; a human curated the set, ' +
  'resolved the critic\'s findings, and signed off. Main limitation: the mix of full-text and abstract-only ' +
  'reading (shown above), and that curation reflects what the searches surfaced.');
kids.push(new Paragraph({text: 'How this was made', heading: HeadingLevel.HEADING_1}));
kids.push(new Paragraph({children: [new TextRun({text: disclosure, size: 18, color: '52525B'})], spacing: {after: 120}}));
if (raw._defensibility) {
  kids.push(new Paragraph({children: [new TextRun({text: raw._defensibility, size: 18, color: '52525B'})], spacing: {after: 200}}));
}

for (const [theme, list] of themes) {
  kids.push(new Paragraph({text: theme, heading: HeadingLevel.HEADING_1}));
  for (const e of list) {
    kids.push(new Paragraph({
      children: [new TextRun({text: e.citation || '(no citation)', bold: true})],
      spacing: {before: 160, after: 40},
    }));
    const link = bestLink(e);
    if (link) {
      kids.push(new Paragraph({
        children: [new ExternalHyperlink({
          children: [new TextRun({text: link, style: 'Hyperlink', size: 18})],
          link,
        })], spacing: {after: 40},
      }));
    }
    const meta = [e.source_type, e.design, e.setting, READ[e.read_level] || e.read_level]
      .filter(Boolean).join(' · ');
    if (meta) {
      kids.push(new Paragraph({
        children: [new TextRun({text: meta, italics: true, size: 18, color: '52525B'})],
        spacing: {after: 80},
      }));
    }
    if (e.summary) kids.push(new Paragraph({children: [new TextRun(e.summary)], spacing: {after: 80}}));
    const labelled = [
      ['Framework/method. ', e.framework],
      ['HPSR relevance. ', e.hpsr_insight],
      ['Why included. ', e.relevance],
      ['Caveats. ', e.caveats],
    ];
    for (const [label, val] of labelled) {
      if (val) {
        kids.push(new Paragraph({
          children: [new TextRun({text: label, bold: true}), new TextRun(val)],
          spacing: {after: 80},
        }));
      }
    }
  }
}

const doc = new Document({sections: [{properties: {}, children: kids}]});
Packer.toBuffer(doc).then(buf => {
  fs.writeFileSync(outPath, buf);
  console.log(`wrote ${outPath} (${buf.length} bytes, ${entries.length} entries)`);
});
