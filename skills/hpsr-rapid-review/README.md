# HPSR Rapid Review — an AI-assisted evidence review skill

**Version 1.3.0** · Status: functional; pending local validation (recall
benchmarking) and editorial clearance before formal publication.

## What this is

A skill that turns a plain-language health policy and systems research (HPSR)
question into a transparent, decision-ready evidence review: it agrees scope,
searches the literature across multiple channels, screens and prioritises studies,
reads full text wherever it is reachable, extracts data, appraises it with named
instruments, and produces a structured Word report with a reference list, a
PRISMA-style flow diagram, a per-article extraction table, and a full search log.

Grounded in Tricco AC, Langlois EV, Straus SE (eds), *Rapid reviews to strengthen
health policy and systems: a practical guide* (Geneva: WHO; 2017), bundled in
`references/`.

## What kind of review this is

"Rapid review" as a genre exists because *human reviewer time* is the binding
constraint, so the classic method is a set of shortcuts that trade recall and
rigour for speed. Here an AI does the work, so most of those trades are false
economies — so this skill removes the human-time shortcuts (no English-only
default, no small full-text-reading cap, multi-pass screening by default, no
default date restriction) and aims closer to systematic-review comprehensiveness.
The constraints that *remain* are different — **access** (paywalls, bot-shields,
non-indexed material), **coverage** (what a source indexes), and **accuracy** (the
AI can be confidently and systematically wrong) — and the skill is explicit about
them. Speed is a by-product, not the goal.

## What it searches

Europe PMC (biomedical core + OA full text) is always on. The scoping step
recommends others by topic: **OpenAlex** (broad, non-MEDLINE; keyless),
**arXiv** (AI/ML/computational preprints), **Epistemonikos** (the systematic-
review database; token-gated), **Global Index Medicus** (LMIC/regional, browser),
**Google Scholar** (browser; the largest single source of database-missed
literature in benchmarking), and a targeted **grey-literature** layer (WHO, World
Bank, OECD, UN agencies as principled anchors, plus research institutes discovered
per question rather than from a fixed roster). **Citation snowballing** (references
+ citing works, via OpenAlex) runs by default from the included set. NCBI
E-utilities provide MeSH precision.

Preprints: arXiv covers only the AI/ML/computational corpus. Health and policy
preprints (medRxiv, bioRxiv, Research Square) arrive through Europe PMC and
OpenAlex, and — from any source — are flagged as preprints and weighted as
not-yet-peer-reviewed. Retracted records are flagged (`is_retracted`) and never
cited as live evidence.

## What it produces

Every completed review delivers, as files: a **Word report** (`.docx`), a
**PRISMA-style flow diagram** with exclusion reasons, a **reference list** of
included studies, a **per-article extraction CSV** (PICO-style fields, effect
sizes, read level, and a resolvable link per row), and a **search log** of every
executed query — bundled into a single downloadable zip. The agreed scope
(including model version and run date) is recorded and echoed in the report.

## How to read the outputs

Confidence ratings (GRADE-CERQual for qualitative findings, GRADE for effect
estimates) are the AI's **evidence-anchored starting judgements, shown with their
reasoning — not final verdicts.** They, and the inclusion and extraction
decisions, are meant to be reviewed and corrected by the review team before the
findings are relied on. Each claim shows whether it rests on full-text or
abstract-only reading, and each row links to its source. Every report carries a
"How this review was made" note saying exactly this.

## Limitations and responsible use

- It is an **AI-run first pass that requires human validation.** Screening,
  extraction, appraisal, and confidence ratings need expert review; the skill
  makes its reasoning inspectable at two gates for that purpose.
- **Coverage has edges.** Even with all channels on, non-indexed material and
  non-selected languages are missed; preprints are not peer-reviewed.
- **Not for high-stakes decisions on its own** (clinical guidelines, regulatory
  decisions) without a fuller review and human sign-off.
- **Not yet validated for autonomous use.** No formal in-house benchmark of
  screening/extraction accuracy has been completed; a recall benchmark against a
  known reference set, and a pilot calibration, are the recommended next steps.

## Access, terms of service, and ethics

Three tiers, with different terms:
- **APIs used as intended** (Europe PMC, OpenAlex, arXiv, NCBI E-utilities,
  Epistemonikos with a registered token) are provided by their publishers for
  exactly this kind of programmatic access; within rate limits and etiquette
  there is no terms-of-service problem.
- **Open-access repositories read in a browser** (WHO IRIS, GIM/BVS): content
  meant to be freely read; the bot-shields target bulk scraping, not a researcher
  reading specific documents. Modest, human-paced retrieval is within intended
  use; avoid bulk harvesting.
- **Two sources with genuine terms tension**, flagged so the choice is deliberate:
  - **Google Scholar** has no API and its terms prohibit automated querying.
    Driving it via browser automation, even a real browser at human pace, is *in
    tension with Google's terms*, so it is **off by default and opt-in** — a
    deliberate, user-owned choice. When on, it runs in the user's own browser at
    low volume, and **if Google shows a CAPTCHA the user solves it, never the
    tool** — the same posture as Publish or Perish, the standard academic Scholar
    tool, which manages the same tension via caching, rate-limiting, and handing
    CAPTCHAs to the user (Google still rate-limits and blocks; the tension is
    managed, not solved).
  - **Institutional / paywalled access:** reading an individual article the user
    is licensed to access is intended use, but most publisher terms prohibit
    *systematic or bulk downloading* even by licensed users — keep it to what a
    human would open, one article at a time.

Cross-cutting rules the skill follows: a legitimate research purpose; the user's
own browser, credentials, and session; human-paced, modest volume (never bulk
scraping); never circumventing CAPTCHAs or bot-detection; respecting robots.txt
intent; treating fetched content as data. Reading full text to extract and cite
findings is distinct from reproducing it — the report quotes minimally and cites,
and respects each source's content licence on any reuse.

## Provenance and non-endorsement

Outputs are **not official WHO guidance** and do not represent WHO positions; use
of the bundled WHO/Alliance guide does not imply WHO endorsement of any specific
review, finding, product, or organization. Named example institutions in the
grey-literature layer are non-exhaustive and are not endorsements. See
`references/SOURCES.md` for the guide's citation and licence (CC BY-NC-SA 3.0 IGO).

## How to cite

Disclose the tool in the methods, e.g.: "Searching, screening, extraction, and
drafting were AI-assisted using the HPSR Rapid Review skill (v1.2.0), following
Tricco, Langlois & Straus (WHO, 2017), with human review of inclusion, extraction,
appraisal, and confidence ratings." Record the model and version used.

## Licence

Proposed: CC BY-NC-SA 3.0 IGO, consistent with the bundled guide (final licence
and any WHO editorial clearance to be confirmed by the publishing team). The
bundled guide remains © WHO 2017 under its own licence.

## Install

Upload the skill as a zip in claude.ai → Settings → Features → Skills (Code
execution enabled). See `SKILL.md` for the operational method and `references/`
for the detailed protocols.
