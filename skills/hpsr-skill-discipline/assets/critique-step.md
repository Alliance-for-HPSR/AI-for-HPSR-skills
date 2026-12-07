<!--
Reusable adversarial-critique step. Paste into a skill's workflow at the point
where a substantive output is about to move on — to the next phase, to a
coauthor, or to the user as a deliverable. Adapt the names of the artefacts;
keep the four structural properties (separate reviewer, no write access, runs
before the output moves, disposition recorded).

Three wiring options are given. Use the strongest one available in the
environment the skill will run in, and say in the skill's output which one ran.
-->

## Critique gate — before this output moves on

An adversarial review is not a second verification pass. Verification asks
whether the sources exist and say what is claimed. The critique asks whether
the *work* is sound: whether disagreement was smoothed, whose knowledge is
missing, whether the framing was inherited from the model rather than chosen,
whether interpretation outran the evidence, and whether the audit log actually
supports the output. It is a judgement, and it needs a stance that has not
already committed to the answer.

**Requirements.**

1. **Separate reviewer.** The critique is not performed by the agent that
   produced the work. A model asked to review its own output reproduces its own
   reasoning, the purest form of manufactured consensus. The report: AI "cannot
   be the sole verifier of its own output" (Glossary), and Box 9 recommends "a
   new session or a separate checking process".
2. **No write access.** The critique returns as a report. It cannot edit,
   soften or silently repair the work it reviews. That separation is what makes
   it worth having.
3. **Runs before the output moves**, not as a final polish after delivery.
   Box 5: verification "needed to take place before writing rather than being
   deferred to the final editing stage"; Box 9: "clear points for human review
   before the work proceeds".
4. **Disposition is recorded.** Every finding is logged with what was done
   about it — `accepted and fixed` / `accepted, not fixed, because…` /
   `rejected, because…`. A critique that can be silently discarded is not a
   gate. The critique report and its dispositions go into the audit trail
   verbatim.
5. **The critic can stop the work.** Its verdict may be `pass`, `revise`, or
   `human decision required`. The third is not a failure state; it is the
   critic doing its job.

### Option A — dedicated critic subagent (strongest)

If the `hpsr-critic` subagent is available (the `hpsr-research-team` plugin),
call it via the Agent tool before the output moves. It is read-only by design.
Give it: the paths of the output under review, the underlying sources and the
audit log, and the intended audience and stakes. File its final message
verbatim in the run folder (e.g. `NN_critique/critique-<stage>.md`), then
record the disposition of each finding.

### Option B — a critic subagent spawned by this skill

If no dedicated critic exists but the environment can spawn subagents, spawn
one with read-only tools and this instruction:

> You are an independent methodological reviewer. You did not produce this
> work and have not seen the reasoning behind it; do not reconstruct or excuse
> it. Review what is on the page against what is in the sources. Check, in
> order of severity: (1) traceability of load-bearing claims, spot-checking a
> sample; (2) contextual drift — does the output claim more than the source
> supports, even where nothing is false; (3) manufactured consensus — is
> disagreement preserved, do claims of consensus survive a count; (4)
> visibility bias — whose knowledge is missing, was the non-English / grey /
> LMIC pass real or perfunctory; (5) inference vs extraction — is correlation
> rendered as cause; (6) process integrity — does the audit log support the
> output or is it reconstructed varnish; (7) soundness of the specific method
> used, proportionate to stakes. Return a verdict (`pass` / `revise` / `human
> decision required`) and findings ranked by severity, each with the claim
> quoted, the evidence or its absence quoted, and a concrete fix. Separate
> confirmed errors from judgement calls — do not present methodological
> preference as defect. State what you checked and what you did not; your
> review is itself an AI output and subject to the same honesty. An honest
> kill is a success.

### Option C — degraded, single-session fallback (state that it is degraded)

If neither is available, run the critique as an explicit separate pass with a
clean read: re-read the output *and the sources* from disk rather than from
working memory, apply the seven checks above in order, and write the critique
to its own file before making any edit. Then record dispositions as normal.

This is weaker and the skill must say so in its output: *"critique was run in
single-session mode by the same agent that produced the work; it does not
provide independent review."* The honest label matters more than the
appearance of a gate — and it tells the user what to ask for next time.

## After the critique — triage, remediate, re-check

The critique does not edit the work; the producing agent does, under a routing
discipline. **Targeted edits, not a rebuild.** Do not regenerate the output
from scratch in response to a critique: regeneration discards the parts that
already passed verification, re-runs the drift risk across all of them, and
makes the re-critique meaningless because it is reading different text. Fix
what was found, where it was found.

Every finding gets exactly one of five routes, recorded in a ledger
(`scripts/critique_ledger.py` builds and enforces it):

| Route | When | What happens |
|---|---|---|
| `mechanical` | The correction is *determined* by the finding | The agent fixes it now: drop an unsupported claim, restore a hedge the source had, repoint a citation to the source it actually came from, add the count behind "most", separate an inference from an extraction. |
| `retrieval` | The gap is evidence, not judgement | Send back for more searching — but log it as a **critic-triggered search** with its own queries, and keep the finding visible in the ledger even once resolved. |
| `judgement` | Resolving it means choosing between defensible options, or the choice is consequential | Escalate to a human gate. The agent does **not** decide. |
| `limitation` | Real, and not fixable within this run | Accepted, not fixed — stated as a limitation in the output and carried into the disclosure and the defensibility close. A first-class outcome, not a failure. |
| `rejected` | The critic misread the method or the source | Allowed, with a written reason — but rejections go into the human packet regardless. The producing agent does not get the last word on its own critic. |

**The classification asymmetry.** The producing agent does the triage, because
it is the one with write access — so the rule that matters is the direction of
error. Calling a judgement call "mechanical" is the dangerous mistake; calling
a mechanical fix "judgement" only costs a human a minute. **When the route is
unclear, escalate.** Record the route for every finding, including the ones
that looked obvious.

**Bounded re-critique.** After remediation, run the critique once more — at
most twice. The second pass reads the **ledger as well as the revised text**,
so it can see what was rejected and why. Two limits are load-bearing: an
unbounded loop trains the work to stop drawing objections rather than to be
right (optimizing against the reviewer, not the evidence), and anything still
open after the last round goes to the human, not to another round.

**Terminal states.** The loop can end in `released`, `released with stated
limitations`, `held for human decision`, or `should not move` — the critic's
`human decision required` verdict surviving triage intact. A pipeline with no
way to reach the last two is not gated.

**The human packet.** Bound it the way any review gate is bounded — nobody
adjudicates forty findings. `judgement` and `rejected` rows only, ranked by
severity, each with the claim quoted, the critic's evidence, and the proposed
disposition; ask the reviewer to argue against the proposed disposition rather
than confirm it. If the gate is skipped, the ledger records `human decisions: 0`
and the output says so — it degrades honestly rather than silently.

Run `python scripts/critique_ledger.py --check <ledger.md>` before release: it
exits non-zero if any finding lacks a route or disposition, or if a `judgement`
row has no recorded human decision. A critique whose findings can be silently
dropped is not a gate, and that script is what makes the sentence structural.

### What goes in the deliverable

One line, always, even when the verdict is `pass`:

> **Critique.** Reviewed by <critic / single-session fallback> before release.
> Verdict: <pass | revise | human decision required>. <N> findings, <n> fixed,
> <n> accepted-not-fixed, <n> rejected. Full critique and dispositions:
> `<path>`.
