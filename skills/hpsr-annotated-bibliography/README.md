# HPSR Annotated Bibliography — an AI-assisted curation skill

**Version 1.0.0** · Companion to the `hpsr-rapid-review` skill; shares its
retrieval layer, produces a different product.

## What this is

Turns a topic into a **curated, annotated bibliography**: sources found across
multiple channels, read, and written up with a consistent annotation each —
what the source says, the framework or method it offers, what it adds for health
policy and systems research, and why it is included — grouped by theme and
delivered as a Word document plus a CSV.

It follows the approach used to build the AI-for-HPSR manual's own annotated
bibliography: AI extracts metadata, summaries, methodological frameworks and
HPSR-distinctive insights against a **standardized template** across **multiple
structured rounds**, with the editorial team checking and curating each entry, and
**AI-assisted snowballing** used to reach grey literature and adjacent work that
database searches alone would miss.

## What it is not

Not a rapid review. There is **no PRISMA accounting, no screening protocol, no
confidence ratings, and no methods report** — that is deliberate. An annotated
bibliography answers *"what is out there, and what is each piece good for?"*; a
rapid review answers *"what does the evidence say, and how confident should I
be?"*. For the latter, use `hpsr-rapid-review`.

## What it searches

Europe PMC always; then by topic — OpenAlex (broad, non-MEDLINE), Epistemonikos
(systematic reviews), arXiv (AI/ML preprints), Global Index Medicus (LMIC/regional,
browser-driven), a targeted grey-literature layer, and Google Scholar (opt-in,
user-owned). **Citation snowballing** from the selected set runs as a standard
round — with grey literature, it is where a bibliography earns its keep.

## What it produces

- **The annotated bibliography** (Word `.docx`), grouped by theme, each entry with
  a resolvable link and its read level.
- **An Excel workbook** — *Bibliography* (one filterable row per source, all
  fields, clickable links), *Summary* (live counts by read level, theme, source
  type and provenance), *Search log* (every executed query). The working artefact
  for a team curating entries.
- **A CSV** of all entries, and the **search log**.

Bundled into a single zip for download.

## Knowing what rests on what

Three things travel with every entry, by design:
- **`read_level`** — `full_text`, `abstract_only`, or `metadata_only`. Annotations
  never claim more than the read level supports, and the Word and Excel outputs
  both report the breakdown up front.
- **`provenance`** — which source and round found it (database search, snowballing,
  grey literature, GIM, Scholar).
- **A resolvable link** — so any claim can be checked at source.

With the search log and an **append-only `AUDIT_LOG.md`** kept as the run
proceeds (frame, model/version/date, each round's searches, gate decisions, what
the critic found), that is the audit trail: what was searched, where each entry
came from, what its annotation rests on, and what was decided by whom.

## Build gate (artefacts as preconditions)

The completeness and verification checks are enforced, not just recommended:
`scripts/preflight.py` refuses to build the deliverables unless `annotate.py
--check` passes, the verification sample actually ran (not "outstanding"),
snowballing ran or is declared skipped, and `AUDIT_LOG.md` exists. If it blocks,
the fix is to run the missing tool — not to write prose in its place.

## Verification — two levels

Verification is deliberately two *different* kinds of check, because a skill
checking its own work shares its own blind spots:
- **Self-checks (mechanical):** a sample spot-check that each annotation matches
  its source and doesn't exceed its read level, plus link resolution, retraction
  screening, and a completeness gate.
- **An independent adversarial critic pass** before the final build — reading the
  entries and sources only (not the reasoning that produced them) to find curation
  skew, indefensible exclusions, read-level overreach, contextual drift, and false
  balance. Findings are filed verbatim and either loop back or go to the user.
  (Mirrors the `hpsr-critic` role in the hpsr-research-team plugin; if installed,
  the skill delegates to it.)

Then a **human gate** before delivery: the user sees the read-level breakdown, the
critic's findings, any unresolved skew, and the dropped entries — and signs off on
the set, because curation is theirs to own.

## Defensibility

The skill applies the AI-for-HPSR manual's defensibility test — an AI-supported
claim is defensible when the responsible people can explain how it was produced,
justify the choices that shaped it, show how it was checked, and accept
responsibility for its use. For a bibliography, **curation is framing**: the
boundary, themes, languages and what earns a place are the team's calls to make
and defend, and what was excluded is part of what must be defended. The output's
front matter answers seven short questions (purpose, authority, framing, evidence,
interpretation, oversight, accountability). Oversight is proportionate to stakes —
which is why there is no methods report here, and why a bibliography underpinning a
published product or funding decision should be checked entry by entry with a
named reviewer. See `references/defensibility.md`.

## How to read the output

Entries are **AI-drafted from the retrieved sources and are a starting point for
the team to check and curate**, not finished scholarly judgements. Every entry
states whether it rests on full text, abstract only, or metadata alone, and
annotations never claim more than the read level supports. Every entry carries a
resolvable link so any claim can be checked at source. The Word file opens with a
note saying exactly this.

## Limitations

- Curation is a judgement call; the selection reflects what the searches surfaced
  and what the model judged relevant. Check the set for skew (setting, discipline,
  decade, method) before relying on it.
- Abstract-only entries characterise a source less reliably than full-text ones.
- Preprints are flagged and are not peer-reviewed; retracted records are excluded.
- Verification is a spot-check, not a full audit — see `references/curation.md`.

## Access and terms

APIs (Europe PMC, OpenAlex, arXiv, Epistemonikos with a token) are used as
intended within their rate limits; keys are set as environment variables by the
user and never pasted into chat. Bot-shielded open-access repositories (WHO IRIS,
GIM) are read in the user's own browser for specific documents — never bulk
scraping, never solving a CAPTCHA. Google Scholar has no API and its terms
prohibit automated querying, so it is **off by default, opt-in and user-owned**,
at low volume, with the user solving any CAPTCHA.

## Install

Upload as a zip in claude.ai → Settings → Features → Skills (Code execution
enabled). See `SKILL.md` for the workflow and `references/annotation-template.md`
for the entry template.
