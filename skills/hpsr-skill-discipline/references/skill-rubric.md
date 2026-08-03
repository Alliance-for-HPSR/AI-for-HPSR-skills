# The rubric: eleven checks, with criteria and how to inject each

For each check: what it is, **what good looks like** (so an audit can tell a
real implementation from a mention of the word), and **injection** (the edit
to make in build mode). Verdicts are `present` / `partial` / `absent`.
`partial` means named but not operational — the skill says "verify" but wires
no verifier; that is the most common and most dangerous state, because it
reads as covered.

Five are **mandatory** for any skill that produces a consequential output:
1–4 and **11 (adversarial critique)**. Check 11 is numbered last only because
it was added last; operationally it sits between 3 and 4 — the critique runs
before the output moves, and the defensibility close reports what it found.

Scale to stakes. A skill whose worst-case output is a word puzzle needs checks
1–4 lightly and can skip 10; a skill that codes interviews or drafts a
ministerial brief needs all eleven, operationalized.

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

## 11. Adversarial critique before the output moves  *(mandatory)*

Verification (check 2) asks whether the sources exist and say what is claimed.
Drift (check 3) asks whether one claim outruns its source. Neither asks whether
the *work* is sound — whether the framing was inherited rather than chosen,
whose knowledge is missing, whether the synthesis smoothed a real
disagreement, whether the audit log actually supports the output. That is a
methodological judgement, and it needs a stance that has not already committed
to the answer. This is the check that most often turns out to matter in
practice, and it is the one a skill is least likely to invent for itself.

**What good looks like.** A distinct critique step with four structural
properties: (i) performed by a reviewer **separate** from the agent that
produced the work — ideally a dedicated critic subagent such as `hpsr-critic`;
(ii) **read-only** — the critique returns as a report and cannot edit, soften
or silently repair the work; (iii) runs **before** the output moves to the next
stage or reaches the user, not as a final polish; (iv) every finding's
**disposition is recorded** (fixed / accepted-not-fixed, because… / rejected,
because…) in the audit trail. The critic's verdict may be `pass`, `revise`, or
`human decision required`, and the skill honours the third rather than routing
around it. Reviews methodologically against the five failure modes, not
mechanically against strings.

**And the critique has to land somewhere.** A critique that produces a report
nobody must answer is a document, not a gate. Findings are routed —
`mechanical` (the correction is determined by the finding; the agent fixes it),
`retrieval` (an evidence gap; back for a logged, critic-triggered search),
`judgement` (choosing between defensible options; a **human** decides),
`limitation` (real, not fixable here; stated in the output), `rejected` (the
critic misread; written reason, and it still goes to the human). Remediation is
**targeted edits, not a regeneration** — rebuilding the output from scratch
discards what already passed verification and makes the re-critique meaningless
because it reads different text. Re-critique is bounded (once, at most twice,
reading the ledger as well as the revised text); an unbounded loop optimizes the
work against the reviewer rather than against the evidence. The classification
asymmetry is the rule to state explicitly: misrouting a judgement call as
mechanical is the dangerous error, the reverse costs a reviewer a minute, so
**when the route is unclear, escalate**. `scripts/critique_ledger.py --check`
enforces the whole thing and exits non-zero on any dropped finding or any
judgement row without a recorded human decision.

**Partial.** A "review your work carefully" instruction, or a self-review by
the same agent that produced the work — which is the anchoring failure the
critique exists to break, and the purest form of manufactured consensus. Also
partial: a critic with write access (it launders the disagreement into a fix
nobody sees), or a critique that runs after delivery, or one whose findings can
be silently dropped, or one where the producing agent resolves the judgement
calls itself.

**Injection.** Paste `assets/critique-step.md` into the skill's workflow at the
point where a substantive output moves on, and pick the strongest wiring the
skill's environment supports: Option A (call the `hpsr-critic` subagent),
Option B (spawn a read-only critic with the bundled instruction), or Option C
(a degraded single-session pass that must **label itself degraded** in the
output). Then wire the routing: `critique_ledger.py --init` on the critic's
report, `--packet` to build the human gate, `--check` in the release step so
the skill cannot ship an undispositioned critique. Add the one-line critique
statement to the deliverable, and a `NN_critique/` folder to the skill's
workspace. For a skill with several
stages, gate the consequential ones, not every one — the report's rule is
proportionality, and a critique on every intermediate artefact trains the user
to skim it.

---

## Applying the rubric quickly

`scripts/audit_skill.py` matches evidence for each check and returns
present/partial/absent per dimension. Treat its output as triage: every
`partial`/`absent` and a sample of `present` need your eyes, because the
script sees words, not whether the check actually bites. Report each check
with a verdict, evidence, and a concrete edit — and rank findings by the
stakes of the skill, not by how many checks failed.
