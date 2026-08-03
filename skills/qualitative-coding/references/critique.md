# The critique gate — mechanics

Read this before running Critique A (draft codebook, before Gate 2) or
Critique B (draft report, before delivery). The discipline is from the
WHO/Alliance AI-for-HPSR guidance; this file adapts it to this pipeline.

## Why it is not another verification pass

`verify_quotes.py` asks whether a string is really in the response.
`--drift-flags` asks whether one code claims more than its anchor supports.
Neither asks the questions that decide whether the analysis is any good:

- Did the synthesis smooth a disagreement the passes actually had?
- Is the "stable core" stable, or just the default carving a model produces
  for this topic — would any six lenses have landed there?
- Whose responses are absent from the structure? Did the non-primary-language
  units get coded or quietly dropped?
- Do the code *names* import a framework the data doesn't support?
- Does the audit log actually support the report, or was it written to look
  like a trail?
- Are prevalence claims backed by the counts, and do "most respondents"
  statements survive a count?

Those are judgements. A model asked to review its own analysis reproduces the
reasoning that produced it — the purest form of manufactured consensus. Hence
a separate reviewer, with no ability to edit the work.

## Requirements

1. **Separate reviewer** — not the agent that built the codebook or wrote the
   report.
2. **No write access.** The critique comes back as a report. It cannot edit,
   soften or silently repair anything.
3. **Runs before the artifact moves** — before Gate 2, before delivery. Not as
   a final polish afterwards.
4. **Every finding routed and dispositioned** in the ledger.
5. **The critic can stop the work.** Verdicts are `pass`, `revise`, or
   `human decision required`. The third is the critic doing its job.

## Wiring — use the strongest available

**Option A — `hpsr-critic` subagent** (the `hpsr-research-team` plugin). Call
it via the Agent tool. It is read-only by design. Give it: the artifact under
review, the source data, `AUDIT_LOG.md`, the pass files, and the declared
audience and stakes. File its final message verbatim to
`07_critique/critique-<A|B>-round<n>.md`.

**Option B — a read-only subagent spawned by this skill.** Same inputs, with
this instruction:

> You are an independent methodological reviewer of a qualitative coding
> analysis. You did not produce this work and have not seen the reasoning
> behind it; do not reconstruct or excuse it. Review what is on the page
> against the source data and the audit log. Check, in order of severity:
> (1) traceability — can each load-bearing claim be traced to specific coded
> responses; spot-check a sample of quotes against the raw data yourself;
> (2) contextual drift — does a code name, theme label or report sentence
> claim more than the responses support, even where nothing is fabricated;
> (3) manufactured consensus — was disagreement between passes preserved or
> smoothed; do the minority and deviant codes survive into the structure; does
> "most respondents" survive a count; (4) visibility bias — whose responses
> are missing from the structure; what happened to non-primary-language units,
> short answers, and refusals to leading items; (5) framing — do the code
> names import a framework the data doesn't support, or the project brief's
> vocabulary rather than the respondents'; (6) inference vs extraction — is it
> clear which statements are respondents' and which are the analyst's;
> (7) process integrity — does the audit log support what the artifact claims,
> including how many units a human actually read. Return a verdict (`pass` /
> `revise` / `human decision required`) and findings ranked by severity, each
> with the claim quoted, the evidence or its absence quoted, and a concrete
> fix. Separate confirmed errors from judgement calls — do not present
> methodological preference as defect. State what you checked and what you did
> not. An honest kill is a success.

**Option C — single-session fallback (degraded).** No subagent mechanism
available. Re-read the artifact *and the source data* from disk rather than
from working memory, apply the seven checks in order, and write the critique
to `07_critique/` **before making any edit**. Label the ledger's reviewer field
`SINGLE-SESSION` and state in the methods: *"critique was run in
single-session mode by the same agent that produced the work; it does not
provide independent review."* The honest label is worth more than the
appearance of a gate.

## Routing

`python scripts/critique_ledger.py --init 07_critique/<critique>.md` builds the
ledger. Extraction is heuristic — confirm the finding count against the
critique before working from it. One route per finding:

| Route | Test | Action here |
|---|---|---|
| `mechanical` | The correction is *determined* by the finding | Fix now with a targeted edit: drop the unsupported claim, restore the hedge, repoint the anchor, add the count. Never regenerate the codebook or report wholesale. |
| `retrieval` | The gap is evidence, not judgement | Back to the data: re-read the residual pass, re-run a lens over the units in question, recount. Log as a critic-triggered step in `AUDIT_LOG.md`. |
| `judgement` | Defensible codings conflict, or the choice is consequential | To the user — Gate 2 packet (Critique A) or a short packet (Critique B). The pipeline does not decide. |
| `limitation` | Real, not fixable in this run | Into the report's limitations and the defensibility close. A first-class outcome. |
| `rejected` | The critic misread | Written reason required; still goes in the human packet. |

**Classification asymmetry:** misrouting a judgement call as `mechanical` is
the dangerous error; the reverse costs a reviewer a minute. **When unclear,
escalate.**

## Bounds and terminal states

Re-critique once after remediation, twice at most, giving the critic the
ledger as well as the revised text. An unbounded loop optimizes the work
against the reviewer instead of against the evidence. Anything still open
after the last round goes to the user, not to another round.

The gate ends in one of: `released`, `released with stated limitations`,
`held for human decision`, or `should not move`. A pipeline with no path to
the last two is not gated.

Before anything leaves: `python scripts/critique_ledger.py --check
07_critique/<ledger>.md` — non-zero exit on any dropped finding or any
`judgement` row without a recorded human decision.
