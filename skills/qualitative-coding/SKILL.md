---
name: qualitative-coding
metadata:
  version: "2.1"
description: >-
  Run a multi-pass qualitative coding pipeline on free-text data: several
  coding passes with deliberately varied analytic lenses, synthesis into a
  candidate coding structure, a human review gate on the codebook, a
  structured coding pass over the full dataset, a human adjudication gate on
  a triaged sample of the coding, verification of every quote and count, and
  delivery of a coded spreadsheet plus an analytic report.
  Use this whenever the user wants to code, theme, or analyze qualitative
  free-text data — survey open-ends, interview or focus-group excerpts,
  consultation submissions, feedback comments, open review responses — or
  mentions "coding structure", "codebook", "thematic analysis", "qualitative
  analysis", "code these responses", or "what themes are in this data", even if
  they don't ask for the full pipeline explicitly. Not for quantitative-only
  analysis of structured columns (use data skills) and not for summarizing a
  single short document.
---

# Qualitative coding (multi-pass pipeline)

Turn raw free-text data into a defensible coding structure and a fully coded
dataset, using several coding passes instead of one. The core idea: a single
AI coding pass produces *a* plausible structure; running several passes under
deliberately different analytic lenses reveals which structures are stable
(they recur regardless of lens), which are lens-dependent, and where
reasonable framings genuinely disagree. Stability and disagreement are both
findings.

**What this pipeline can and cannot establish.** Agreement between passes is a
*reliability* check, not a *validity* check. Passes can agree because they
share the same blind spots — correlated coders can be consistently wrong.
Validation requires evidence external to the model: a human reading the source
text. That is what Gate 3 is for. Read `README.md` for the full limitations
before relying on this skill for anything consequential.

The pipeline has three human gates. Never run past a gate without an explicit
user decision, and never let fluency substitute for verification: every quote
that reaches a deliverable is checked verbatim against the source data, and
every count is computed by script from the coded dataset, never recalled from
memory.

## Analytic integrity commitments

These are non-negotiable design constraints, drawn from health policy and
systems research (HPSR) practice but applied to every dataset. Honor them
because each one guards against a known failure mode of generative models:

1. **Preserve disagreement.** Models drift toward manufactured consensus.
   Report which themes recurred across passes AND which appeared in only one
   or two; name contested framings explicitly; keep minority and deviant
   codes in the codebook and the report rather than smoothing them away.
   Disagreement between passes — and between respondents — is often the most
   useful finding.
2. **Personas are not people.** Never generate, impute, paraphrase-as-quote,
   or simulate respondent voices. Every quotation in any output is a verbatim
   string from the source data, verified by script. Never fill thin cells of
   the data with synthesized responses.
3. **Preparation is not participation.** This pipeline prepares material for
   human interpretation and decision; it does not replace it. The gates exist
   so the practitioner supplies the warrant connecting evidence to claim.
   Frame outputs accordingly ("candidate structure", "for review").
4. **Curate inputs deliberately (visibility bias).** Before any coding, make
   inclusion/exclusion decisions explicit: what data is in scope, what
   languages are present and how they are handled, whose voices are likely
   missing, what project documents inform the lenses. Document all of it.
5. **Fluency is not accuracy — and verbatim is not faithful.** Two distinct
   checks are required. *Fabrication check:* every quote is a verbatim string
   from the source. *Drift check:* the code assigned does not claim more than
   the response says. A quote can pass the first and fail the second — a
   response about inequality coded as "fiscal policy" verifies perfectly and
   is still wrong. Substring matching cannot catch this; only reading can.

## Workspace and audit trail

At the start, create a project workspace and keep an append-only audit log.
Documentation is not an afterthought — it is what makes the analysis
defensible and repeatable.

```
qc-<project-slug>/
├── AUDIT_LOG.md          # append-only; every decision, with rationale
├── 00_intake/            # project brief, data profile, curation decisions
├── 01_passes/            # one file per coding pass (lens + structure found)
├── 02_synthesis/         # divergence map, draft codebook
├── 03_review/            # Gate 2 decisions and codebook edits
├── 04_coding/            # batch outputs, merged coded data
├── 05_verification/      # quote-check, drift-check, count-check, agreement
├── 06_adjudication/      # Gate 3 packet and the reviewer's decisions
└── deliverables/         # final xlsx + docx
```

