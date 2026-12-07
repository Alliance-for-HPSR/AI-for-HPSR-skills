# Changelog

All notable changes to the HPSR Rapid Review skill.

## 1.4.0

From a calibration test run: the skill had the machinery but wrote prose instead of
running it (typed PRISMA numbers with wrong sums, "complete" over a pending grey row,
a verification declared "outstanding", no extraction table, snowballing that never
happened). The fix is architectural — **artefacts are now preconditions**.

- **`preflight.py` — a hard build gate.** The report cannot be assembled until
  `prisma.json` exists and its accounting reconciles (PRISMA numbers are computed,
  never typed), the search log has no `pending` rows if the report says "complete",
  the verify.py sample was actually run, the extract.py table exists, and snowballing
  ran or is declared skipped. Blocks with specific reasons; tested against a broken
  and a clean run.
- **CERQual hardened:** added **source independence** as an explicit component
  (agreement among advocacy-adjacent sources isn't robustness), and two hard
  invariants — no key message may exceed the limitations section, and a
  distributional claim built on a fixed entity list may not carry a rating.
- **Entity-scoped frame conditioning** in scope: distributional claims are artefacts
  of the sampling frame, structurally qualified and rating-blocked; benchmark caveats
  must survive into the findings.
- **Grey literature:** match by agency/URL + year + document type (not DOI), report
  grey recall separately, and weight the grey arm heavier — the calibration showed
  grey recall was the real gap (≈1 of 37), hidden by DOI-first matching.
- The critic checklist now checks these invariants and flags self-checks
  masquerading as verification.

## 1.3.0

Added an **independent adversarial critic pass** before the report is built —
matching the annotated-bibliography skill and, because a review makes effect
claims and confidence ratings decisions rest on, more important here. Prior
verification was all self-checks (screening, extraction, claim spot-check, PRISMA
QA); this adds a distinct level: a read-only critic that reads the findings,
evidence table and sources (not the drafting rationale) and hunts for claims that
outrun the evidence, over-pitched confidence ratings, answer-changing coverage
gaps, false coherence, and PRISMA numbers that don't reconcile. It files
`critique.md` verbatim (ships in the appendix); mechanical findings are implemented
and re-checked; judgement findings go to a new **pre-delivery human gate (Gate 3)**
before the report is assembled. Delegates to the hpsr-research-team plugin's
`hpsr-critic` when installed.

## 1.2.0

From benchmarking against a gold-standard review (database-only recall 13%,
multi-channel ~38%): the binding constraint was retrieval reach and read depth,
not human time.

**Read the full text wherever it's reachable** — read level is now a function of
reachability, not source. Any included record with a resolvable OA/PDF link
(OpenAlex, Epistemonikos, Scholar, OA grey) is opened and read in full via
Claude-in-Chrome before extraction; abstract-only is reserved for genuinely
paywalled/unreachable records and flagged.

**Links everywhere** — the per-article extraction CSV now carries a mandatory
`link` (DOI → PMC → PubMed → source URL) beside the read level; no included record
ships without a resolvable link.

**Browser as a first-class retrieval channel** — added a **Google Scholar** layer
(`scholar.py`, browser-driven), the largest single source of database-missed
literature in benchmarking, plus a **pagination stopping rule** for browser
sources (paginate while a page yields an eligible record; stop after 2 low-yield
pages; log the depth reached).

## 1.1.0

Reframed as an AI-conducted review and hardened for publishability.

**Paradigm** — removed human-time false economies: multi-pass differentiated
screening is now the default (single-pass only as a declared resource shortcut),
no default date restriction, and a "what kind of review this is" section
distinguishing removed shortcuts from the real remaining constraints (access,
coverage, accuracy).

**Coverage** — added citation **snowballing** (`snowball.py`, backward + forward
via OpenAlex; on by default from the included set) and **Epistemonikos**
(`epistemonikos.py`, the systematic-review database; token-gated with a browser
fallback).

**Rigour & provenance** — named critical-appraisal instruments by design
(RoB 2 / ROBINS-I / AMSTAR-2 / CASP / QUADAS-2 / MMAT / CHEC; `appraisal.md`);
**retraction check** (`is_retracted` on Europe PMC + OpenAlex records, verified
before use); and **model/version/run-date stamping** recorded in scope.json and
the AI-use disclosure.

## 1.0.0

First release candidate — functional, pending local validation and editorial
clearance.

**Method**
- Rapid-review workflow grounded in Tricco, Langlois & Straus (WHO/Alliance,
  2017): scope kickoff, two human gates (framing; evidence map), design-
  appropriate appraisal, narrative synthesis with a false-coherence guard,
  finding-level GRADE-CERQual, explicit generalization step, AI-use disclosure.
- Screening: fast (single-pass + verification) or rigorous (two *differentiated*
  passes + arbiter + human); logged with exclusion reasons.
- Structured, source-backed extraction with a mandatory effect-size field for
  "how big" questions.
- Confidence ratings are AI-assigned starting judgements, shown with reasoning
  and reviewable (a deliberate step beyond the guide's prepare-only stance).

**Sources**
- Europe PMC (core + OA full text), OpenAlex (keyless by default), arXiv
  (AI/ML preprints), Global Index Medicus (LMIC/regional, browser-driven),
  targeted grey literature, NCBI E-utilities (MeSH). Topic-based source
  recommendation at the scoping gate.
- Multi-source merge/dedupe with a coverage-delta statement.

**Outputs**
- Word `.docx` report (default), PRISMA-style flow diagram with exclusion
  reasons, reference list, per-article extraction CSV, auto-recorded search log,
  and a recorded scope. Every report carries a "How this review was made" reader
  note.

**Transparency & safety**
- Auto-logged searches; treats fetched web content as data, not instructions;
  keyless OpenAlex with key guidance only on limit; API keys never entered in
  chat; browser access to bot-shielded open-access repositories for legitimate
  one-off retrieval only.
