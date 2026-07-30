# Screening protocol

How to decide which studies are included. The mechanical parts (agreement,
Cohen's kappa, disagreement set, verification sampling) are handled by
`scripts/screen_util.py`; this file governs the *judgement*.

## Why not just run two identical passes

Dual independent screening is valuable in a systematic review because two humans
have **independent error sources** — they miss different things, so a
disagreement flags genuine ambiguity. Two runs of the *same model on the same
prompt and same text are not independent*: their errors correlate, so they
agree easily — including on the same mistakes. That produces a comfortable kappa
that means little. Independence must be **engineered**, or dual screening is
ceremony without substance.

**Default to the differentiated multi-pass mode below.** Single-reviewer
screening misses ~8–20% more eligible studies; for a human that recall cost buys
a real time saving, but for an AI a second differentiated pass is nearly free, so
paying the recall cost to "go fast" is a false economy. Use single pass +
verification only when there's a genuine resource constraint, and declare it.

## Before screening: operationalize the criteria

Write an explanation-and-elaboration note that turns each inclusion/exclusion
criterion into a concrete test with examples of borderline in/out cases. This
is what keeps calls consistent (the guide recommends it) and is what each pass
and the arbiter apply. **Pilot** on ~10 records first; if agreement is poor,
the criteria are ambiguous — fix them before screening the full set.

Two hard rules from the guide:
- **Never screen on results.** Eligibility is about scope and design, not
  whether findings are positive/convenient.
- **When in doubt, include.** A wrong include is cheap (caught later at full
  text); a wrong exclude is silent and permanent.

## Decision record (every pass emits this per study)

```json
{"id": "...", "decision": "include|exclude|unclear",
 "criterion": "which criterion drove the call",
 "confidence": "high|medium|low",
 "evidence": "short paraphrase/quote from title/abstract/full text",
 "read_level": "full_text|abstract_only|metadata_only"}
```
Confidence and evidence are not decoration — they route low-confidence calls to
human review and make every decision auditable.

## Rigorous mode: two differentiated passes + arbiter + human

1. **Pass A — sensitivity-leaning.** Instruction: include unless it clearly
   fails a criterion. Screens on the best available text.
2. **Pass B — specificity-leaning.** Instruction: exclude unless it clearly
   meets every criterion. Decorrelate further where possible: screen full text
   when OA (A can use abstract), and/or run a **different model**. Run the two
   passes as independent subagents if available; otherwise sequentially in
   separate contexts so B does not see A's calls.
3. **`screen_util.py passA.json passB.json`** → agreement, kappa, the
   disagreement set (`to_arbiter`), shaky agreements, and a verification sample.
4. **Arbiter pass** — adjudicates *only* `to_arbiter`. Must state its reasoning
   against the operationalized criteria. Tie-break is conservative: **include /
   carry to full text.** The arbiter is a fresh pass, not one of A or B.
5. **Human is the true second reviewer.** Surface `to_human_total`
   (disagreements + shaky agreements + verification sample). The human's calls
   override the model's. Log corrections.

## Fast mode: single pass + verification

One screening pass emitting the decision record above, then
**`screen_util.py single_pass.json`** draws the human review set (all
low-confidence/unclear + a random sample of confident calls). This is the
rapid-review shortcut the guide sanctions — declare it, and report that
single-reviewer screening misses ~8–20% more eligible studies than dual.

## Report these screening metrics

- Mode used (rigorous / fast) and why.
- Inter-pass raw agreement and Cohen's kappa (rigorous mode), with a note on how
  the passes were differentiated — kappa is meaningless without that.
- Number sent to the arbiter and how ties were broken.
- Human verification: how many records checked, and how many model calls the
  human overturned.
- Keep the decision log (borderline calls + rationale) in the search appendix.

## Ranking and the screening log

**Ranking.** Rank survivors **relevance first**. Citation weight is used only
*within* the relevant set to surface landmark syntheses — never as the primary
sort (on a full-text database that just surfaces famous but off-topic papers).
Then recency, design-appropriateness, and full-text availability.

**Landmark seeding.** A relevance-sorted, recent-weighted search buries older
highly-cited reviews. Run one date-unrestricted pass per stream aimed at the key
syntheses so effect-size anchors aren't missed.

**Logging (required for the audit trail).** Record every screening decision to a
screening log — `{id, stage: title_abstract|full_text, decision: include|exclude,
reason}`. These exclusion reasons are what `scripts/prisma.py` turns into the
PRISMA record accounting; without the log there is no defensible flow diagram.