Append to `AUDIT_LOG.md` at every step, at minimum: timestamp, phase, what
was decided or produced, why, and by whom (user vs. pipeline). Write
intermediate artifacts to the workspace as they are produced, not at the end
— if a run is interrupted, the trail must still exist. When a user overrules
a pipeline suggestion at a gate, log both the suggestion and the override.

## Phase 0 — Intake (Gate 1)

Do not start coding until three things are settled: the data, the project
brief, and whether this skill should run at all.

### Is this an appropriate use?

Ask what analytic tradition the work sits in. **Some methods are constituted
by the identity and reflexivity of the human interpreter, and AI-assisted
coding is not a lighter version of them — it is a different thing wearing
their name.** If the user names reflexive thematic analysis, grounded theory,
ethnography, phenomenology, narrative or discourse analysis, or participatory
analysis, say so plainly and offer the honest options:

- **Decline.** Recommended where the method is reflexive by definition, or
  where consent does not cover machine processing, or where a community or
  data-governance authority has not authorized it. Write a short reasoned
  non-use record — proposed task, concern, who was consulted, what was chosen
  instead — and stop. **A skill that can decline is more defensible than one
  that cannot.** This is a legitimate successful outcome, not a failure.
- **Run it as data preparation only** — familiarization summaries, retrieval
  of passages, an indexed corpus — with no codebook and no claim to analysis.
- **Run the full pipeline** with the limitation stated prominently in the
  report: that the coding structure is a machine-generated first pass over a
  method that locates interpretation in the analyst.

Log the decision either way.

### The data

Any tabular or text format. Profile it with
`scripts/profile_data.py <file> --text-col <col>` (or inspect manually):
response count, empty/junk rate, length distribution, language mix, duplicate
submissions, and any items whose wording presupposes its answer. Assign a
stable ID to every response if none exists.

Two profiler outputs need a decision from you rather than a note:

- **Non-primary-language responses.** Model performance degrades across
  languages, dialects and domain vocabularies, so these units carry elevated
  misclassification and smoothing risk. Code them in the original where
  competent; carry the flag through to the coded dataset and the report; and
  never quote only a translation.
- **Leading items.** If an item presupposes its answer ("what improvements
  have you seen?"), null and refusing responses to it are findings, not
  missing data. Say so at the gate, and make sure the codebook has somewhere
  for them to go.

### The project brief

Ask for whatever project information exists — research questions, protocol,
survey instrument, conceptual framework, audience, intended use. This brief
shapes which lenses run and which don't. Use AskUserQuestion to fill gaps;
the essentials are:

- What question should the analysis answer? For whom (audience/stakes)?
- Is there an existing framework or prior codebook (deductive anchor), or
  should the analysis be fully inductive, or both?
- Unit of analysis (whole response vs. segment), and whether responses can
  carry multiple codes (default: yes, multi-code).
- Where multiple languages are present: how they should be handled.
- Anything out of scope, and any sensitive attributes to handle with care.

Then present a short **curation memo** for confirmation: what's included,
what's excluded and why (blanks, off-topic, non-target-language — never
exclude silently), how non-target-language responses will be handled, and
known gaps in whose voice is represented. Log the confirmed memo in
`00_intake/` and the audit log.

Stakes calibration: ask (or infer and confirm) whether this is exploratory /
internal / publication-or-policy-facing. This sets the verification rung for
Phase 4 and the default number of passes (see below).

## Phase 1 — Coding fan-out

Run **6 coding passes by default** (4 for quick exploratory runs, 8–10 for
high-stakes or large heterogeneous datasets; scale down if the dataset is
tiny — below ~30 responses, 4 passes suffice). Each pass sees the data and
the project brief but a **different analytic lens**, so that convergence is
informative.

Choose lenses using `references/lenses.md`. Standing defaults:
- Always include one **open inductive (semantic)** and one **open inductive
  (latent/interpretive)** pass — these are the baseline replicates.
- If the project brief supplies a framework or prior codebook, include one
  **deductive** pass anchored to it.
