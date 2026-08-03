# Rapid review report template

Produce the report in this structure. Lead with what a decision-maker needs;
keep methods transparent but out of the way. Apply WHO house style and the
avoid-ai-phrases pass to the prose. Every evidence claim carries its source and
its **read level** (full text vs abstract-only).

```
# Rapid review: [question in plain language]

## Key messages
3–6 bullet points a policy-maker can act on. Each states the finding and the
confidence in it (high / moderate / low / very low). No jargon.

## How this review was made, and how to read it
*(Include this note verbatim in every report — it is what makes the confidence
ratings honest.)*

This is an AI-assisted **rapid review** — a deliberately streamlined evidence
review, not an exhaustive systematic review. Searching, screening, data
extraction, and drafting were carried out by an AI system following the
WHO/Alliance guide *Rapid reviews to strengthen health policy and systems*, with
the searches, record accounting, and per-study extraction recorded in the
appendix and accompanying files. The confidence ratings (GRADE-CERQual for
qualitative findings; GRADE for effect estimates) are the AI's **starting
judgements** — evidence-anchored and shown with their reasoning so they can be
checked — **not final verdicts.** They, along with the inclusion decisions and
extracted values, are meant to be reviewed and, where needed, corrected by the
review team before the findings are relied on. Each claim indicates whether it
rests on full-text or abstract-only reading. Treat this as a rigorous first pass
that accelerates expert review, not a substitute for it.

## Background and question
Why this was asked, who for, and the decision it informs. The refined question
and the framing used (PICO / SPICE / realist).

## What we did (methods at a glance)
- Databases and dates searched (Europe PMC + OpenAlex), the exact search
  string, and — as the coverage statement — how many included studies each
  source contributed uniquely (from merge.py's coverage block). If the optional
  grey-literature layer was used, list the sources/queries/date searched, how
  many grey items were included and at what credibility tiers, and note its
  lower reproducibility; if it was skipped, say so.
- Inclusion / exclusion criteria.
- **Shortcuts taken and why** — date/language/design limits, single-reviewer
  screening, OA-only full text, no grey literature, etc. This subsection is
  mandatory; it is what makes this a rapid review rather than an unaccountable
  summary.
- Screening approach: rigorous (two differentiated passes + arbiter + human
  verification) or fast (single pass + verification). For rigorous mode, report
  inter-pass agreement and Cohen's kappa (with how the passes were
  differentiated) and how many disagreements the arbiter resolved. For both,
  report how many records the human verified and how many model calls were
  overturned.
- Numbers: records identified → screened → included (PRISMA-style flow).

## Findings
Narrative synthesis organised by sub-theme or by question, not study-by-study.
No vote-counting. Discuss why studies agree or differ (population, setting,
design, quality). For each key claim, note the confidence and whether it rests
on full-text or abstract-only reading.

## Evidence / effect-size table
| Study | Year | Design | Setting/Country | Tax instrument | Effect size | Read level | Confidence |
|-------|------|--------|-----------------|----------------|-------------|------------|------------|

For "how big / at what levels" questions include the actual quantitative effect
sizes (elasticities, % changes, pass-through, ORs/RRs with CIs), not just a
direction. This table is generated from the extraction data
(`extract.py --format md`); the full per-article extraction ships as a CSV
(`extraction.csv`).

## Confidence in the evidence
One row per key finding. For qualitative/mixed findings this is a GRADE-CERQual
assessment (methodological limitations, coherence, adequacy, relevance); for
effect questions, GRADE (risk of bias, imprecision, inconsistency, indirectness).
The skill **assigns** the overall rating (high / moderate / low / very low) with
per-component reasoning and an evidence trail; the team reviews and can adjust it.

## Limitations
The standing four (coverage / OA-only full text / single-reviewer / first-pass)
plus any specific to this review. Be concrete about what might have been missed —
including whether gaps concentrate in particular regions, languages, or evidence
types. State the **languages searched** and, where non-English terms were
machine-translated or non-English studies machine-read, flag that key ones need
in-language human verification.

## Implications for policy and practice
What follows for the decision at hand. Keep **generalization** an explicit,
bounded judgement: state for each finding whether it likely travels (shared
mechanism, comparable context/institutions) or is context-specific and should
travel only with caution — do not present a cross-study pattern as automatically
transferable. Flag where evidence is thin and a fuller review or primary research
would be warranted.

## AI-use disclosure
In the spirit of PRISMA-trAIce / RAISE: which steps were AI-supported (search-term
expansion, screening, extraction, appraisal, GRADE/CERQual assessment, drafting)
and which were human-led; what the human verified and the validation-sample sizes;
how many AI calls were overturned; and residual uncertainty. Make clear the line
between AI organising the evidence and the team making the claims from it.

**Stamp the run:** name the **model and version** that conducted the review and
the **date it was run** — AI capability drifts, so a reader needs to know which
system produced these judgements. (Recorded in `scope.json` at kickoff.)

## References
Full citations for included studies. Cite the method basis: Tricco AC, Langlois
EV, Straus SE (eds). Rapid reviews to strengthen health policy and systems: a
practical guide. Geneva: WHO; 2017.

## Search appendix
The **auto-logged search table** (from `searchlog.py` — every executed search
with its effective query, filters/sort, total hit count, and date), plus the
record accounting and evidence-map counts, so the review is reproducible and
auditable. Include web / grey-lit searches in the log too. Don't hand-reconstruct
the queries — render them from the log.
```
