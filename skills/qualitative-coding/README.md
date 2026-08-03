# qualitative-coding — v2.2

A multi-pass qualitative coding pipeline for free-text data: survey open-ends,
consultation submissions, interview excerpts, feedback comments. It produces a
candidate coding structure, a fully coded dataset, and an analytic report,
with three human decision gates, two adversarial critique gates, and
script-level verification of every quote and count.

## Install

Drop the `qualitative-coding/` folder into your skills directory:

- Claude Code / Cowork: `~/.claude/skills/` or the project's `.claude/skills/`
- Other surfaces: wherever that surface loads user skills from

No installation step, no API keys, no network access, no accounts. The scripts
use Python 3 with `pandas` and `openpyxl`, both of which are already present in
Claude's code-execution environments.

## What it does not do

Read this section before relying on the output for anything consequential.

**1. Agreement is a reliability check, not a validity check.**
The pipeline can tell you that several analytic stances landed in the same
place. It cannot tell you they were right. Coders drawing on the same model
share blind spots and can agree while being consistently wrong. Validation
requires evidence external to the model — a human reading the source text.
Gate 3 is the only part of this pipeline that does that.

**2. Quote verification catches fabrication, not drift.**
Every quote and coding anchor is machine-checked as a verbatim substring of
the response it is attributed to. That rules out invented quotations. It does
not rule out a code name that claims more than the response says. A response
about inequality, coded as "fiscal policy", with a correctly quoted anchor,
passes every automated check in this skill and is still wrong. The drift-risk
queue triages candidates; only a person reading them resolves it.

**3. Parallel passes depend on the surface, and most surfaces don't have
them.**
The design assumes coders that cannot see each other's work. That requires a
subagent or workflow mechanism, which exists on agentic surfaces (Claude Code
and similar) and generally does not exist in plain chat. Without it the skill
runs in **single-coder mode**: passes run sequentially in one context, so
earlier passes influence later ones and convergence is partly anchoring.
In single-coder mode the skill does not report k/N stability ratings and says
"one coder, several analytic stances" in the methods. The divergence map,
contested framings, singular codes and Gate 3 all still work — that is most of
the value.

**4. Single model by default.**
All passes run on whichever model is executing the skill. Varying the lens
does not vary the training data, the priors, or the failure modes. This
applies to the critic as well: a separate context breaks the anchoring, which
is most of the value, but it does not break a shared prior. A critique that
finds nothing is weak evidence that there was nothing to find.

*If you want a stronger agreement claim:* run one or two passes on a different
model — paste the pass prompt from `references/lenses.md` into another
assistant, save the result into `01_passes/`, and note it in the audit log.
Cross-model agreement is worth more than cross-lens agreement because the two
systems fail differently. **The skill will not do this for you.** It makes no
API calls and has no model-provider dependencies, deliberately, so that it
runs anywhere and can be distributed without configuration.

**5. It is non-deterministic.**
A re-run produces a similar but not identical structure. The stability
reading, the divergence map and the audit trail exist to bound that
uncertainty, not to remove it.

**6. It is not a substitute for the analyst.**
The pipeline prepares material for interpretation. The warrant connecting
evidence to a claim stays with the person who signs the report.

## The three gates

| Gate | When | What the human decides | Bypassable? |
|---|---|---|---|
| 1 — Intake | Before any coding | Scope, stakes, framework anchor, language handling, and **whether the skill should run at all** | No |
| 2 — Codebook | After synthesis | Approve, edit or re-architect the coding structure; resolve contested framings | No |
| 3 — Adjudication | After coding, before deliverables | Adjudicate a triaged ~15-minute packet: disagreements, drift risks, code proposals | **Yes** |

Gate 3 is deliberately bypassable. Many uses are exploratory and the cost of
blocking delivery outweighs the benefit of insisting. When it is skipped, the
report records `human_units_reviewed: 0` and says so in the limitations. The
number of units a human actually read is reported either way — that number,
not the pipeline's internal consistency, is the external validation evidence.

## The two critique gates

The human gates ask *do you approve this*. The critique gates ask a different
question — *is the work sound* — and they ask it of a reviewer who did not
produce the work and cannot edit it.

| Critique | When | What it reviews | Bypassable? |
|---|---|---|---|
| A — codebook | After synthesis, **before** Gate 2 | Inherited framing, smoothed disagreement, whose responses are absent from the structure, code names importing a framework the data doesn't support | Only below publication/policy stakes |
| B — report | End of Phase 5, **before** delivery | Prevalence claims against the counts, inference presented as extraction, whether the audit log supports what the report says | Only below publication/policy stakes |

Critique A runs before Gate 2 deliberately: it is what makes Gate 2 a real
review rather than an approval of a confident-looking artifact.

Findings are routed rather than absorbed — `mechanical` (fixed with a targeted
edit), `retrieval` (back to the data, logged), `judgement` (**a human decides,
not the pipeline**), `limitation` (stated in the report), `rejected` (with a
written reason, and it still reaches the human). Every one is recorded in a
disposition ledger, and `critique_ledger.py --check` exits non-zero if any
finding was dropped or any judgement call was answered by the agent. Where no
separate reviewer is available, the critique still runs single-session and the
report must say so: that is a degraded gate, honestly labelled, not a passed
one. Mechanics are in `references/critique.md`.

