# The AI-for-HPSR disciplines: source reference

This file holds the ideas this skill builds on, in two clearly separated layers:

- **Part A: from the published report.** *Artificial intelligence for health
  policy and systems research: equitable and responsible use* (WHO/Alliance,
  2026; CC BY-NC-SA 3.0 IGO). Quotations are verbatim, with section, box and
  printed page numbers. The full text is in `report-full-text.md`; search it
  before quoting anything not listed here.
- **Part B: Alliance practice extending the report.** Devices the Alliance
  developed while drafting the report (in earlier working drafts) and in
  building its skills library. They are **not report text**. Each one names the
  report passage it builds on. When a skill or output uses them, attribute them
  to the Alliance's practice, never to the report.

Never present Part B as a quotation from the report. If you cite the report,
cite Part A or the full text, with its section or box number.

How to cite the report: *Artificial intelligence for health policy and
systems research: equitable and responsible use. Geneva: World Health
Organization; 2026. Licence: CC BY-NC-SA 3.0 IGO.*

---

# Part A: from the published report

## The six principles (§2.1, Fig. 2, pp. 7–10)

1. **Make context part of analysis.** "It falls to researchers first to
   determine which institutions, actors, historical developments and wider
   conditions are relevant; to provide or retrieve appropriate sources; and to
   define the boundaries of comparison." Supplying sources "does not mean that
   the context has been fully represented. Important knowledge may be tacit,
   contested, poorly represented or unavailable in digital form."
2. **Advance equity: broaden whose knowledge counts and attend to power.**
   "Retrieval and generation systems may privilege well-indexed,
   English-language sources and knowledge produced in better-resourced
   settings." Researchers "can therefore examine what is absent and actively
   seek sources and perspectives that are poorly represented."
3. **Strengthen participation and collective inquiry.** "AI cannot confer
   legitimacy, represent people who have not participated or replace
   relationships." Personas "may also help researchers anticipate questions or
   test materials, provided they are not treated as substitutes for real-life
   participants."
4. **Use AI to extend, challenge and complement human judgement.**
   "Responsibility for research questions, interpretation and consequential
   conclusions remains with accountable researchers." "Where an AI system
   undertakes several steps independently, oversight also involves attention
   to the intermediate decisions through which the result is produced."
5. **Build verification and traceability into the method.** "Verification
   works best when planned as part of the method." "An AI-supported analysis
   may contain accurate facts while still overstating what the evidence
   demonstrates." "Agreement between AI systems and responses does not
   establish accuracy." "A complete research record shows how AI was used,
   what was checked, who undertook or oversaw the verification, how
   discrepancies were resolved and who approved the findings."
6. **Protect research data, confidentiality and participants' rights.**
   Before use, understand "where and how data will be processed and stored,
   who may have access, whether data may be retained or used for model
   training, and whether the proposed use aligns with consent,
   confidentiality, data-protection and institutional requirements." "Where
   these conditions cannot be established or appropriate safeguards cannot be
   maintained, the data are not suitable for entry into the AI system."

## Definitions that set the bar (Glossary, pp. x–xi)

- **Verification:** "AI may assist but cannot be the sole verifier of its own
  output." This is the report's basis for a separate critic (check 11).
- **Traceability:** "The ability to follow how an AI-supported output has been
  produced, including the sources, instructions, analytical steps,
  intermediate outputs, revisions and human decisions involved."
- **Harness:** software that "can introduce rules or human checkpoints" and
  "can turn a general-purpose model into a more structured research workflow."
  A skill is a harness in this sense.
- **Context vs model context:** the report keeps them apart. Model context is
  "only the information available to an AI model"; context is the social,
  political, institutional and historical circumstances of the system studied.

## Fluency and drift

- "Fluency is not evidence of accuracy" (§1.1, p. 3).
- **Contextual drift (Box 5, p. 23):** "Draft material could present a reform
  as more targeted, more clearly causal or more coherent than was supported by
  the source, even where no individual statement was factually incorrect.
  Verification therefore needed to take place before writing rather than being
  deferred to the final editing stage."
