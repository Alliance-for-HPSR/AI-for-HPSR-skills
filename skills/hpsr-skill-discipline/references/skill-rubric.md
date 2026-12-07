# The rubric: thirteen checks, with criteria and how to inject each

For each check: what it is, **what good looks like** (so an audit can tell a
real implementation from a mention of the word), and **injection** (the edit
to make in build mode). Verdicts are `present` / `partial` / `absent`.
`partial` means named but not operational — the skill says "verify" but wires
no verifier; that is the most common and most dangerous state, because it
reads as covered.

Five are **mandatory** for any skill that produces a consequential output:
1–4 and **11 (independent critique)**. **12 (data-class gate)** is mandatory
for any skill that handles material beyond Table 3's Class 1 (public or
published). Checks 11–13 are numbered last only because they were added last;
operationally 12 sits at intake, 13 alongside retrieval, and 11 between 3 and
4. The critique runs before the output moves, and the defensibility close
reports what it found.

Report anchors below are to the published report (section, box, table). Items
marked *Alliance practice* come from Part B of `hpsr-disciplines.md` and are
not report text; attribute them accordingly in anything you write.

Scale to stakes. A skill whose worst-case output is a word puzzle needs checks
1–4 lightly and can skip 10 and 12; a skill that codes interviews or drafts
a ministerial brief needs all thirteen, operationalized.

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
record, not the discipline, is what makes the answer demonstrable later. The
report: records "are most reliable when they are made during a study" (§3.2.3),
and the study record should "document the AI model, version and date of use"
(§3.2.1).

## 2. Verifiers in place  *(mandatory)*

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