## When to decline

Gate 1 includes an explicit non-use decision. Recommend declining where:

- the method is constituted by the interpreter — reflexive thematic analysis,
  grounded theory, ethnography, phenomenology, participatory analysis;
- consent does not cover machine processing and cannot appropriately be
  renewed;
- a community or data-governance authority has not authorized it;
- the data cannot be processed in an adequately governed environment.

A reasoned non-use record is a successful outcome of this skill.

## Files

```
qualitative-coding/
├── SKILL.md                          # the pipeline
├── README.md                         # this file
├── references/
│   ├── lenses.md                     # lens library + pass prompt template
│   ├── synthesis.md                  # divergence map + stability rules
│   ├── critique.md                   # critique gate mechanics + routing
│   └── report-template.md            # report structure
└── scripts/
    ├── profile_data.py               # Phase 0 data profile
    ├── verify_quotes.py              # fabrication check + drift triage
    ├── agreement.py                  # disagreement queue + reliability stat
    ├── build_adjudication_packet.py  # Gate 3 packet
    └── critique_ledger.py            # critique routing ledger + release check
```

## Changelog

### v2.2

Brings the skill up to the `hpsr-skill-discipline` rubric, which added an
eleventh mandatory check: adversarial critique before an output moves.

- **Added two critique gates** — A on the draft codebook before Gate 2, B on
  the draft report before delivery — performed by a reviewer separate from the
  agent that produced the work and with no ability to edit it. This is not a
  second verification pass: `verify_quotes.py` asks whether a string is really
  in the response, the critique asks whether the analysis is any good.
- **Added routing, so the critique is a gate rather than a document.** New
  `critique_ledger.py` puts every finding on exactly one of five routes with a
  recorded disposition; `--check` fails the release if any finding was dropped
  or any `judgement` finding was resolved by the agent instead of a human, and
  `--packet` builds the human decision packet with an adversarial instruction.
- **Stated the classification asymmetry.** Misrouting a judgement call as
  mechanical is the error that costs something; the reverse costs a reviewer a
  minute. When the route is unclear, escalate.
- **Remediation is targeted edits, never regeneration.** Rebuilding the
  codebook or report wholesale discards work that already passed verification
  and makes the re-critique meaningless, because it reads different text.
  Re-critique is bounded to one round, two at most.
- **Honest degradation carried through.** Where no separate reviewer exists,
  the single-session fallback must label itself in the ledger and in the
  report's methods; `human decisions: 0` is reported rather than hidden.
- Gate 2 now presents the Critique A judgement findings alongside the codebook,
  not as a footnote to it. New `07_critique/` workspace folder, a `Critique`
  sheet in the xlsx, critique reports and ledgers in the report annexes, and
  critique findings routed to `limitation` written into the limitations
  section in the critic's terms.
- New `references/critique.md`: why it isn't verification, the wiring options
  (`hpsr-critic` subagent / spawned read-only critic / degraded single-session),
  the verbatim reviewer instruction, the routing table, and the terminal states.

### v2.1

Metadata and description tightening; no behavioural change. The v2.0 entry
below covers the substantive revisions of that release.

### v2.0

Revisions after the first production run, informed by the WHO/Alliance
guidance on AI in health policy and systems research (the *manufactured
consensus*, *fluency is not accuracy* and *contextual drift* failure modes,
and the reliability-versus-validity distinction).

- **Added Gate 3, human adjudication of the coding.** New
  `build_adjudication_packet.py` assembles a triaged packet — disagreement
  queue, drift-risk queue, code proposals — sized for about fifteen minutes,
  presented with an adversarial instruction. Bypassable, with honest
  degradation: the report always states how many units a human read.
- **Added the drift check** as a concept distinct from the fabrication check,
  and `--drift-flags` to `verify_quotes.py`. Verbatim is not faithful.
- **Made double-coding non-optional** at every stakes level, and repurposed
  `agreement.py` so its primary output is the disagreement queue rather than
  a kappa. Disagreements mark passages needing judgement; they are not noise
  to average away.
- **Added a non-use decision to Gate 1**, with reflexive and participatory
  methods named explicitly, and permission for the skill to decline.
- **Fixed the stability metric.** It is now computed over broad lenses only,
  so narrow lenses (equity, deviant-case) no longer drag mainstream codes
  down; narrow-lens findings get a `lens-visible` status instead of a low
  score. Lenses are labelled by task type, because model reliability is
  higher on structured deductive tasks than on interpretive ones.
- **Reframed single-coder mode.** Named it, said what it can and cannot
  claim, and stopped it reporting k/N.
- **Added cross-model guidance to the README** as a suggestion only. No API
  calls, no keys, no configuration — the skill must be distributable as a
  folder.
- Report template closes with the seven defensibility questions.
- Profiler now detects duplicate submissions, flags non-primary-language
  responses as elevated-misclassification-risk, and flags items whose wording
  presupposes their answer.
- Standing suggested code for consultation data: respondents who reject or
  critique the instrument.
- Code-count guidance is now per question-block rather than per dataset.
- Fixed quote extraction breaking on nested quotation marks.

### v1.0

Initial release: multi-pass fan-out, divergence map, draft codebook, two
gates, structured coding, quote and count verification, xlsx + docx
deliverables.
