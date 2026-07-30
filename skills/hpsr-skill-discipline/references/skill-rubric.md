# The rubric: ten checks, with criteria and how to inject each

For each check: what it is, **what good looks like** (so an audit can tell a
real implementation from a mention of the word), and **injection** (the edit
to make in build mode). Verdicts are `present` / `partial` / `absent`.
`partial` means named but not operational — the skill says "verify" but wires
no verifier; that is the most common and most dangerous state, because it
reads as covered.

Scale to stakes. A skill whose worst-case output is a word puzzle needs checks
1–4 lightly and can skip 10; a skill that codes interviews or drafts a
ministerial brief needs all ten, operationalized.

---

## 1. Documented process / audit trail  *(mandatory)*

**What good looks like.** The skill instructs the model to keep an append-only
log *as it works* — decisions with reasons, sources used, human gate outcomes,
and model name/version/run-date — in a named file or output, written during
the run, not reconstructed at the end. Agentic skills make the log a required
output.

**Partial.** Mentions "document your process" with no location, format, or
as-you-go requirement.

**Injection.** Add a "Workspace and audit trail" instruction near the top of
the skill's workflow and an `AUDIT_LOG.md` (or equivalent) to its outputs.
Reuse the pattern from the qualitative-coding skill. One line of *why*: the
record, not the discipline, is what makes the answer demonstrable later.

## 2. Verifiers in place (verification ladder)  *(mandatory)*

**What good looks like.** A concrete verification step keyed to stakes,
autonomy and audience, run *before* an output moves on. For anything with
quotes, citations, figures or claimed consensus, prefer a **bundled script**
the skill runs (verbatim-quote check, count-from-source, citation-support
check) over an instruction to "check carefully". The skill says what it
verifies and what it does when verification fails (drop/replace, not gloss).

**Partial.** "Verify the output" with no method, no proportionality, no
failure behaviour.

**Injection.** Add a verification phase; if the skill emits quotes/numbers,
bundle a small script in `scripts/` and point the workflow at it. The pattern:

```
# a script the skill RUNS beats a promise the skill MAKES
python scripts/verify_<x>.py <output> <source>   # fails loud on mismatch
```

Anchor the level to the verification ladder in `hpsr-disciplines.md`.

## 3. Drift check — meaning, not just fabrication  *(mandatory)*

**What good looks like.** A distinct step (separate from the fabrication
check) that asks whether the coding/label/summary claims *more than the source
supports* — escalation of hedged claims, local specifics flattened to generic
vocabulary, correlation rendered as cause. Because substring matching can't
catch this, the skill *triages* candidates (short anchors, whole-response-as-
anchor, single-carrier claims, low confidence) and routes them to a human.

**Partial.** Verifies quotes are verbatim but never asks whether the *meaning*
holds — the commonest gap, and exactly the one the report calls a core HPSR
risk.

**Injection.** Add a drift-triage step after verification. If the skill codes
or labels, bundle/point to a drift-flag routine that builds the human-review
queue (see the qualitative-coding `verify_quotes.py --drift-flags` pattern).

## 4. Defensibility close  *(mandatory)*

**What good looks like.** The skill's substantive deliverable ends with the
seven defensibility questions, answered (not just listed), and states the
Defensibility Test. Every skill closes the same way, so a reader learns to
expect it.

**Partial.** Has a "limitations" paragraph but not the seven questions.

**Injection.** Append `assets/defensibility-close.md` to the skill's report/
output template verbatim. For a skill with no written report (a builder, a
transformer), add a shorter "defensibility receipt" — at minimum Purpose,
Oversight (what was verified) and Accountability (who stands behind it).

## 5. Preserve disagreement

**What good looks like.** The skill names contested positions, separates
majority from minority, keeps deviant/minority cases rather than smoothing
them, and — where it can — runs important steps more than once and treats
variation across runs/models as a signal. A mandatory "disagreement / minority
views" section in any synthesis output.

**Injection.** Add the requirement to the skill's synthesis and output steps;
forbid single-consensus phrasing where the material is contested.

## 6. Own the framing (human)

**What good looks like.** The skill surfaces framing, categories, scope and
exclusions to the user as decisions rather than setting them silently, and
flags the default categories a model tends to impose (generic stakeholder
buckets, a standard narrative arc, published-over-experiential weighting).

**Injection.** Add a framing/intake gate; instruct the skill to name its
default categories and invite the user to change them.

## 7. Legitimacy-bearing work stays human

**What good looks like.** No AI persona treated as a participant or
stakeholder input; no preparation passed off as participation. AI is confined
to the *materials* of engagement; consequential judgement and relationships
stay with people. Personas, if used, are labelled rehearsal/stress-test only.

**Injection.** Add the boundary explicitly to any skill touching stakeholders,
engagement, consultation or participation.

## 8. Proportional oversight and gates  *(mandatory for agentic skills)*

**What good looks like.** Human decision gates at the consequential steps.
For agentic skills (subagents, unattended runs): a required process log,
named bounded tools, intact attribution, and a method statement whose
explicitness rises with autonomy. Gates degrade honestly when skipped (record
"0 reviewed"), never block delivery silently.

**Injection.** Add gate points; for agentic skills add the four safeguards
from `hpsr-disciplines.md` (§2.1.5). Tie gate depth to stakes.

## 9. Disclosure

**What good looks like.** Outputs disclose AI use proportionately — tool,
task, data processed, verification done, limitations — written while the work
is fresh. Disclosure is symmetric: a skill that can decline records the
"no, because".

**Injection.** Add a disclosure line/section to the output template; for the
methods section, a one-sentence "AI was used to… ; verified by… ; a human
did…".

## 10. Appropriateness / non-use gate

**What good looks like.** For methods constituted by human reflexivity, or
where consent/authorization doesn't cover machine processing, the skill can
**decline** and write a short non-use record rather than proceed — and treats
that as a successful, defensible outcome, not a failure.

**Injection.** Add an "Is this an appropriate use?" gate at intake with three
honest options (decline + non-use record / run as data-prep only / run with
the limitation stated). Reuse the qualitative-coding Phase 0 pattern.

---

## Applying the rubric quickly

`scripts/audit_skill.py` matches evidence for each check and returns
present/partial/absent per dimension. Treat its output as triage: every
`partial`/`absent` and a sample of `present` need your eyes, because the
script sees words, not whether the check actually bites. Report each check
with a verdict, evidence, and a concrete edit — and rank findings by the
stakes of the skill, not by how many checks failed.
