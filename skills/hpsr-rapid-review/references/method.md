# HPSR rapid-review method

Everything here is grounded in the field's canonical guide: **Tricco AC,
Langlois EV, Straus SE (eds). *Rapid reviews to strengthen health policy and
systems: a practical guide.* Geneva: World Health Organization; 2017. Licence:
CC BY-NC-SA 3.0 IGO.** Cite it in the output as the methodological basis. The
full guide is bundled at `references/rapid-review-guide-who-2017.pdf` — open it
when a review needs more depth than this distillation (e.g. the worked
two-stage examples in Ch. 4, the IT/tooling table in Ch. 2, or the
engagement guidance in Ch. 5). See `references/SOURCES.md` for attribution.

## The load-bearing idea

A rapid review is **not** a comprehensive systematic review, and it is not
"deep research over a database." It is a review that *deliberately streamlines
or omits systematic-review steps to meet a decision-maker's timeline* — and
whose credibility depends entirely on **stating which shortcuts were taken and
what they cost**. If the report doesn't declare its shortcuts, it isn't a rapid
review; it's just an unaccountable summary. Make the shortcuts explicit at
every stage and carry them into the limitations section.

The guide names four ways to expedite, usable alone or together: **intensify /
parallelize** work across reviewers; **shortcut** (reduce or omit steps);
**automate** steps (screening, extraction); and **narrow scope**. Ranking-then-
screening with a model that orders records by "eligibility potential" is
explicitly considered *safe for live reviews* by the guide — that warrant is
what licenses Claude to prioritize and screen here, provided the human stays in
the loop at the gates below.

## Two human gates (the two-stage process)

The guide's recommended structure for broad policy questions is a **two-stage
review** with three points of stakeholder discussion: to *initiate* (agree the
question), to *tailor* (refine/narrow after seeing what literature exists), and
to *interpret* (sense-check findings). Mirror this with two hard stops:

- **Gate 1 — after framing (before searching):** confirm the question, scope,
  inclusion/exclusion criteria, and the declared shortcuts with the user.
- **Gate 2 — after the evidence map (before deep synthesis):** show the ranked
  map of what was found and get the user's call on the final focus and which
  studies to read in full.

Default to pausing at both. Only run straight through if the user explicitly
asks for an unattended first pass, and label the result accordingly.

## Stage-by-stage

### 1. Frame the question
Rapid reviews are commissioned to answer a decision-maker's question, so the
single most effective move is to **narrow scope** — limit the number of
questions, interventions, and outcomes. Refine the plain-language question
iteratively.

PICO (population, intervention, comparator, outcome) is the default frame, and
the guide notes it *can generally be adapted* — but HPSR questions often go
beyond "what works" to "**how, for whom, in what settings, and why**", which
PICO fits poorly. Offer the frame that suits the question:
- **PICO / PICOTS** — effect-of-intervention questions.
- **SPICE** (Setting, Perspective, Intervention, Comparison, Evaluation) or
  **ECLIPSE** — service, policy, and management questions.
- **Realist framing** ("what works for whom under what circumstances") — when
  the question is about mechanisms, implementation, scalability, or
  sustainability. These usually need qualitative or mixed-methods synthesis.

Record the frame and the criteria; they become the protocol.

### 2. Build and record the search
Document the exact search strategy so it is reproducible (PRISMA expects the
full strategy for at least one database). Use **two complementary sources** and
dedupe across them — this is the main defence against HPSR's coverage gaps:

- **Europe PMC** (`scripts/epmc.py`) — the biomedical core. It ingests *all* of
  PubMed/MEDLINE and extends it, so there is no reason to search PubMed
  separately for coverage; searching PubMed as well only re-covers the same
  corpus. Europe PMC also searches full text across the OA subset and returns
  OA/full-text flags.
- **OpenAlex** (`scripts/openalex.py`) — the coverage extension. It indexes far
  more of the non-MEDLINE literature HPSR relies on (health-policy, development,
  public-administration, and LMIC/regional journals). **Runs keyless by default**
  (~100 searches/day without a key — enough for a rapid review); a free key
  (`OPENALEX_API_KEY`, set in your own shell, never pasted into chat) raises that
  to ~1,000/day only if you hit the limit. Log every executed search with `--log`
  so the appendix is auto-recorded.

Run the same conceptual query against both, then `scripts/merge.py` dedupes by
DOI/PMID/title and reports how many studies each source contributed uniquely —
that number is the evidence for the coverage statement in the report. NCBI
E-utilities (`scripts/mesh_lookup.py`) is kept only for MeSH precision and
ID resolution, not as a third coverage source.

Legitimate rapid-review search shortcuts, all of which must be declared:
- limit by **date, language, geography, or study design**;
- **layered search** — find existing systematic reviews first, then update with
  recent primary studies (fast and often sufficient);
- **snowballing** — scan reference lists of key included studies;
- an optional **grey-literature** layer — targeted, site-scoped searching of key
  HPSR sources (reports, policy documents, evaluations) via
  `references/grey-literature.md` and `scripts/greylit.py`. Opt-in; strengthens
  coverage where the topic is policy- or implementation-facing.
