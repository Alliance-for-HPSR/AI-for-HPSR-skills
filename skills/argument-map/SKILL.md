---
name: argument-map
description: >-
  Build an interactive, research-grounded argument map of a policy debate —
  every significant position as a node (supports action / resists action /
  bridging), connected by supports/counters/bridges edges, viewable through
  stakeholder personas, with every argument cited to real sources. Inspired by
  RootCause's Argument Chess but grounded: arguments are researched via web
  search and the literature (Europe PMC), not just generated. Use this whenever
  the user wants to map a debate, controversy, or contested policy question —
  "map the arguments about X", "who argues what on Y", "argument map",
  "landscape of positions", "what are both sides saying", "help me prepare for
  a contested discussion/consultation", "find the bridging arguments" — even if
  they don't say "map". Tuned for health policy and systems (HPSR) debates but
  works for any policy topic. Not for a pros/cons list in chat (just answer),
  and not for a full evidence review of "does X work" (use hpsr-rapid-review;
  the two compose well).
---

# Argument map

Turn a contested policy question into an interactive map: every significant
position a node, every node sourced, edges showing what supports, counters, or
bridges what, and persona views showing how the debate looks to different
stakeholders. The output is a single self-contained HTML file.

**Read `references/mapping-method.md` before doing the intellectual work** — it
covers what makes a good node, sourcing rules, edge discipline, personas, and
the quality bar. This file covers the workflow.

## Lineage: the AI-for-HPSR report

This skill is the grounded implementation of the argument-mapping aid the
Alliance/WHO *AI for HPSR* report describes (its Box 2.7.C, under "scouting the
policy landscape"). It is built to answer that report's named failure modes:
**fluency is not accuracy** (the verification ladder, keyed like the report's
to stakes/autonomy/audience), **visibility bias** (country-media-first
sourcing; the missing-voices critic), **manufactured consensus** (bridges must
be real — see the manufactured-bridge check in verification.md), and the
report's insistence on a **defensibility stamp** (purpose, framing, evidence,
interpretation, oversight, accountability — carried on every map). Treat those
as the skill's acceptance criteria, not decoration.

One structural hazard is specific to node maps and worth naming here: **false
symmetry**. Equal-size nodes imply the sides are equally evidenced and equally
held when they often are not. Never pad a thin side to look balanced, grade
evidence honestly, and set `balance_note` whenever the camps are lopsided — the
map carries a standing "equal size is not equal weight" caveat, but the specific
asymmetry is yours to name. See `references/mapping-method.md`.

## Honesty stance (non-negotiable)

The maps that inspired this skill are pure AI synthesis and say so. This skill's
maps are better-grounded — every argument cites a real source — but the
*structure* (decomposition, edges, weights) is still analytical judgement. Every
map ships with a methods note saying what was searched, when, and which layers
are interpretive. Never present a map as a definitive or exhaustive analysis,
and never invent a source (an unsourced node gets flagged, not padded).

## Workflow

### 0. Scope gate (before any research)

One AskUserQuestion round, then start. It covers, compactly:

1. **Framing question.** An argument map needs a *directional* question
   ("Should X be adopted/increased/rolled back?") because stances are defined
   relative to it — the same evidence base produces structurally different maps
   under different framings. Propose the framing you'd recommend (usually the
   live policy question actually being contested) plus 1–2 alternatives.
2. **Source layers.** Recommend a set based on the question rather than
   offering a flat menu (see `references/media-sources.md`): country online
   media (on by default for country-anchored debates), peer-reviewed literature
   via Europe PMC (on by default), grey literature / agency reports (on for
   policy debates), Bluesky/Reddit (off unless the user wants the social layer —
   flag its skew), TikTok/Reels (explain the access reality; don't offer as a
   default).
3. **User-provided context.** Ask whether they have material to feed in
   directly: documents, consultation submissions, a prior evidence review (e.g.
   an hpsr-rapid-review output), known actors or arguments the map must not
   miss, or files in a connected folder. User-provided documents are
   first-class sources — log them in the search log as `tool: "user-provided"`
   and cite them on nodes like any other source.
4. **Purpose and accountability.** Capture, in one line each, the
   *purpose* the map serves and who is *accountable* for it — a named
   person or institution answerable for the claims. The parent AI-for-HPSR
   report insists a named person stays responsible; these populate the
   map's defensibility stamp. When unattended and no owner is knowable, say
   so rather than inventing one.
