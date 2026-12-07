---
name: "hpsr-skill-discipline"
metadata:
  version: "2.0"
description: 'Build defensibility into skills, and audit existing skills for it. Carries the WHO/Alliance report on AI for health policy and systems research (2026) into any skill and its outputs: audit trail, proportionate verifiers, drift check, independent critique before an output moves, preserved disagreement, human-owned framing, data-class gate, whose knowledge is missing, Box 10 disclosure, and a defensibility close (the seven questions). Use WHENEVER you create, edit or review a skill, especially an HPSR, research, policy or evidence skill, even if the user only says "make a skill" or is running skill-creator. Also a standalone auditor: "check this skill", "is this skill defensible", "does this skill have a critic step", "review my SKILL.md". Not for a skill''s substantive logic (skill-creator''s job).'
---

# HPSR skill discipline (build-time helper + auditor)

A skill is where a behaviour becomes structural rather than requested. The
report calls a harness the software that "can introduce rules or human
checkpoints" and "turn a general-purpose model into a more structured research
workflow" (Glossary). A skill is that harness. If a step of the method is
missing from the instructions, it will be missing from the work, and in an
agentic run no one will be there to notice. This skill builds the steps in
rather than leaving them to be remembered.

It runs in two modes. Detect which the user wants and say which you're in.

- **Build mode** (default when a skill is being created or edited): as
  skill-creator produces the substantive skill, you layer the disciplines into
  it: the right requirements in SKILL.md, a reusable defensibility close in
  the skill's outputs, verifiers and a drift check wired into its workflow.
- **Audit mode** (a skill already exists): score it against the rubric, show
  what's missing with evidence, and propose concrete edits. Run
  `scripts/audit_skill.py <path-to-skill-or-.skill>` first for a fast triage,
  then read and judge. The script flags what to look at; it does not decide.

## Sources, and how to attribute them

`references/hpsr-disciplines.md` has two layers. Read it before building or
auditing.

- **Part A** quotes the published report verbatim, with section, box and page
  numbers: the six principles (§2.1), Box 5 on contextual drift, Box 8, Box 9
  practical tips, Box 10 disclosure, Table 3 data classes, and the limits
  passages. `references/report-full-text.md` holds the whole report for
  searching; grep it before quoting anything Part A doesn't cover.
- **Part B** is Alliance practice that extends the report: the Defensibility
  Test, the seven questions, the five named failure modes, the non-use record,
  bounded tools and intact attribution, and the critique ledger. Each names the
  report passage it builds on.

Never present Part B as a quotation from the report. When a skill you build
cites the report, it cites Part A with a section or box number; when it uses a
Part B device, it says the device is Alliance practice. Getting this wrong
is itself the kind of drift the skill exists to catch.

## What "defensible" means here

The Alliance's Defensibility Test (Part B1), which compresses what Box 10 asks
a record to show: *an AI-supported claim is defensible when the responsible
people can explain how it was produced, justify the choices that shaped it,
show how it was checked and accept responsibility for its use. A technically
impressive output that fails this test should not be relied upon.* A skill is
defensible when it makes its own outputs pass that test by construction. That
is the bar for both modes.

## The rubric: thirteen checks

Full criteria, "what good looks like", and the exact injection for each are in
`references/skill-rubric.md`. Five are **mandatory** for any skill that
produces a consequential output: 1, 2, 3, 4 and 11. Check 12 is mandatory for
any skill that handles material beyond Class 1 (public or published). The
rest are strongly expected and become mandatory as stakes rise. Scale the
demand to the skill: a puzzle-builder does not need a non-use gate; a
qualitative-analysis or policy-brief skill needs all thirteen. The report's
rule: oversight reflects "the sensitivity of the data, the nature of the task,
the autonomy given to the AI system, the intended use of the output and the
consequences of error" (§4.4).

1. **Audit trail.** The skill logs its own work as it goes: prompts and
   decisions, sources, model name, version and date, and human gate decisions,
   to a durable file, not reconstructed at the end. (Principle 5; §3.2.1;
   §3.2.3; Box 9 "Document the process throughout".)