- optional **arXiv** (`scripts/arxiv.py`) for questions with an AI / ML /
  computational angle — preprints that biomedical databases miss. Flag them as
  preprints (not peer-reviewed) and weight confidence accordingly, like grey lit.
- optional **GIM** (`scripts/gim.py`, browser-driven) for LMIC/regional coverage.
  Recommend sources by topic at Gate 1 rather than offering a flat menu
  (`references/scope.md`).
- **Google Scholar** (`scripts/scholar.py`, browser-driven) — **off by default,
  opt-in and user-owned** (no API; its terms prohibit automated querying). In
  benchmarking it was the largest single source of literature that database-only
  search missed, so when the user opts in, treat it seriously, not as a
  last-resort fallback: drive it in the user's own browser at low volume, and if
  Google shows a CAPTCHA, hand it to the user (never solve it) — the same posture
  Publish or Perish takes. See README "Access, terms of service, and ethics".

**The browser is a retrieval channel of first resort, not a patch for blocked
servers.** "No API" must not mean "not searched": any high-value source a human
would open in a browser (Scholar, GIM, institutional sites, paywalled full text
the user has access to) is searched and read in the browser too.

**Pagination stopping rule (browser sources).** Depth is a decision with a
stopping criterion, not "page 1". Continue to the next page while the current page
yields ≥1 screen-eligible record; stop after 2 consecutive pages below that
threshold; record the last page reached per query in the search log and declare
the rule in the methods.

**Language.** Do not default to English — that excludes the non-English HPSR
evidence base. Default to no language restriction; where other languages are in
scope, translate the key concepts (preferring DeCS/MeSH multilingual descriptors
over free translation), run parallel searches per language, and flag machine-
translated terms and machine-read non-English studies. See `references/language.md`.

For MeSH precision or an authoritative PubMed match, fall back to NCBI
E-utilities (`scripts/mesh_lookup.py`) to expand a concept into MeSH terms, then
fold them into the Europe PMC query. Keep queries auditable — save each one.

### 3. Retrieve and map
Pull records from both sources (`epmc.py search`, `openalex.py search`), then
`merge.py` to get one deduped set plus a `coverage` block. Produce an
**evidence map**: counts by year, study/publication type, source provenance
(Europe PMC / OpenAlex / both), read route, and substantive sub-theme. Surface
the coverage numbers here — especially what OpenAlex added that Europe PMC
missed. This map is the Gate 2 artefact — the empirical basis for narrowing,
not a polished output.

### 4. Screen and prioritize
Apply the inclusion criteria to titles/abstracts. Two rules from the guide:
- **Aim for the key studies, not exhaustiveness.** Reproducibility studies show
  even rigorous dual-reviewer SRs miss eligible studies (12%–34% in one case)
  yet reach comparable conclusions — capturing the pivotal evidence matters
  more than total recall under time pressure.
- **Never screen on results.** Do not exclude a study for negative or
  inconvenient findings; eligibility is about scope and design only.

Rank remaining records by relevance to the question, then recency, study
design/appropriateness, citation weight, and full-text availability. Keep a
**decision log** of borderline calls so criteria are applied consistently.

On reviewer independence: the guide's rapid-review norm is single-reviewer
screening with a second reviewer verifying a sample, and it recommends dual
screening to minimize selection bias. With an LLM in the loop, "two agents"
only counts as dual screening if the passes are **genuinely differentiated**
(framing, information, or model) — two identical passes have correlated errors
and inflate agreement without adding independence. The full protocol (rigorous
dual-pass + arbiter + human verification, or fast single-pass + verification)
is in `references/screening-protocol.md`, with `scripts/screen_util.py` for
agreement, Cohen's kappa, and the human review sample. Be honest about the cost:
single-reviewer screening misses ~8–20% more eligible studies than dual —
state this in limitations.

### 5. Read and extract
`epmc.py batch` attaches full text for OA articles and labels every record:
`full_text`, `abstract_only`, or `metadata_only`. **The synthesis must never
imply a paper was read in full when only its abstract was available** — the
read level travels with every claim. Then extract each included study into a
structured, source-backed table (`references/extraction.md`) and export it with
`scripts/extract.py` — for "how big" questions the `effect_size` field is
mandatory (pull the actual numbers, not a direction).

### 6. Appraise — design-appropriately
Do critical appraisal (the guide says most rapid reviews do, at least
selectively); it may be skipped only if the review is purely scoping. HPSR
evidence is mostly qualitative, mixed-methods, case studies, and policy
analyses, so **an RCT-at-the-top hierarchy is the wrong lens.** Use
design-specific signals:
- quantitative effect studies → risk-of-bias tools for internal validity;
- qualitative studies → rigour, coherence, adequacy, relevance;
- reviews → whether methods were systematic and current.