5. **Verification depth.** Offer the ladder from
   `references/verification.md` with honest cost signals: L1 structural
   (scripts only), L2 standard — the default — (adds a fresh-context citation
   audit of load-bearing nodes, ~30–50% more cost), L3 audit-grade (every
   source audited + steelman review + missing-voices critic, ~2× cost — for
   maps that travel with a publication). Record the choice; the methods note
   must declare what ran.

When unattended, apply the defaults, state the assumptions prominently, and
carry on. Record the agreed scope in the map's `methods_note`.

### 1. Log every search as you run it

Keep a running `search_log` array from the first query onward — reconstruction
at the end always loses entries. One entry per search: `{"date": "YYYY-MM-DD",
"tool": "WebSearch | GDELT | Europe PMC | Bluesky | user-provided | …",
"query": "verbatim query (note domain restrictions/filters)", "note": "what it
yielded or why it failed"}`. Log failed and rate-limited attempts too — a
declared dead end is part of the coverage story. This log ships inside the map
(the viewer's "Sources & search log" panel) so any reader can audit what was
searched and follow every source back to the original.

### 2. Research the debate (before any map-building)

This is a research task first. Work outward:

1. **Who is arguing?** Web-search the debate: position papers, editorials,
   consultation responses, agency reports (WHO/IRIS, government sites),
   parliamentary/WHA records, quality journalism. Collect the *actors* and the
   *documents where they argue*. For debates anchored in a specific country,
   **prioritise that country's own media**: `scripts/media_search.py gdelt`
   searches online news filterable by source country and language (free), and
   `references/media-sources.md` covers the full media/social layer — including
   Bluesky (free API), what TikTok/Reels access really requires, and the
   representativeness caveats each layer must carry into the methods note.
2. **What does the evidence say?** For empirical claims, search Europe PMC
   (free REST API — see mapping-method.md) for reviews and key studies. If the
   user needs real evidence depth on a sub-question, offer to run the
   hpsr-rapid-review skill and feed its included studies in as sources.
3. **Deliberately search the other side(s).** After a first pass, search
   specifically for the positions you have fewest of ("arguments against X",
   "criticism of X", opposing actors by name). Research left to itself
   overweights whoever publishes most in English — say so in the methods note
   if the imbalance persists.

Keep a running list of candidate arguments with their sources as you go. A
solid map draws on 15–40 sources. Track every source URL; you will need them.

### 3. Build the map data

Distil the research into `data.json` following the schema below and the craft
rules in `references/mapping-method.md` (node quality, steelmanning, stance
discipline, bridges, edges, evidence grading). Design personas from the
debate's actual stakeholders, starting from `references/personas-hpsr.md` for
health debates.

```json
{
  "title": "Short map title",
  "question": "Should …?",
  "date": "YYYY-MM-DD",
  "context": "One line: scope, geography, audience",
  "purpose": "One line: the research/policy purpose this map serves",
  "accountable": "Named person or institution answerable for this map",
  "verification_level": "e.g. L2 standard: link check + citation audit of load-bearing nodes (7/8 supported, 1 partial)",
  "balance_note": "Optional but required when the camps are lopsided: one or two sentences naming the asymmetry (e.g. 'The pro side rests on strong empirical evidence; the con side is mostly contested or values-based claims — equal node sizes do not imply equal evidential weight').",
  "methods_note": "Built with AI-assisted research on <date>: N web sources and M literature sources; arguments cited to real documents; structure, edges and persona weights are analytical judgement. A thinking tool, not a definitive analysis.",
  "labels": { "pro": "Supports adoption", "con": "Resists adoption", "bridge": "Bridging" },
  "search_log": [
    { "date": "YYYY-MM-DD", "tool": "WebSearch", "query": "verbatim query", "note": "what it yielded" }
  ],
  "structure_summary": [ "Paragraph 1…", "Paragraph 2…" ],
  "personas": [
    { "id": "minister-health", "name": "Minister of health",
      "description": "One sentence on what they optimise for.",
      "weights": { "n1": 0.9, "n2": 0.3 } }
  ],
  "nodes": [
    { "id": "n1", "stance": "pro",
      "title": "One-line claim as its proponents would state it",
      "summary": "A short paragraph steelmanning the argument, in plain prose.",
      "holders": "Who actually advances this (real actor types/names per sources)",
      "evidence": "strong|moderate|emerging|contested|values",
      "sources": [ { "label": "Author/Org (year), Title", "url": "https://…" } ] }
  ],
  "edges": [
    { "source": "n1", "target": "n4", "type": "counters", "note": "optional: why" }
  ]
}
```

`labels` customises the stance wording to the framing question (e.g. "Supports
regulation" / "Resists regulation") — always set them; the defaults are generic.

### 4. Build and validate the HTML

```
python scripts/build_map.py data.json --out <topic>-argument-map.html --csv <topic>-sources.csv
```

The script validates (unique ids, known stances/edge types, edge endpoints,
persona weights in [0,1], search_log entries) and warns on quality smells
(unsourced nodes, orphan nodes, no bridges, too few nodes, missing search log).
`--csv` exports the source table — every unique source with its URL and the
arguments citing it — as a spreadsheet-friendly companion file; deliver it
alongside the map. Fix errors; take warnings seriously — they
encode the quality bar. Then open the built file's data or render it headlessly
to confirm it loads without console errors.

### 5. Verify at the agreed level

Run the verification ladder chosen at the scope gate — the full protocol is in
`references/verification.md`. In brief: L1 always
(`python scripts/verify_map.py data.json --links --render <map>.html`), which
also emits the computed facts the structure_summary must not contradict; L2
adds fresh-context subagent citation audits of load-bearing nodes, with
verdicts written into the data (`"verified"` on each source — the viewer
displays them); L3 audits everything and adds the steelman review and
missing-voices critic, shipping the report as an annex. Whatever ran, declare
it in the methods note — including "unverified" if that's the truth. Then walk
the map once from each camp's perspective per the quality bar in
mapping-method.md.

### 6. Write the structure summary

Before delivering, write 3–5 paragraphs of `structure_summary` into the data:
not a restatement of the arguments but an account of *how the structure hangs
together* — which node is most attacked, where the camps talk past each other,
whether any actor group splits internally, what the bridges collectively imply,
and (if a companion framing exists) what the reframe changed. This is the
analytical payoff a reader can't get from staring at nodes. It appears in the
interactive map (Summary link in the footer; card at the top of the mobile list
view) and anchors the Word companion. The validator warns if it's missing.

### 7. Deliver — three files by default

1. **The interactive HTML map** (SendUserFile; also persist as a Cowork
   artifact if a desktop is connected — maps are revisit-by-nature).
2. **A Word companion** for circulating and printing: static image + summary +
   argument tables + audit trail. Capture the image, then build the doc:
   ```
   node scripts/snapshot.js <map>.html map.png        # needs playwright+chromium
   node scripts/make_docx.js data.json <topic>-argument-map.docx --image map.png
   ```
   make_docx.js needs the `docx` npm package (preinstalled in Claude
   environments). It embeds the summary, a generated "structure at a glance"
   (counts, counters, bridge landings), per-stance argument tables with linked
   sources, and the search log. If no headless browser is available, build the
   doc without `--image` and say so. Read the docx skill before hand-editing
   the output further.
3. **The sources CSV** from build_map.py `--csv`.

In the accompanying message, note anything the map is honest about: missing
voices, unsourced-and-flagged nodes, where the centre of gravity seemed to be.
Offer (don't auto-produce) a deeper memo on the bridging arguments if the user
has an advocacy or briefing use in mind.

## Visual identity

The viewer is **deliberately unbranded** — neutral typography and chrome, with
stance colours from the Okabe-Ito colourblind-safe palette: blue circles =
supports action, orange squares = resists, amber diamonds = bridging (colour
plus shape, so the encoding survives colour-blindness and grayscale). This is a
design decision, not an oversight: the skill is meant to be shareable alongside
reports so that *other people* can run it, and maps produced by third parties
must not look like an institutional product of the skill's authors. Do not
apply organisational branding (e.g. the alliance-brand skill) to the map
itself, even when other deliverables in the same task are branded; a companion
memo or report chapter can carry the branding instead.

## Costs and data sources (if the user asks)

Everything this skill uses is free: web search, Europe PMC, agency
repositories, GDELT country-news search, Bluesky's public API. It never
scrapes platforms. The honest tiering — including the application-gated
researcher routes for TikTok and Meta content, and why X is effectively
paid — is in `references/media-sources.md`; point the user there rather than
improvising.
