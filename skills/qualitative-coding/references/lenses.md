# Lens library for multi-pass coding

A lens is a deliberate analytic stance given to one coding pass. Varying
lenses across passes is what makes convergence informative: a theme that
survives six different ways of looking is robust; a theme only one lens can
see is either an artifact or a genuinely lens-dependent insight — the
synthesis phase decides which, the fan-out just has to surface it.

## Broad and narrow lenses

Every lens is labelled **broad** or **narrow**. This label is not decorative —
`references/synthesis.md` uses it to compute stability, and narrow lenses are
excluded from the denominator so they cannot drag a mainstream code's score
down or make a minority code look weak.

- **Broad** — codes the whole dataset. `open-semantic`, `open-latent`,
  `deductive-framework`, `temporal`, `valence-emotion`, `language-discourse`.
- **Narrow** — codes selectively by stance, leaving most of the data
  untouched on purpose. `equity`, `actor-stakeholder`,
  `process-implementation`, `deviant-case-hunter`, `resource-economic`,
  `instrument-critique`.

Each lens also carries a **task type** — `deductive` (structured, rule-
following) or `interpretive` (judgement-heavy). Model reliability is measurably
higher on the first than the second, so carry the label into the divergence map
and let readers discount accordingly. Label; do not arithmetically weight.

## How to pick the roster

1. Slots 1–2 are fixed: `open-semantic` and `open-latent`.
2. If the project brief includes a framework, prior codebook, survey
   constructs, or a theory of change: add `deductive-framework`.
3. Read the project brief for signals and fill the remaining slots with the
   most relevant lenses below. Log the roster and the reason for each pick
   in the audit log. Prefer lenses that could plausibly disagree with each
   other over near-duplicates.
4. If the user names concerns ("we care about equity", "this is about
   implementation barriers"), those lenses are mandatory picks.
5. For consultation, review, feedback or public-comment data, add
   `instrument-critique` as a standing pick.
6. Keep at least three **broad** lenses in any roster of six or more, or the
   stability denominator becomes too small to mean anything.

## Core lenses

### open-semantic (always run) — *broad, deductive-leaning*
Inductive, descriptive, close to the surface of the text. Code what
respondents explicitly say, in terms close to their own words. Do not
interpret motives or read between lines. Good baseline for "what is in the
data".

### open-latent (always run) — *broad, interpretive*
Inductive but interpretive. Code underlying meanings, assumptions, and
patterns beneath the explicit content — what the responses are *about* at a
conceptual level. Instructed to justify each latent code with the textual
evidence that licenses the interpretation.

### deductive-framework (run when a framework exists) — *broad, deductive*
Anchored to the project's framework, prior codebook, or instrument
constructs. Code responses into the framework's categories; equally
important, keep a running "does not fit the framework" list — the residue is
often the finding.

## Optional lenses (choose by project brief)

### equity — *narrow, interpretive*
Who benefits, who is burdened, who is missing. Attend to differential
experience by group (gender, geography, cadre, income, disability, language),
power asymmetries, and voices the framing of the question may exclude.

### actor-stakeholder — *narrow, deductive-leaning*
Code by who acts and who is acted upon: which institutions, roles, and
relationships respondents invoke; where responsibility, blame, and trust are
placed; alliances and oppositions implied.

### process-implementation — *narrow, deductive-leaning*
Barriers, facilitators, workarounds, sequencing. What respondents say about
how things actually get done versus how they are supposed to work.

### temporal — *broad, deductive-leaning*
Change over time: before/after framings, trajectories, anticipations and
fears about the future, references to specific events or reforms.

### valence-emotion — *broad, interpretive*
Emotional register and evaluative stance: satisfaction, frustration,
resignation, pride, fear. Code intensity as well as direction. Useful when
the project cares about acceptability or morale.

### deviant-case-hunter — *narrow, interpretive*
Explicitly contrarian pass. Hunt for responses that contradict what a naive
reading of the dataset would conclude: minority positions, outliers, ironic
or ambivalent answers, respondents who answer a different question than
asked. Its codebook is expected to be small and sharp.

### resource-economic — *narrow, deductive-leaning*
Costs, funding, scarcity, allocation, incentives — anything respondents say
about money, staffing numbers, supplies, and trade-offs.

### language-discourse — *broad, interpretive*
How things are said: metaphors, recurring phrases, jargon vs. lay framing,
hedging. Useful for consultation submissions and politically loaded topics.

### instrument-critique — *narrow, deductive-leaning*
Code respondents who answer the exercise rather than the question: rejection
of the framing, objection to the categories offered, refusal to prioritize or
rank, complaint that the options are loaded, and null answers to items that
presuppose their own answer. Standing pick for consultation, review and
feedback data, where this material is reliably present and reliably lost by
content-only reading — the responses concerned are often the most considered
in the dataset. Its codebook is expected to be small.

## Pass prompt template

Give every pass the same skeleton so outputs are comparable:

```
You are one of N independent qualitative coders. You will NOT see the other
coders' work; do not try to guess it. Code the dataset below through this
lens only:

<lens name + full lens instructions>

Project brief (context, research question, audience):
<brief>

Data (each response has a stable ID):
<data or documented sample>

Return a candidate coding structure:
- Hierarchical codes (theme → sub-code where warranted), each with:
  name; definition (1–2 sentences); inclusion/exclusion notes; 2–3 verbatim
  example excerpts WITH response IDs (copy exactly, do not paraphrase);
  rough prevalence (rare / occasional / common / dominant).
- A "surprises and minority observations" section: anything that cut against
  the grain of the dataset, however small.
- Do not force coverage: it is fine — and for narrow lenses expected — to
  leave responses uncoded if the lens has nothing to say about them.
- Do not code more than the response says. If a response is short or vague,
  either code it narrowly or leave it; a code that generalizes beyond the
  text will pass quote verification and still be wrong.
```

If using the Workflow tool, wrap this in a JSON schema (codes[], surprises[])
so returns are structured. Keep prevalence qualitative at this stage — real
counts come from Phase 3, by script.

**Running a pass on another model.** This prompt is self-contained and
model-agnostic. To strengthen the agreement claim, paste it into a different
assistant with one lens filled in, save the output to
`01_passes/pass-<k>-<lens>-<model>.md`, and record the model name and date in
the audit log. Cross-model agreement is worth more than cross-lens agreement,
because two systems fail differently where two lenses on one system may not.
This is a manual step by design: the skill makes no API calls and requires no
keys, so it can be distributed as a folder and run anywhere.