Anchor the level to proportionality (§4.4; principle 5: "The extent of
verification will depend on the task, the autonomy given to the system, the
consequences of error and the intended use of the findings"). Where the skill
runs a repeatable method, add a **pilot step** on material with known results
before it runs at scale (Box 9 "Pilot and refine the approach before using it
at scale"; Box 8 reproduced earlier results "to assess reliability before
being extended"). Repeating a step across prompts or models tests consistency,
not accuracy (Box 9), so it supplements a source check rather than replacing
it.

## 3. Drift check — meaning, not just fabrication  *(mandatory)*

**What good looks like.** A distinct step (separate from the fabrication
check) that asks whether the coding/label/summary claims *more than the source
supports* — escalation of hedged claims, local specifics flattened to generic
vocabulary, correlation rendered as cause. Because substring matching can't
catch this, the skill *triages* candidates (short anchors, whole-response-as-
anchor, single-carrier claims, low confidence) and routes them to a human.

**Partial.** Verifies quotes are verbatim but never asks whether the *meaning*
holds. This is the commonest gap, and the one the report illustrates in Box 5:
draft material presented a reform "as more targeted, more clearly causal or
more coherent than was supported by the source, even where no individual
statement was factually incorrect." Box 5 also sets the timing: verification
"before writing rather than being deferred to the final editing stage".

**Injection.** Add a drift-triage step after verification. If the skill codes
or labels, bundle/point to a drift-flag routine that builds the human-review
queue (see the qualitative-coding `verify_quotes.py --drift-flags` pattern).

## 4. Defensibility close  *(mandatory)*

**What good looks like.** The skill's substantive deliverable ends with the
seven defensibility questions, answered (not just listed), states the
Defensibility Test, and includes a Box 10 disclosure block. Every skill closes
the same way, so a reader learns to expect it. The questions and the Test are
*Alliance practice* (Part B1–B2), each mapped to a report anchor; the
disclosure block follows Box 10 of the report. Don't present the questions as
report text.

**Partial.** Has a "limitations" paragraph but not the seven questions, or
presents the questions as quoted from the report.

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
forbid single-consensus phrasing where the material is contested. Anchor:
§2.2.5 Limits ("an unwarranted impression of coherence") and §2.2.1 Limits
("Frequently expressed concerns are not necessarily the most important").

## 6. Own the framing (human)

**What good looks like.** The skill surfaces framing, categories, scope and
exclusions to the user as decisions rather than setting them silently, and
flags the default categories a model tends to impose (generic stakeholder
buckets, a standard narrative arc, published-over-experiential weighting).

**Injection.** Add a framing/intake gate; instruct the skill to name its
default categories and invite the user to change them. Include the system
boundary and what counts as context (principle 1: it "falls to researchers
first" to decide these). Anchor: Box 9 "Define the framework in advance".

## 7. Legitimacy-bearing work stays human

**What good looks like.** No AI persona treated as a participant or
stakeholder input; no preparation passed off as participation. AI is confined
to the *materials* of engagement; consequential judgement and relationships
stay with people. Personas, if used, are labelled rehearsal/stress-test only.

**Injection.** Add the boundary explicitly to any skill touching stakeholders,
engagement, consultation or participation. Anchor: principle 3 ("AI cannot
confer legitimacy, represent people who have not participated or replace
relationships") and §2.2.6 Limits ("Where a community perspective is absent,
the appropriate response is direct participatory engagement").

## 8. Proportional oversight and gates  *(mandatory for agentic skills)*

**What good looks like.** Human decision gates at the consequential steps.
For agentic skills (subagents, unattended runs): a required process log,
named bounded tools, intact attribution, and a method statement whose
explicitness rises with autonomy. Gates degrade honestly when skipped (record
"0 reviewed"), never block delivery silently.

**Injection.** Add gate points; for agentic skills add the four safeguards
in `hpsr-disciplines.md` Part B5 (*Alliance practice*, building on principle 4:
oversight "involves attention to the intermediate decisions through which the
result is produced"). Tie gate depth to stakes (§2.4: "define clearly the
points at which researchers review and approve the work").

## 9. Disclosure

**What good looks like.** Outputs disclose AI use following Box 10, in
proportion to the use: tool, model and version; hosted service, institutional
deployment or local hardware; the task and protocol; data shared and data
deliberately withheld; who authorized; who defined the question, categories,
sources and exclusions; what was verified, by whom and how; remaining
limitations; and who is responsible. Written while the work is fresh (Box 10:
"Documentation is best prepared while a study is under way"). A skill that can
decline records the "no, because".

**Injection.** Use the Box 10 block in `assets/defensibility-close.md`. For
low-stakes outputs, Box 10's one-line form is enough: "AI was used for [task]
with [tool and version]; the output was checked by [method]; and [named role]
made the final decisions."

## 10. Appropriateness / non-use gate

**What good looks like.** The skill can **decline** and write a short
non-use record rather than proceed, and treats that as a successful outcome,
not a failure. The report's grounds (§2.4): where "participation, deliberation
or relationships are central to the value of the activity; where consent or
data-protection arrangements do not cover the proposed use; or where
undertaking the task is important for developing researchers' own analytical
judgement". Also reflexive methods (§2.2.4 Limits). The five-field record
format is *Alliance practice* (B4).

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
around it. Reviews methodologically against the five named failure modes (*Alliance
practice* B3, each anchored in the report), not mechanically against strings.
The report's basis for separation: AI "cannot be the sole verifier of its own
output" (Glossary); Box 9 "Check the output independently"; Box 8's separate
agent that searched "for contradictory evidence". The routing and ledger below
are *Alliance practice* (B6).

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


## 12. Data-class gate  *(mandatory beyond Class 1)*

**What good looks like.** Before any material reaches a model, the skill
classifies it against Table 3 of the report and states where processing is
allowed for that class:

1. Public or published: any recommended environment.
2. Internal, non-personal: institutionally recommended services that don't
   train on inputs.
3. Personal or identifiable: recommended services that don't retain inputs for
   training, or local processing.
4. Sensitive or high-risk personal: controlled or secure environments only; no
   public AI tools.
5. Community-governed or collectively held: local or community-controlled
   processing; external only under specific arrangements.

If the conditions can't be established, the skill stops (principle 6: "the
data are not suitable for entry into the AI system"). For Class 5 it asks who
holds authority over the data, not only whether individuals consented (§3.2.1
on data sovereignty). It records the class and the environment in the audit
trail and the Box 10 disclosure.

**Partial.** A generic "be careful with sensitive data" line, with no
classification, no environment check and no stop condition.

**Injection.** Add a data intake step before the first model call: ask the
user for the class (or infer and confirm), name the environment the skill is
running in, and refuse Class 3–5 material where the environment doesn't meet
Table 3. Anchor: Box 9 "First check where your data go"; §3.2.2 on consent and
new uses mid-study.

## 13. Whose knowledge is missing

**What good looks like.** The skill treats coverage as a finding. At
retrieval it makes a real attempt at non-English, grey, LMIC and community
sources where they matter, and reports the language and source-type mix of
what it used. At synthesis it asks whether a small group's accounts reflect
their position rather than treating them as outliers. It names the knowledge
that is tacit or undigitized and therefore absent, rather than implying the
evidence base is complete.

**Partial.** Mentions bias or equity in a limitations line but never changes
what it searches for or reports.

**Injection.** Add a coverage step to retrieval (named non-English and grey
sources to try, logged as attempted or found) and a "what this evidence base
leaves out" section to the output. Anchors: principle 2 (retrieval "may
privilege well-indexed, English-language sources"; researchers "can therefore
examine what is absent"); §2.2.4 Limits (treating differing accounts "as
outliers may therefore obscure structural inequalities"); §2.2.5 Limits on
grey and non-English literature. The label "visibility bias" is *Alliance
practice* (B3).

---

## Applying the rubric quickly

`scripts/audit_skill.py` matches evidence for each check and returns
present/partial/absent per dimension. Treat its output as triage: every
`partial`/`absent` and a sample of `present` need your eyes, because the
script sees words, not whether the check actually bites. Report each check
with a verdict, evidence, and a concrete edit — and rank findings by the
stakes of the skill, not by how many checks failed.
