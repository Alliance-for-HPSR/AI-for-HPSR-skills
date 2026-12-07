# Confidence in findings — GRADE-CERQual assessment

**When:** after synthesis (stage 7), operating on each **review finding** — not
on individual studies. This is a different level of analysis from the study-level
appraisal at stage 6; keep them separate. Use CERQual for qualitative and
mixed-method findings, which are the majority in HPSR. Effect questions with
trials/meta-analysis use GRADE instead.

**Stance.** This skill **assigns** a CERQual confidence rating for each finding,
with explicit per-component reasoning. This is a deliberate step beyond the
AI-for-HPSR manual's "prepare only" position (Box 3.6.G): a rating that is
transparent, evidence-anchored, and reviewable is more useful than a bare table,
and the reasoning makes it easy for the team to sanity-check or override. Assign
the rating — don't withhold it — but keep it fully auditable.

## For each review finding

Assess the four CERQual components and record the evidence and the judgement:
1. **Methodological limitations** — concerns in the studies contributing to this
   finding (drawn from the stage-6 appraisal).
2. **Coherence** — how well the finding fits across the data; a clear consistent
   pattern or a strained one?
3. **Adequacy** — how much and how rich the supporting data are (few thin studies
   vs many rich ones). A large *count* of thin or homogeneous studies is not
   adequacy — weigh richness, not just number.
4. **Relevance** — how well the contributing studies match the review question's
   population, setting, and phenomenon.
5. **Source independence** — *are the contributing sources actually independent, or
   do they trace back to the same authors, institutions, or advocacy community?*
   Coherence-based rating rewards a premise that is repeated, and in many HPSR
   fields the literature is substantially written by the actors it describes (NPHI
   work by NPHI advocates, programme evaluations by implementers). Agreement among
   non-independent sources is not evidence of robustness — it can be one claim
   echoed. Where independence is low, coherence counts for less and the rating comes
   down.

Then give an **overall confidence rating** — high / moderate / low / very low —
with a one-line rationale naming the components that drove it. Anchor each
component in the contributing studies so the rating is traceable to source.

## Two hard invariants

These are not judgement calls; they are checked at the critic pass and the gate.

- **No key message may state more strongly than the limitations section allows.**
  If the limitations say the evidence is thin, advocacy-dominated, or
  context-specific, the key message cannot read as a confident general claim.
  Confidence drifts upward exactly where evidence is thinnest — the highest rating
  is the one to distrust. Read every key message against the limitations before
  shipping; harden the message *down* to the limitations, never the reverse.
- **A distributional claim built on a fixed entity list may not carry a rating.**
  When the scope purposively fixed the set of entities (e.g. seven named agencies,
  chosen for reasons unrelated to prevalence), any claim about how something is
  *distributed in the world* ("most X are in region Y") is an artefact of the
  sampling frame, not a finding. Qualify it structurally ("among the agencies in
  scope…") and **block it from carrying a confidence rating** — a rating would
  dress a sampling artefact as evidence. See `references/scope.md`.

## Keep it honest
- Every rating carries its reasoning and its evidence trail; no bare scores.
- Where the evidence is thin, contradictory, or context-specific, the rating
  should reflect that (lower confidence) and say so.
- Flag the findings whose rating was hardest to call, so the team can focus
  review there. The team can adjust any rating; the point is that the skill
  commits to a defensible starting judgement rather than deferring it.

## Output
A CERQual table per finding — components, evidence, overall rating, and rationale
— feeding the report's confidence column directly. Record in the disclosure
section that CERQual ratings were AI-assigned with human review.
