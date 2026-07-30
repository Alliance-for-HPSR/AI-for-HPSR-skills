# Changelog

All notable changes to the HPSR Rapid Review skill.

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
