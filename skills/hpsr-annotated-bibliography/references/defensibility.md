# Defensibility

The AI-for-HPSR manual sets a single test for AI-supported work:

> **The defensibility test.** An AI-supported claim is defensible when the
> responsible people can explain how it was produced, justify the choices that
> shaped it, show how it was checked and accept responsibility for its use. A
> technically impressive output that fails this test should not be relied upon.

An annotated bibliography is AI-supported work, so it has to pass. Here is what
the manual's four commitments mean for *this* product.

## 1. Own the framing

Framing authority stays with the practitioner, and **for a bibliography the
curation *is* the framing.** Choosing the topic boundary, the themes, the
languages, which sources earn a place and which don't — these are framing acts,
not clerical ones. The manual is explicit that a bounded corpus improves grounding
but does not make the corpus complete or neutral, **so what was excluded, and why,
is part of the framing to be defended.**

In practice:
- The user (not the model) sets the purpose, the boundary and the themes; propose,
  don't impose, and refine themes once the real clusters appear.
- State the inclusion boundary in the front matter — and what falls outside it.
- Name what is likely missing: languages not searched, sources not used, settings
  under-represented. Check the assembled set for skew and go looking for the gap
  rather than letting the search's biases become the bibliography's.

## 2. Preserve the evidence

A reader must be able to tell what rests on what. For a bibliography that means
three things ship with every entry, not as extras but as the product:

- **Provenance** — which source found it, and in which round (database search,
  snowballing, grey literature, GIM, Scholar). The search log records what was
  run; the `provenance` field records what each entry came from.
- **Read level** — `full_text` / `abstract_only` / `metadata_only`. Annotations
  never claim more than the read level supports. This is the commonest silent
  failure: an abstract-only entry describing what the discussion argues.
- **A resolvable link** — so any claim in an annotation can be checked at source.

Keep description separate from judgement: `summary` is what the source says,
`caveats` is what you think about it. And watch for **contextual drift** — wording
in an annotation that changes the meaning or strength of the source. That is what
the verification spot-check is for.

## 3. Keep legitimacy-bearing work human

Selection and characterisation of a field's literature is a scholarly judgement.
The skill drafts; **the team curates and owns the result.** Entries are a starting
point, and the output says so. Where a bibliography will underpin a chapter, a
proposal, or a policy position, the named humans are accountable for what it
includes and excludes — the model's capability to select is not authorization to
decide.

## 4. Govern according to stakes and autonomy

Oversight scales with consequence. An annotated bibliography is usually **lower
stakes than an evidence review** — it characterises literature rather than making
effect claims a decision rests on — which is exactly why this skill's trace is
proportionate: search log, provenance, read levels, links, and a verification
spot-check, but **no PRISMA accounting, no confidence ratings, no methods
report.** That is proportionality, not laziness.

Scale *up* when the stakes rise: a bibliography underpinning a published manual,
a funding decision, or a policy position warrants fuller verification (check every
entry, not a sample), a named human reviewer per theme, and explicit sign-off.

## Before you ship: the seven questions

The manual asks a responsible team to answer these before relying on an
AI-supported output. Answer them for the bibliography, briefly, in the front
matter or the covering note:

1. **Purpose.** What is this bibliography for, and is AI use materially useful?
2. **Authority.** Who commissioned it and who will stand behind it?
3. **Framing.** Who defined the topic, themes, inclusion boundary and exclusions?
4. **Evidence.** Can each annotation be traced to its source (link + read level)?
5. **Interpretation.** Which judgements were made by people with the relevant
   contextual and methodological expertise?
6. **Oversight.** Was verification proportionate to the stakes — what was checked,
   and how much?
7. **Accountability.** Is a named person or institution prepared to explain,
   correct and stand behind it?

A note the manual makes and this skill inherits: agreement between two models, or
across repeated runs, **is not validation** — systems can agree because they
reproduce the same dominant sources and the same errors. Validation needs
evidence, methods or human expertise external to the model.