2. **Verifiers in place.** Consequential outputs are checked against sources
   *before they move on*, in proportion to stakes, autonomy and audience.
   Quotes, citations, figures, claimed consensus and summaries of contested
   evidence get particular care. Where the skill can, it first pilots on
   material with known results. Prefer a script the skill runs over a promise
   it makes. (Principle 5; Box 9 "Pilot and refine", "Check the output
   independently"; Box 8.)
3. **Drift check (meaning, not just fabrication).** Beyond "is the quote
   real": does the output claim more than the source supports? A compromise
   becoming a strategy, a pilot becoming evidence of scale-up, local detail
   flattened into generic vocabulary. Substring checks can't catch this; the
   skill routes candidates to a human. (Box 5 "contextual drift"; principle 5
   "accurate facts while still overstating".)
4. **Defensibility close.** The skill's substantive outputs end with the seven
   defensibility questions (Alliance practice, B2) and a Box 10 disclosure
   block. Use `assets/defensibility-close.md` so every skill closes the same
   way.
5. **Preserve disagreement.** The skill names contested positions, separates
   majority from minority, and treats variation across runs or models as a
   signal; never smooths to a single consensus. Agreement across models is not
   accuracy. (§2.2.5 Limits "unwarranted impression of coherence"; §2.2.1
   Limits; principle 5.)
6. **Own the framing (human).** Framing, categories, scope, exclusions and
   system boundaries are surfaced for the user, not silently set by the model;
   the skill flags the default categories a model tends to impose. (Principles
   1 and 4; Box 9 "Define the framework in advance".)
7. **Legitimacy-bearing work stays human.** No personas as participants, no
   preparation passed off as participation; the skill confines AI to the
   material of engagement and keeps consequential judgement and relationships
   with people. (Principle 3; §2.2.1 and §2.2.6 Limits.)
8. **Proportional oversight and gates.** Human decision gates at the
   consequential steps; the more autonomy the skill takes, the more explicit
   its method statement, checkpoints, bounded tools and intact attribution.
   (§2.4; principle 4 "intermediate decisions"; §4.4; Alliance practice B5.)
9. **Disclosure.** Outputs disclose AI use in proportion to the use, following
   Box 10: tool, model and version; hosted, institutional or local deployment;
   task and protocol; data shared and withheld; who authorized; who framed;
   what was verified, by whom and how; remaining limitations; who is
   responsible. A skill that can decline records the "no, because". (Box 10;
   §3.2.3.)
10. **Appropriateness / non-use gate.** Where participation, deliberation or
    relationships are the point, where consent or data protection doesn't
    cover the use, where the method is reflexive, or where doing the task
    builds the researcher's own judgement, the skill can decline and write a
    short non-use record. A skill that can decline is more defensible than one
    that cannot. (§2.4; §2.2.4 Limits; §3.2.3; Alliance practice B4.)
11. **Independent critique before the output moves.** *(mandatory)* A
    separate, **read-only** reviewer judges the work methodologically:
    inherited framing, smoothed disagreement, missing knowledge, inference
    passed off as extraction, an audit log that doesn't support the output.
    It runs *before* the output moves to the next stage or reaches the user.
    Not a second verification pass: check 2 asks whether the source says
    this, check 11 asks whether the work is sound. The report's basis: AI
    "cannot be the sole verifier of its own output" (Glossary); Box 9 "a new
    session or a separate checking process"; Box 8's separate agent searching
    for contradictory evidence. Findings are then *routed*, not absorbed, and
    recorded in a ledger (Alliance practice B6). Use `assets/critique-step.md`
    and `scripts/critique_ledger.py`.
12. **Data-class gate.** *(mandatory beyond Class 1)* Before any material
    goes to a model, the skill classifies it against Table 3 (public,
    internal, personal, sensitive, community-governed), states where
    processing is allowed for that class, and stops if the conditions can't be
    met. Community-governed data needs the relevant authority, not just
    individual consent. A new use mid-study may need fresh approval.
    (Principle 6; Table 3; §3.2.1–3.2.2; Box 9 "First check where your data
    go".)
13. **Whose knowledge is missing.** The skill asks what the evidence base
    leaves out (non-English, grey, LMIC, community, tacit knowledge) and makes
    a real search for it, or states the gap. It reports the language and
    source mix of what it used. It does not treat a small group's accounts as
    outliers without asking whether that reflects their position. (Principle
    2; §2.2.4 and §2.2.5 Limits; Alliance practice B3 "visibility bias".)

Numbering note: 11–13 come last because they were added last. Operationally,
12 belongs at intake, 13 alongside retrieval, and 11 between 3 and 4. The
critique runs, then the defensibility close reports what it found.

## Build mode: how to inject

Work alongside skill-creator, after the substantive skill exists in draft.
Don't bolt a governance essay onto the front; weave each check into the place
it belongs, and explain *why* in one line so the skill's future reader (a
model) understands the intent rather than obeying rote:

- Put checks 1, 2, 3, 8, 11 into the skill's **workflow steps**: a
  verification phase, an audit-log instruction, a drift-triage step, gate
  points, and a critique gate before the output moves.
- Put checks 5, 6, 7, 10, 12, 13 into the skill's **framing and intake**: what
  it surfaces to the user, what data it accepts, what it searches for, what it
  refuses.
- Put checks 4 and 9 into the skill's **output/deliverable** section: append
  `assets/defensibility-close.md` to whatever the skill produces.
- If the skill is agentic (spawns subagents, runs unattended), the safeguards
  in check 8 are not optional: require the process log as an output, name
  bounded tools, and keep attribution intact.
- Prefer bundling a small verifier script in the skill over asking the model
  to "verify carefully". A script the skill runs is structural; a reminder is
  not. `references/skill-rubric.md` shows the pattern.
- Wire the **critique gate** with a real separation, not an instruction to be
  self-critical. Paste `assets/critique-step.md` and pick the strongest wiring
  the skill's environment supports: call the `hpsr-critic` subagent where the
  `hpsr-research-team` plugin is installed; otherwise spawn a read-only critic
  with the bundled instruction; otherwise run the degraded single-session pass,
  which must label itself degraded in the output. A skill that asks the
  producing agent to review its own work has not passed check 11, and saying so
  plainly is more useful than a gate that reads as one.
- Wire what happens **after** the critique, or it is a report rather than a
  gate: route each finding (mechanical / retrieval / judgement / limitation /
  rejected), remediate with *targeted edits rather than a regeneration*, bound
  the re-critique to one or two rounds, and put `critique_ledger.py --check` in
  the skill's release step so an undispositioned critique cannot ship. State
  the classification asymmetry in the skill itself: when the route is unclear,
  escalate. Misrouting a judgement call as mechanical is the error that costs
  something.
- Keep attributions honest in what you write into the skill: report text with
  its section or box number, Alliance practice labelled as such.

Then hand back to skill-creator for its normal test/eval loop. When you finish,
tell the user which checks you added, which you judged not applicable and why,
and offer to run `audit_skill.py` on the result as a receipt.

## Audit mode: how to score

1. Run `scripts/audit_skill.py <skill-path>` (accepts a skill folder or a
   `.skill` zip). It reports, per check, `present` / `partial` / `absent` with
   the evidence lines it matched, plus an overall readout. It is
   keyword-and-structure triage in the spirit of the drift check: it tells you
   where to look, it does not certify.
2. Read the SKILL.md and references yourself for every `partial`/`absent`, and
   for a sample of `present`. A skill can name "verification" without actually
   verifying anything; confirm the check is real, not just mentioned.
3. Check attribution: does the skill quote the report accurately and with
   current section numbers? Grep `references/report-full-text.md` for any
   phrase it presents as report text. Flag stale pointers and Alliance practice
   presented as report text.
4. Produce a short scorecard: each check with a verdict, one line of evidence
   or its absence, and a concrete proposed edit (ideally the exact text or the
   script to add). Rank by stakes: a missing verifier in an analysis skill is
   severe; a missing non-use gate in a puzzle skill is not.
5. Offer to apply the edits (that drops you into build mode) or hand the
   scorecard back for the user to act on.

Never inflate a score. An honest "this skill has no verifier and its outputs
can't be traced to sources" is more useful than a green checkmark the skill
hasn't earned.

## A note on proportionality

The report's central idea for governance is proportionality (§4.4), and it
warns that requirements that are "unnecessarily burdensome may discourage
transparent use". Apply the same judgement here. The goal is not to make every
skill heavy; it is to make every skill *honest about what it is*, and to make
the consequential ones defensible by construction.
