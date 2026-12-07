# The critic pass (independent adversarial review)

Before the report is built, the review goes through one review of a different kind
from the self-checks in `references/verification.md`. Those verifiers — screening
sample, extraction sample, claim spot-check, retraction, PRISMA QA — are the skill
inspecting its *own* work. They catch mechanical faults but share the skill's blind
spots. The critic pass is **adversarial and independent**: it reads the assembled
findings, the evidence table and the sources and tries to find what's wrong,
working from the *outputs and sources only* — not from the reasoning that produced
them. That independence is the point; it catches what self-checks structurally
can't. Because a rapid review makes effect claims and confidence ratings that
decisions rest on, this pass matters more here than anywhere.

This mirrors the `hpsr-critic` agent in the `hpsr-research-team` plugin (a
read-only adversarial methodological reviewer that never sees the drafting
rationale). **If that plugin is installed, delegate to `hpsr-critic`** and file its
critique. Otherwise run the pass yourself against the checklist below — but run it
as a critic: assume something is wrong and go find it.

## What the critic looks for

Things the self-checks structurally cannot see:

- **Claims that outrun their evidence.** Does a key message state more certainty or
  more magnitude than the studies behind it support? Is a single-study or
  abstract-only finding written as if settled? Is an association reported as an
  effect?
- **Confidence ratings that don't match the evidence.** Does a GRADE/CERQual rating
  sit higher than the risk of bias, inconsistency, indirectness and imprecision
  warrant? Is a "moderate" doing work a "low" should?
- **Read-level overreach.** Does any claim rest on an abstract while implying the
  full text was read?
- **Search and coverage gaps that change the answer.** Given the question, is a
  major source, setting, language or landmark study missing in a way that would
  move the finding? Would a competent reviewer say "you didn't look where the
  answer lives"?
- **Synthesis faults.** False coherence (studies smoothed into agreement they don't
  share); suppressed disagreement or outliers; double-counting a meta-analysis and
  its primary studies; effect sizes reported without their direction, comparator
  or units.
- **Appraisal that was named but not applied**, or applied to the wrong design.
- **PRISMA numbers that don't reconcile** with the text.
- **Key messages harder than the limitations.** Read each key message against the
  limitations section — no message may claim more certainty or generality than the
  limitations allow (a hard invariant, `references/cerqual.md`).
- **Distributional claims on a fixed entity list carrying a rating.** If the scope
  fixed the entity set, a "most X are in Y" claim is a sampling artefact — it must be
  structurally qualified and must not carry a confidence rating.
- **Confidence pitched highest where evidence is thinnest / least independent.**
  Check whether the top-rated finding rests on few, non-independent, advocacy-adjacent
  sources — that is where over-rating hides.
- **A self-check masquerading as verification.** If a "verification" re-ran the same
  system on the same inputs to re-assert its own decisions (e.g. re-screening from
  titles with the cause pre-assigned), it is not a check — flag it as one.

## How to run it

1. Give the critic the **findings, evidence table, confidence ratings and the
   sources** — not the notes on how they were produced.
2. It produces `critique.md` — findings by category, each tied to a specific claim,
   study or to the synthesis as a whole, with a verdict per finding: `revise`,
   `human decision required`, or `pass`.
3. **File `critique.md` verbatim, always** — even for findings you go on to fix.
   Never soften or summarise it away. The critique is a preserved artefact that
   ships in the search appendix.

**Then route findings by kind — do NOT just implement everything and ship**
(that would let the drafter launder away the independent check):

- **Mechanical / clear-cut `revise` findings** — a PRISMA count that doesn't
  reconcile, a retracted study still cited, an effect size missing its direction or
  units, a claim that overreaches its read level, an appraisal instrument named but
  not applied. **Implement these**, then **re-run the relevant self-check**
  (`verify.py`, `prisma.py`, the claim spot-check) on what changed, and **log it**
  in the audit trail. They still appear in the verbatim critique.
- **Judgement findings and every `human decision required`** — a confidence rating
  the critic thinks is too high, a coverage gap that may change the answer, a
  contested synthesis call, a generalization the critic disputes. **Do not
  auto-fix.** These change what the review *concludes*, which is the team's call.
  They go to the user at the pre-delivery gate, undiluted.
- **Bound the loop.** Run the fix-and-recheck cycle **once**; anything still open
  goes to the user. No silent re-critiquing to a pass.

4. Record in the audit trail: that the critic ran, its verdicts, which findings
   were implemented (and the re-check result), and which went to the user.

At the pre-delivery gate the user sees the **verbatim critique and what was done
about each finding** — the mechanical fixes made, and the judgement findings still
open for their decision. Never a laundered "critic ran, all clear." The critic does
not get a veto over the user; it gets the user's *attention*, and the sign-off is
on the record the critic produced, not a cleaned-up summary of it.