- **Unwarranted coherence (§2.2.5 Limits, p. 23):** "Automated summaries may
  present an evidence base as more settled than it is by reducing areas of
  disagreement, incorporating divergent cases into broad categories and
  producing a more consistent narrative than the underlying studies support."
  Models "systematically overgeneralize findings when summarizing scientific
  evidence".

## Disagreement and minority views

- §2.2.1 Limits (p. 13): "Frequently expressed concerns are not necessarily the
  most important." "Minority, dissenting and under-represented perspectives
  therefore warrant deliberate attention by researchers, including checking AI
  summaries against the underlying material."
- §2.2.4 Limits (p. 20): treating differing accounts "as outliers may therefore
  obscure structural inequalities."
- Variation is a signal, not noise: "repeating the same exercise with the same
  model can also produce different sets of questions" (§2.2.1, p. 13).

## Preparation, personas and legitimacy

- §2.2.1 Limits (p. 13): "The principal limitation of AI use in research
  priority setting is that it cannot confer legitimacy."
- §2.2.6 Limits (p. 26): "Improved preparation may then strengthen
  engagement, but it does not alter the relational and political character of
  the process." "Where a community perspective is absent, the appropriate
  response is direct participatory engagement."

## Practical tips (Box 9, p. 34)

The skill-relevant tips, verbatim headings: "First check where your data go."
"Specify the task and the expected output." "Provide the source material."
"Define the framework in advance." "Pilot and refine the approach before using
it at scale" (on material "for which the expected results are known"). "Repeat
the task and compare the results" ("Similar results indicate consistency,
although not necessarily accuracy"). "Check the output independently" ("A new
session or a separate checking process, including other models or humans").
"Keep tasks focused and organized." "Document the process throughout"
("Recording this information during the work avoids reconstructing it
afterwards"). "Match oversight to the task and involve others" (outputs that
inform a deliverable "benefit from clear points for human review before the
work proceeds"). "Experiment responsibly."

## A worked agentic example (Box 8, p. 32)

The 195-country readiness assessment shows the pattern this skill encodes:
"Where earlier results were available, components were first reproduced using
AI tools to assess reliability before being extended." Each result recorded "a
classification, the supporting evidence – including quotations and source
details – and the agent's judgement of how well that evidence supported the
classification." "A separate AI agent was used to check some findings and
search for contradictory evidence. Disagreements between sub-agents prompted
further review, with unresolved cases referred for human judgement." "Search
and decision records were retained throughout the process."

## Deciding whether to use AI at all (§2.4, p. 32; §3.2.3, p. 41)

- "Before using AI, a first step is to decide whether it is appropriate for the
  task. An AI workflow may not be suitable where participation, deliberation or
  relationships are central to the value of the activity; where consent or
  data-protection arrangements do not cover the proposed use; or where
  undertaking the task is important for developing researchers' own analytical
  judgement."
- "Where outputs may influence important research or policy decisions, it
  helps to define clearly the points at which researchers review and approve
  the work."
- §2.2.4 Limits (p. 20): "Excessive automation of coding also overlooks the
  interpretive judgements required by reflexive thematic analysis, grounded
  theory and participatory approaches."
- §3.2.3: "Institutional policy can also encourage researchers not to use AI
  where another approach is methodologically or ethically preferable." "Where
  AI use is relevant to understanding the study, the decision and its
  rationale can be recorded alongside other methodological decisions."

## Proportionality (§4.4, p. 47)

"The central idea is proportionality. Oversight is proportionate when its
level reflects the sensitivity of the data, the nature of the task, the
autonomy given to the AI system, the intended use of the output and the
consequences of error." See also Box 9's "Low-risk activities such as
brainstorming may require limited oversight."

## Records, disclosure and correction (§3.2.1, §3.2.3, Box 10)

- §3.2.1 (p. 38): "Changes to a model may affect the reproduction or
  explanation of an analysis. It therefore helps for the study record to
  document the AI model, version and date of use."
- §3.2.3 (p. 40): "Records of AI use are most reliable when they are made
  during a study." A useful record "identifies the system used, the task it
  performed, the data to which it had access, the verification undertaken and
  the individual(s) who approved the final interpretation."
- §3.2.3 (p. 41): If an error linked to AI use is found after an output has
  been used, the institution or team "can notify people or organizations whose
  decisions may have been affected about what has changed and which parts of
  the original analysis remain reliable."
- **Box 10, Disclosing AI use (p. 41)** has three elements:
  - *Describe the use:* "the AI tool, model and version used; whether it ran as
    a hosted service, an institutional deployment or on local hardware; the
    task undertaken; and the instructions, prompts or protocol used", plus
    "the data shared with the system and any data deliberately withheld, with
    the reasoning explained."
  - *Document the review process and responsibilities:* "who authorized the use
    of AI when sensitive data or consequential outputs were involved", "who
    defined the question, categories, sources and exclusions; what was
    verified, by whom and using what method; and which limitations remained",
    and "the person or institution responsible for the result(s) generated."
  - *Record detail commensurate to use:* the low-stakes template is "AI was
    used for [task] with [tool and version]; the output was checked by
    [method]; and [named role] made the final decisions." "Findings,
    policy-relevant analyses and use of personal or sensitive data warrant a
    fuller account."

## Data classes (Table 3, p. 39)

Where AI processing may take place, by class of material:

| Class | Examples | Parameters for AI processing |
|---|---|---|
| 1. Public or published | Published literature, public policy documents, official statistics, open datasets | Any recommended environment, including public consumer services |
| 2. Internal, non-personal | Drafts, protocols, anonymized aggregate tables, code on open data | Institutionally recommended services that do not use inputs for training; consumer services only if reviewed and recommended by the institution |
| 3. Personal or identifiable | Interview transcripts and audio, field notes naming individuals, small-cell data | Institutionally recommended services that do not retain inputs for training, or local processing on institutional hardware |
| 4. Sensitive or high-risk personal | Identifiable health data; migration status; employment; conflict or political activity | Institutionally controlled or secure environments; no public AI tools |
| 5. Community-governed or collectively held | Indigenous data; data under collective rights or governance | Local or community-controlled processing where required; external processing only under specific arrangements |

"Whether AI is appropriate for a given task is a separate judgement." Data
sovereignty differs from data protection: it "asks who has authority over data
and knowledge, who may approve further uses and how any resulting benefits
will be distributed" (§3.2.1, p. 39). A new use introduced after a study has
begun "may require further approval or for consent to be re-sought" (§3.2.2,
p. 40).

## Equity and resources (§3.3.2–3.3.3, pp. 42–44)

Access to capable tools is uneven, and costs "can escalate with the volume and
complexity of use". On environmental cost: "Where different approaches can
meet the same research purpose, it is reasonable for the resources required to
be proportionate to the expected contribution of the AI-supported approach."

---

# Part B: Alliance practice extending the report

Not report text. Use these as the skill's working method, and attribute them
to the Alliance's practice.

## B1. The Defensibility Test (builds on §2.1 principle 5 and Box 10)

> An AI-supported claim is defensible when the responsible people can explain
> how it was produced, justify the choices that shaped it, show how it was
> checked and accept responsibility for its use. A technically impressive
> output that fails this test should not be relied upon.

A one-sentence bar compressing what Box 10 asks a record to show.

## B2. The seven defensibility questions (builds on Box 10, §2.4, §4.1)

Box 10 is a *record* of what was done. These questions are a *test before
relying* on an output. Each maps to a report anchor:

| Question | Report anchor |
|---|---|
| **Purpose.** What research or policy purpose does the use serve, and is AI necessary or materially useful? | §2.4 "decide whether it is appropriate for the task"; §4.1 |
| **Authority.** Who authorized the use, especially where sensitive data, community knowledge or consequential decisions are involved? | Box 10 "who authorized the use of AI"; Table 3; §3.2.1 data sovereignty |
| **Framing.** Who defined the question, categories, sources and exclusions? | Box 10 (same words); principles 1 and 4 |
| **Evidence.** Can important claims be traced to appropriate sources, data or methods? | Glossary "Traceability"; principle 5 |
| **Interpretation.** Which judgements were made by people with the relevant contextual and methodological expertise? | §3.2.3 "who approved the final interpretation"; principle 4 |
| **Oversight.** Were verification, approval gates and records proportionate to the stakes and autonomy involved? | Box 10 "what was verified, by whom and using what method"; §4.4 proportionality |
| **Accountability.** Is a named person or institution prepared to explain, correct and stand behind the result? | Box 10 "the person or institution responsible"; §3.2.3 correction |

`assets/defensibility-close.md` renders these ready to paste, with a Box 10
disclosure block.

## B3. Five named failure modes (labels for ideas the report makes)

The report makes each point; these short labels make them usable as a critic's
checklist.

1. **Manufactured consensus:** unwarranted coherence, smoothed disagreement,
   convergence across runs and models (§2.2.5 Limits; §2.2.1 Limits;
   principle 5).
2. **Personas are not people:** simulated perspectives are not participants
   (principle 3; §2.2.1 and §2.2.6 Limits).
3. **Preparation is not participation:** AI prepares the materials of
   engagement; the relationship and the legitimacy stay human (§2.2.6 Limits).
4. **Visibility bias:** retrieval privileges well-indexed, English-language,
   better-resourced sources (principle 2; §2.2.5 Limits).
5. **Fluency is not accuracy:** including contextual drift, which survives
   ordinary fact-checking (§1.1; Box 5; principle 5).

## B4. The non-use record (builds on §2.4 and §3.2.3)

The report says to record the decision not to use AI and its rationale. The
Alliance's record has five fields: the proposed task; the concern; who was
consulted; whether mitigations were considered; the alternative chosen. A
skill that can decline is more defensible than one that cannot.

## B5. Agentic safeguards (builds on principle 4, the Glossary "Harness", Box 8)

When a skill removes the human between steps (spawns subagents, runs
unattended):

1. **Decision gates:** the human is consulted at defined points (§2.4).
2. **A required log:** written as the run proceeds: queries as executed,
   decisions with reasons, provenance and read-depth of every source, and
   model name, version and date (§3.2.1; Box 8).
3. **Bounded tools:** the tools the agent may call are named and limited.
4. **Intact attribution:** sources and authorship are preserved through the
   chain, not laundered into fluent summary.

The more autonomy, the more explicit the method statement, checkpoints and
log. Items 3 and 4 are Alliance practice; the report does not state them.

## B6. Critique routing and the ledger (builds on the Glossary "Verification", Box 8, Box 9)

The report requires a check by something other than the producing agent. The
Alliance's addition is what happens next: every finding routed (mechanical /
retrieval / judgement / limitation / rejected), targeted edits not
regeneration, bounded re-critique, and a ledger that blocks release while any
finding is undispositioned. See `assets/critique-step.md` and
`scripts/critique_ledger.py`.

## B7. What makes a task a skill rather than a prompt (skills-candidates memo)

A task earns a skill when it has: (1) a source-retrieval step, (2) a
repeatable multi-stage pipeline, (3) verifiable intermediate outputs, and (4)
enough recurrence to justify maintenance. A prompt asks a model to behave; a
skill makes the behaviour structural. Single-shot, judgement-adjacent tasks
(persona stress-testing, brief tailoring, question generation) are better left
as prompts, because making them agentic would automate the parts that must
stay with people.
