# The AI-for-HPSR disciplines (source reference)

This file holds the governing ideas from the WHO/Alliance report *AI for
HPSR* (v6 working draft, Part I especially) in the report's own language, so
that skills built or audited with this helper quote the source rather than
paraphrase it. Section pointers are to that draft; keep them when you cite.

## The five characteristic failures (§1.5)

These are not random errors; they are *derivations* — each arises where a
stable property of the tools meets a commitment of the field, which is why
they recur across the lifecycle and survive tool upgrades.

1. **Manufactured consensus.** Models mirror the user's framing and smooth
   over disagreement; because users draw on the same models, outputs converge.
   Dissent and minority positions quietly disappear. In HPSR, disagreement is
   often a finding.
2. **Personas are not people.** Generative systems simulate voices,
   stakeholders and samples fluently. Representation, consent and
   accountability can only come from people.
3. **Preparation is not participation.** AI automates the *materials* of
   engagement — drafting, organizing, translating, rehearsing — but the room,
   the relationship and the accountability stay human.
4. **Visibility bias.** Retrieval and generation are weighted toward
   well-indexed, English-language, high-income sources. Whose knowledge is
   recognized is at stake.
5. **Fluency is not accuracy.** Fluent, well-formed text is not evidence of
   grounding. The subtlest form is **contextual drift**: AI-assisted text
   makes a reform sound more targeted, causal or coherent than the source
   supports, even when no facts are fabricated — a negotiated compromise
   becomes "a strategy", a contested pilot becomes "evidence of scale-up",
   local realities drift toward generic global-health vocabulary. Because
   nothing is factually wrong, drift survives ordinary fact-checking.
   Verification must compare outputs to sources *for meaning*, not only
   accuracy.

Each failure has a discipline that answers it in Part II; each discipline
leaves **a record** — an audit trail of prompts, runs and human decisions,
plus proportionate disclosure — and it is that record, not the discipline
alone, that makes the answer demonstrable to coauthors, reviewers and
decision-makers (§1.5).

## The four commitments (§1.6)

A durable way to decide whether a use is defensible, since products and models
change too fast for tool-specific rules.

1. **Own the framing** — answers manufactured consensus and visibility bias.
   Framing authority stays with the practitioner: what the work is about, what
   counts as evidence, which actors matter, how categories are defined. Watch
   for the default categories and narratives models impose.
2. **Preserve the evidence** — answers fluency is not accuracy. A reviewer of
   any consequential output can recover provenance, setting, uncertainty,
   disagreement, and the distinction between extraction and inference.
3. **Keep legitimacy-bearing work human and participatory** — answers personas
   are not people and preparation is not participation. AI may translate an
   invitation, organize submissions, map arguments, keep a process log; the
   non-delegable part is the consequential judgement and the relationship
   through which it becomes valid.
4. **Govern according to stakes and autonomy** — cross-cutting; scales the
   response to all five failures. Oversight increases with the sensitivity of
   the data, the consequences of error, the autonomy given to the system, the
   scale and irreversibility of use, and the vulnerability of those
   represented. Proportionality, not convenience.

## The Defensibility Test (§1.6) — quote verbatim

> An AI-supported claim is defensible when the responsible people can explain
> how it was produced, justify the choices that shaped it, show how it was
> checked and accept responsibility for its use. A technically impressive
> output that fails this test should not be relied upon.

## The seven defensibility questions (§1.6) — quote verbatim

Before relying on an AI-supported output, the responsible team should be able
to answer:

1. **Purpose.** What research or policy purpose does the use serve, and is AI
   necessary or materially useful?
2. **Authority.** Who authorized the use, especially where sensitive data,
   community knowledge or consequential decisions are involved?
3. **Framing.** Who defined the question, categories, sources and exclusions?
4. **Evidence.** Can important claims be traced to appropriate sources, data
   or methods?
5. **Interpretation.** Which judgements were made by people with the relevant
   contextual and methodological expertise?
6. **Oversight.** Were verification, approval gates and records proportionate
   to the stakes and autonomy involved?
7. **Accountability.** Is a named person or institution prepared to explain,
   correct and stand behind the result?

These are the "defensibility matrix" a built skill should recommend/append at
the end of its outputs. `assets/defensibility-close.md` renders them ready to
paste.

## The verification ladder (§1.5, Figure 2)

Match checking to the stakes, autonomy and audience of the output. A
first-pass internal note needs lighter checking than a ministerial brief,
public report or manuscript. Quotations, citations, figures, claims of
consensus and summaries of contested evidence need particular care. Verify
*before* the output moves to the next stage — verification after circulation
is correction, which is costlier and rarer (§3.2.3).

## Non-use is a decision (§1.7)

Declining to use AI can be the methodologically and ethically stronger
position — e.g. where a method is constituted by human reflexivity (the 2025
refusal statement on reflexive qualitative research), where consent does not
cover machine processing, or where community authority or institutional
independence is at stake. Disclosure is **symmetric**: record a short
*non-use record* — the proposed task, the concern, who was consulted, whether
mitigations were considered, the alternative chosen. A skill that can decline
is more defensible than one that cannot.

## Agentic safeguards (§2.1.5)

When a skill removes the human between steps (spawns subagents, runs
unattended), four safeguards translate into four requirements:

1. **Decision gates** — the human is consulted at defined points, not none.
2. **Require the log** — the process log is a *required output*, written as
   the run proceeds: queries as executed, screening/coding decisions with
   reasons, provenance and read-depth of every source, and model name, version
   and run date. The log is what makes an independent second verification pass
   possible.
3. **Bounded tools** — the tools the agent may call are named and limited.
4. **Intact attribution** — sources and authorship are preserved through the
   chain, not laundered into fluent summary.

The rule: the more autonomy the tool is given, the more explicit the method
statement, the checkpoints and the log must be.

## The four working habits (§3.2.3)

What a defensible skill automates so the human doesn't have to remember:

- **Log as you go** — record each substantive AI use at the moment of use; an
  entry takes a minute then and is unrecoverable a month later.
- **Verify before the output moves on** — check before a coded transcript
  feeds interpretation, before a summary reaches a coauthor.
- **Write the disclosure while the work is fresh** — it is more accurate, and
  it forces the question of whether the use was defensible while there is
  still time to redo the step.
- **Record the decisions not to use** — a documented "no, because" is as much
  a mark of literacy as skilled use.

## What makes a task a skill rather than a prompt (skills-candidates memo)

Useful when advising whether to build a skill at all. A task earns a skill
when it has: (1) a source-retrieval step, (2) a repeatable multi-stage
pipeline, (3) verifiable intermediate outputs, and (4) enough recurrence
across teams to justify maintenance. A prompt asks a model to behave; a skill
makes the behaviour structural — the method statement, source hierarchy,
decision gates and process log are built in rather than asked for. Tasks that
are single-shot and judgement-adjacent (persona stress-testing, brief
tailoring, question generation) are deliberately left as prompts, because
making them agentic would automate the parts that must stay with people.