**Name the validated instrument** for each design and record the domain
judgements — RoB 2 (RCTs), ROBINS-I (observational), AMSTAR-2 (reviews), CASP
(qualitative), QUADAS-2 (diagnostic), MMAT (mixed), CHEC/Drummond (economic); see
`references/appraisal.md`. "Appraised with ROBINS-I", not "assessed for bias".
**Drop or explicitly flag retracted studies** (`is_retracted`) — never appraise a
retracted study as live evidence.

**Preprints** (flagged `is_preprint` from any source — arXiv for computational
work, and medRxiv / bioRxiv / Research Square etc. which arrive via Europe PMC's
`PPR` source and OpenAlex) are **not peer-reviewed**: weight their confidence down
accordingly, like grey literature on the credibility axis, and say so. arXiv is
only the AI/computational corpus; health and policy preprints come through Europe
PMC/OpenAlex, not arXiv.

For confidence, keep two levels distinct. **Study-level** appraisal (this stage)
judges each study. **Finding-level** confidence comes after synthesis (stage 8):
**GRADE** rates certainty for effect questions but needs trials and a
meta-analytic estimate — often absent in HPSR — while **GRADE-CERQual** handles
the qualitative findings that dominate HPSR. Don't conflate the two levels.

### 7. Synthesize
**Narrative synthesis** is the default (nearly all rapid reviews use it).
Hard rules:
- **Quantify effect sizes** for "how big / at what levels" questions. Report the
  actual numbers from the extraction table (price elasticities, % changes,
  pass-through, ORs/RRs with CIs) and the range across studies with *why* it
  varies. A synthesis that says only "reduces consumption" or "it varies" has not
  answered an effect-size question.
- **No vote-counting** (tallying studies for/against) — it misleads.
- **Absence of evidence ≠ evidence of absence.** If there's no pooled effect,
  say there may simply be too little or too weak evidence, not that the thing
  doesn't work.
- Discuss **heterogeneity** — why studies differ (populations, interventions,
  settings, design, quality).
- **Guard against false coherence** (the AI-for-HPSR manual's central synthesis
  risk). AI-generated synthesis tends to make an evidence base look more
  coherent and more transferable than it is — models overgeneralize scientific
  findings at rates well above human summarizers. So: preserve disagreement,
  context, and uncertainty rather than smoothing them away; don't let a *count*
  of studies stand in for strength; **actively seek deviant and contradictory
  cases**; and **verify each claim against its source before drafting**, because
  contextual drift enters during drafting, not just at final editing.
- State **conclusions** grounded in what the evidence supports, and discuss the
  limitations arising from the methodological shortcuts.

### 8. Assess confidence (CERQual)
For qualitative/mixed findings, assess the four GRADE-CERQual components per
finding and **assign an overall confidence rating** with per-component reasoning,
following `references/cerqual.md`. This operates at the **finding** level (not
study level). The skill assigns the rating — a deliberate step beyond the
manual's prepare-only stance (Box 3.6.G) — keeping it transparent, evidence-
anchored, and reviewable so the team can adjust it.

### 9. Consider generalization
A distinct, **human-owned** judgement (manual §3.6.2), kept separate from
synthesis. A recurring pattern across studies is not a transferable finding.
For each key finding, lay out for the user whether it likely travels — via a
shared mechanism, comparable context/institutions/political economy, or whether
it is highly context-specific — rather than asserting transferability. The skill
organizes and presents the contextual conditions; the user judges generalization.

### 10. Report — produce a document
Always deliver a report **file — a Word `.docx`** (Alliance/WHO deliverables are
Word documents people edit and track-change), not just a chat reply. Generate and
embed the auditable artifacts: the PRISMA flow diagram + record accounting
(`scripts/prisma.py`, from `merged.json` + the screening log) and the reference
list of included studies (`scripts/refs.py`). Follow `references/report-template.md`;
use the PRISMA checklist as a reporting scaffold; tailor to the knowledge user
and lead with what a decision-maker needs. The document must carry the
**PRISMA diagram with exclusion reasons**, the **reference list**, a **search
appendix** (verbatim queries + record accounting), and an **AI-use disclosure**
(which steps were AI-supported, what the human checked, validation-sample sizes,
residual uncertainty), in the spirit of PRISMA-trAIce and RAISE. Deliver with
`present_files`.

## Standing limitations to surface every time
1. **Coverage.** PubMed/PMC systematically under-index HPSR — much of the field
   lives in grey literature, non-indexed journals, and LMIC-based journals that
   never enter MEDLINE. Searching Europe PMC **and** OpenAlex widens the net
   well beyond a MEDLINE-only search (report the OpenAlex-unique count as
   evidence), and the optional grey-literature layer reaches reports and policy
   documents. A residual gap still remains — locally-indexed journals and
   documents indexed nowhere. State what was and wasn't searched, and note that
   input from local experts would extend it further.
2. **Full text.** Only the OA subset is machine-readable; non-OA studies are
   screened and synthesized from abstract + metadata only.
3. **Single-reviewer screening/extraction** trades recall and accuracy for
   speed (see stage 4).
4. **This is a rigorous first pass a human validates**, not an autonomous
   verdict. Keep the reasoning at each gate inspectable.
