# The critic pass (independent adversarial review)

Before the bibliography is built, it goes through one review of a different kind
from the self-checks. `verify.py`, link-checking and `annotate.py --check` are the
skill inspecting its *own* work — they catch mechanical faults but share the
skill's blind spots. The critic pass is **adversarial and independent**: it reads
the assembled entries and their sources and tries to find what's wrong, working
from the *outputs and sources only* — not from the reasoning that produced them.
That independence is the whole point; it's why it catches things the self-check
can't.

This mirrors the `hpsr-critic` agent in the `hpsr-research-team` plugin (a
read-only adversarial methodological reviewer that never sees the drafting
rationale). **If that plugin is installed, delegate to `hpsr-critic`** and file
its critique. Otherwise, run the pass yourself against the checklist below — but
run it as a critic: assume something is wrong and go find it.

## What the critic looks for

Things the mechanical checks structurally cannot see:

- **Curation skew and indefensible exclusions.** Is the set tilted — all
  high-income settings, one discipline, one decade, one methodological tradition?
  Is a major position, author or region missing? *What was excluded, and would you
  defend the exclusion out loud?* (The curation is the framing; this is where it's
  tested.)
- **Read-level overreach.** Does any `abstract_only` entry describe what the
  discussion argues, the limitations section says, or the appendix contains?
  Re-open the source for a sample and check the annotation could have been written
  from what was actually read.
- **Contextual drift.** Does an annotation shift the meaning or strength of the
  source — a pilot described as "evidence of scale-up", a qualified association as
  an effect, a single-country study generalised, local specifics flattened into
  generic global-health vocabulary? Meaning, not just fact.
- **Framework / insight claims that don't hold.** Does the `framework` field name
  something the source actually uses or offers, or is it invented plausibility?
  Does the `hpsr_insight` say something real and specific, or is it a generic "this
  is relevant to health systems" that would fit any entry?
- **False balance and smoothed disagreement.** Where sources conflict, does the set
  show it — or has it been tidied into a false consensus? Are minority or
  dissenting positions present and marked as such?
- **Theme structure that flatters a conclusion.** Do the groupings organise the
  literature honestly, or do they arrange it to tell a tidier story than the
  evidence supports?

## How to run it

1. Give the critic the **entries and their sources**, not the notes on how they
   were chosen or written.
2. It produces `critique.md` — findings by category, each tied to a specific entry
   or to the set as a whole, with a verdict per finding: `revise`,
   `human decision required`, or `pass`.
3. **File `critique.md` verbatim, always.** Never soften, summarise it away, or
   overrule it silently — even for findings you go on to fix. The critique is a
   preserved artefact that ships; the point of an independent pass is lost if the
   thing it critiqued can make it disappear.

**Then — and this is the part that matters — the skill does NOT just implement
everything the critic says and ship.** Route findings by *kind*, because acting on
some of them is itself a judgement that isn't the drafter's to make:

- **Entry-level, mechanical `revise` findings** — a dead link, a slipped-through
  retraction, an annotation that overreaches its read level, a drifted phrase
  ("pilot" → "evidence of scale-up"), a `framework`/`hpsr_insight` that misnames
  what the source offers. **Implement these**, then **re-run the self-check on the
  changed entries only** (`verify.py` + `annotate.py --check`) so a fix doesn't
  ship unchecked, and **log what changed** in `AUDIT_LOG.md`. They still appear in
  the verbatim critique.
- **Set-level / framing `revise` findings and every `human decision required`** —
  curation skew, an exclusion the critic calls indefensible, false balance,
  smoothed-over disagreement, theme structure that flatters a conclusion. **Do not
  auto-fix these.** Acting on them means re-searching, re-including, or
  re-framing — curation decisions the user owns. They go to the user at the
  pre-delivery gate (6c), undiluted, with the critic's wording.
- **Bound the loop.** Run the implement-and-re-check cycle **once**. If the critic
  still flags the same class of problem after one revision, don't loop again —
  send it to the user as an unresolved finding. No silent re-critiquing to a pass.
4. Record in `AUDIT_LOG.md`: that the critic ran, its verdicts, which findings the
   skill implemented (and the re-check result), and which went to the user.

At the pre-delivery gate the user sees the **verbatim critique and what was done
about it** — the entry-level fixes that were made, and the set-level findings still
open for their decision. Never a laundered "critic ran, all clear." The critic
does not get a veto over the user; it gets the user's *attention*, and the user's
sign-off is on the record the critic produced, not a cleaned-up summary of it.