- For consultation, review or feedback data, include a pass instructed to
  code **respondents who reject or critique the instrument itself**. This is
  predictably present and predictably lost by content-only reading.
- Fill remaining slots with the lenses most relevant to the brief. Log which
  lenses were chosen and why, and note which relevant lenses were NOT run —
  they belong in "roads not taken".

Each pass receives: the full dataset (or, above ~800 responses, a documented
random sample of 300–500 — log the seed and method), the project brief, its
lens instructions, and the required output schema. Each pass returns a
**candidate coding structure**: hierarchical codes with names, definitions,
inclusion/exclusion notes, 2–3 verbatim example excerpts with response IDs,
rough prevalence estimates, and a "surprises and minority observations"
section. Save each pass verbatim to `01_passes/pass-<k>-<lens>.md`.

### Orchestration, and what it does to the claim

Use the Workflow tool if available (this skill's instructions are your opt-in)
with one `agent()` per pass and a `schema` for structured returns; otherwise
launch parallel Agent-tool subagents in a single message. Subagents must not
see each other's outputs.

**If no subagent mechanism is available** — which is the case on most chat
surfaces — run the passes yourself, sequentially, writing each to disk before
starting the next. This is *single-coder mode* and it changes what the output
can claim:

- Do not report k/N stability ratings. Prior passes remain in your context, so
  convergence is partly your own anchoring, not replication.
- Report the divergence map, contested framings and singular codes as normal.
  These survive: a lens that disagreed did so against the anchoring pull.
- Say "one coder, several analytic stances" in the audit log and the report
  methods — never "N independent passes".

Do not treat this as a degraded run to apologize for. Most of the pipeline's
value is in the disagreement inventory and the adjudication gate, and both
work fine.

## Phase 2 — Synthesis

Synthesize the passes yourself (or in one dedicated subagent that sees all
passes). Follow `references/synthesis.md`. The products, saved to
`02_synthesis/`:

1. **Divergence map.** Cluster the candidate codes across passes. For each
   cluster: which lenses produced it, a stability reading computed as
   `references/synthesis.md` specifies (**broad lenses only** — narrow lenses
   code selectively by design and must not drag a mainstream code's score
   down), and how framings differed. Explicitly list (a) codes found by only
   one pass, (b) places where passes carved the same material differently —
   name these as contested framings, don't average them away.
2. **Draft codebook.** Codes with: name, definition, inclusion/exclusion
   criteria, verbatim example quotes (with IDs), stability reading,
   provenance (lenses), and level (theme/sub-code). Include low-stability
   codes worth keeping, marked as such — and an explicit "roads not taken"
   note describing plausible alternative structures the user could choose
   instead.

Run `scripts/verify_quotes.py` on every example quote before the codebook
goes to the user — a hallucinated quote at the review gate poisons trust in
everything downstream.

## Gate 2 — Human review of the coding structure

Present the draft codebook and divergence map to the user in readable form.
Walk through: the stable core, the contested framings (with the actual
alternatives), the minority/deviant codes, and the roads not taken. Invite
edits: merge, split, rename, drop, add, re-anchor to their framework. Use
AskUserQuestion for the key structural choices rather than burying them in
prose. Iterate until the user approves a codebook. Log every change and its
origin (user vs. suggestion) in `03_review/` and the audit log. Do not
proceed on silence; if the session is unattended, stop here and say what
decision is needed.

## Phase 3 — Structured coding pass

Apply the approved codebook to **every included response** (the full dataset,
even if Phase 1 sampled):

- Batch responses across parallel subagents (~40–60 per agent) where
  available; otherwise work through them yourself in batches, writing each
  batch to disk. Each batch returns, per response: assigned code(s), the
  supporting excerpt for each, confidence (high/medium/low), and flags
  (`doesnt_fit`, `ambiguous`, `notable_quote`, `duplicate`).
- Coders apply the codebook as written; they do not invent codes. New-theme
  candidates go in the `doesnt_fit` flag.
- **Double-code a random 15–20% subsample.** This is not optional at any
  stakes level — it is cheap, and it is the only source of the disagreement
  queue that Gate 3 depends on. Run `scripts/agreement.py`; its primary
  output is the **list of responses where the two codings differ**, not the
  agreement statistic. The statistic is a by-product and belongs in the
  methods note, described as a reliability figure.
- **Residual pass:** review all `doesnt_fit` / uncoded responses yourself.
  Distinguish cross-references and explicit nulls (no code needed) from
  genuine clusters. Genuine clusters become code proposals — they go into the
  Gate 3 packet, not into a separate mini-gate.

Merge everything into a single coded dataset in `04_coding/`.

## Phase 4 — Verification

Proportionate to the declared stakes, always including the bottom rungs:

1. Re-run `scripts/verify_quotes.py` over every quote and every coding anchor
   destined for a deliverable; drop or replace any non-verbatim string. This
   catches fabrication.
2. Run `scripts/verify_quotes.py --drift-flags` to build the drift-risk
   queue. This catches nothing on its own — it triages candidates for a human
   to read at Gate 3.
3. Compute all counts, percentages, and cross-tabs by script from the coded
   dataset. No number in the report may come from model recollection.
4. Spot-check: re-read a random 10 coded responses against their assignments;
   log the result honestly, including borderline cases, rather than silently
   correcting them.

Save all verification outputs to `05_verification/`.

## Gate 3 — Human adjudication of the coding

**Nobody reviews a thousand coded units.** Build a triaged packet sized to be
done in about fifteen minutes, and say how long it should take.

Run `scripts/build_adjudication_packet.py`. It assembles three queues:

1. **Disagreement queue** — responses the two codings of the subsample
   assigned differently. These mark exactly the passages needing human
   judgement; they are not noise to be averaged away.
2. **Drift-risk queue** — responses flagged by portable heuristics: the
   anchor is very short, the anchor is the whole response (so the code is a
   gloss rather than a quotation), confidence is low, or the code is carried
   by a single respondent on that item.
3. **Code proposals** — the residual-pass additions, with the responses that
   would move.

Present it with an **adversarial instruction**: *argue against the assigned
code; do not confirm it.* Confirmation bias is the failure mode here, and a
reviewer asked merely to check will check nothing.

**This gate is bypassable, and the pipeline must degrade honestly.** If the
user skips it, declines it, or is not there, proceed to deliverables and
record `human_units_reviewed: 0` in the report and the audit log. Whatever
the reviewer does adjudicate becomes the external validation sample, and the
report states how many units a human read, what changed, and what did not.
Never imply review that did not happen; never withhold deliverables because
it did not.

## Phase 5 — Deliverables

Build both, then send with SendUserFile (and commit to the user's device
folder if they asked for that):

- **Coded dataset (.xlsx)** — read the xlsx skill first. Sheets: `Data`
  (ID, verbatim response, codes, supporting excerpts, confidence, flags),
  `Codebook` (full approved codebook with stability + provenance),
  `Counts` (script-computed frequencies), `Adjudication` (the Gate 3 packet
  and its outcome, including "not reviewed" where that is the truth),
  `Audit` (condensed log: gates, decisions, exclusions, lens roster).
- **Report (.docx)** — read the docx skill first; follow
  `references/report-template.md`. The report always contains a methods
  section that discloses AI use and the pipeline design, a
  **"Disagreement, minority views and roads not taken"** section (this is
  mandatory, not optional color), a limitations section, and the
  **defensibility questions** closing block. Quotes carry response IDs. Where
  a house style or brand skill applies (e.g. WHO house style), apply it.

Close by summarizing where the workspace and audit log live.

## Failure and edge handling

- Tiny datasets (<20 usable responses): say so; offer a lighter path (2–3
  passes, no sampling) rather than theater.
- A pass fails or returns junk: log it, rerun once, and if it fails again
  proceed with N−1 — never fabricate a pass. Note it in synthesis.
- Mixed languages: code in the original where competent; keep original +
  translation side by side; never quote only the translation; carry the
  elevated-risk flag through to the report.
- The user uploads pre-coded data or an existing codebook: skip to the
  relevant phase, but still run the curation memo and audit trail.
- Mid-pipeline data changes (user adds responses): log it, and re-run from
  Phase 3 (or Phase 1 if the addition is large enough to shift structures —
  ask).
- The user wants a second model's view: see `README.md`. Suggest it, explain
  what it buys, and do not build it into the run.
