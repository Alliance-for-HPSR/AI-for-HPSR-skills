---
name: hpsr-skill-discipline
metadata:
  version: "1.2"
description: >-
  Build defensibility into skills, and audit existing skills for it. A
  companion to skill-creator that carries the AI-for-HPSR report's disciplines
  into any skill you build and any output that skill produces: a documented
  process / audit trail, verifiers proportionate to stakes, an explicit drift
  check (not just fabrication), an adversarial critique step before an output
  moves on, preserved disagreement, human-owned framing, AI-use disclosure,
  and a defensibility close (the seven questions). Use this WHENEVER you are creating, drafting, editing, or
  reviewing a skill — especially an HPSR, research, policy, evidence or
  analysis skill — even if the user only says "make a skill", "help me
  build a skill", or is running skill-creator. Also use it as a standalone
  auditor: "check this skill", "is this skill defensible", "does this skill
  have a critic step", "review my SKILL.md", "add the defensibility matrix". Not
  for a skill's substantive logic (skill-creator's job) — this adds
  the governance the report requires.
---

# HPSR skill discipline (build-time helper + auditor)

A skill is where a behaviour becomes structural rather than requested. That is
exactly why the AI-for-HPSR report's disciplines belong *in* the skill: if a
step of the method is missing from the instructions, it will be missing from
the work, and — in an agentic run — no one will be there to notice. This skill
makes sure the disciplines are built in, not left to be remembered.

It runs in two modes. Detect which the user wants and say which you're in.

- **Build mode** (default when a skill is being created or edited): as
  skill-creator produces the substantive skill, you layer the disciplines into
  it — the right requirements in SKILL.md, a reusable defensibility close in
  the skill's outputs, verifiers and a drift check wired into its workflow.
- **Audit mode** (a skill already exists): score it against the rubric, show
  what's missing with evidence, and propose concrete edits. Run
  `scripts/audit_skill.py <path-to-skill-or-.skill>` first for a fast triage,
  then read and judge — the script flags what to look at, it does not decide.

Ground everything in `references/hpsr-disciplines.md`, which holds the
report's own language (the five failures, four commitments, the Defensibility
Test and the seven questions, the verification ladder, contextual drift, the
non-use record, and the agentic safeguards) with section pointers. Read it
before building or auditing so your edits quote the source rather than
paraphrase it.

## What "defensible" means here

The report compresses its four commitments into one test, and this skill
inherits it verbatim: *an AI-supported claim is defensible when the
responsible people can explain how it was produced, justify the choices that
shaped it, show how it was checked, and accept responsibility for its use. A
technically impressive output that fails this test should not be relied upon.*
A skill is defensible when it makes its own outputs pass that test by
construction. That is the bar for both modes.

## The rubric — eleven checks

Full criteria, "what good looks like", and the exact injection for each are in
`references/skill-rubric.md`. Five are **mandatory** for any skill that
produces a consequential output — 1, 2, 3, 4 and 11 (adversarial critique);
the rest are strongly expected and become mandatory as stakes rise. Scale the
demand to the skill: a puzzle-builder does not need a non-use gate; a
qualitative-analysis or policy-brief skill needs all eleven.

1. **Documented process / audit trail.** The skill logs its own work as it
   goes — prompts/decisions, sources, model name-version-date, and human
   gate decisions — to a durable trail, not reconstructed at the end. (§1.5
   record; §3.2.3 "log as you go".)
2. **Verifiers in place (verification ladder).** Consequential outputs are
   checked against sources *before they move on*, proportionate to stakes,
   autonomy and audience; quotes, citations, figures, claimed consensus and
   summaries of contested evidence get particular care. Prefer a script the
   skill can run over a promise it makes. (§1.5 fluency; Figure 2; §3.2.3.)
3. **Drift check (meaning, not just fabrication).** Beyond "is the quote
   real": does the output claim more than the source supports — a compromise
   becoming a "strategy", a pilot becoming "evidence of scale-up", local
   detail flattened into generic global-health vocabulary? Substring checks
   can't catch this; the skill routes candidates to a human. (§1.5 drift; Box
   2.6.B.)
4. **Defensibility close.** The skill's substantive outputs end with the
   seven defensibility questions (Purpose, Authority, Framing, Evidence,
   Interpretation, Oversight, Accountability). Use `assets/defensibility-close.md`
   verbatim so every skill closes the same way. (§1.6.)
5. **Preserve disagreement.** The skill names contested positions, separates
   majority from minority, and treats variation across runs/models as a
   signal — never smooths to a single consensus. (§1.5 manufactured
   consensus.)
6. **Own the framing (human).** Framing, categories, scope and exclusions are
   surfaced for the user, not silently set by the model; the skill flags the
   default categories a model tends to impose. (§1.6 commitment 1.)
7. **Legitimacy-bearing work stays human.** No personas-as-participants, no
   preparation passed off as participation; the skill confines AI to the
   material of engagement and keeps consequential judgement and relationships
   with people. (§1.6 commitment 3.)
8. **Proportional oversight and gates.** Human decision gates at the
   consequential steps; the more autonomy the skill takes, the more explicit
   its method statement, checkpoints, bounded tools and intact attribution.
   (§1.6 govern by stakes/autonomy; §2.1.5 agentic safeguards.)
9. **Disclosure.** Outputs disclose AI use proportionately — tool, task, data
   processed, verification done, limitations — and disclosure is symmetric: a
   skill that can decline records the "no, because". (§1.5; §3.2.3; §4.2.)
10. **Appropriateness / non-use gate.** For methods constituted by human
    reflexivity, or where consent/authorization doesn't cover machine
    processing, the skill can decline and write a short non-use record rather
    than proceed. A skill that can decline is more defensible than one that
    cannot. (§1.7.)
11. **Adversarial critique before the output moves.** *(mandatory)* A
    separate, **read-only** reviewer judges the work methodologically —
    inherited framing, smoothed disagreement, missing knowledge, inference
    passed off as extraction, an audit log that doesn't support the output —
    *before* the output moves to the next stage or reaches the user. Not a
    second verification pass: check 2 asks whether the source says this, check
    11 asks whether the work is sound. Findings are then *routed*, not
    absorbed: mechanical fixes done, evidence gaps sent back for a logged
    search, judgement calls escalated to a human, the rest stated as
    limitations — every one recorded in a ledger, and a verdict of "human
    decision required" honoured rather than routed around. Use
    `assets/critique-step.md` and `scripts/critique_ledger.py`. (§1.5
    manufactured consensus; §1.6 commitment 2; §3.2.3 verify before it moves.)

Numbering note: 11 is last because it was added last. Operationally it belongs
between 3 and 4 — the critique runs, then the defensibility close reports what
it found.

## Build mode — how to inject

Work alongside skill-creator, after the substantive skill exists in draft.
Don't bolt a governance essay onto the front; weave each check into the place
it belongs, and explain *why* in one line so the skill's future reader (a
model) understands the intent rather than obeying rote:

- Put checks 1, 2, 3, 8, 11 into the skill's **workflow steps** (a verification
  phase, an audit-log instruction, a drift-triage step, gate points, and a
  critique gate before the output moves).
- Put checks 5, 6, 7, 10 into the skill's **framing and intake** (what it
  surfaces to the user, what it refuses).
- Put check 4 and check 9 into the skill's **output/deliverable** section —
  append `assets/defensibility-close.md` and a disclosure line to whatever the
  skill produces.
- If the skill is agentic (spawns subagents, runs unattended), the safeguards
  in check 8 are not optional — require the process log as an output, name
  bounded tools, and keep attribution intact.
- Prefer bundling a small verifier script in the skill over asking the model
  to "verify carefully". A script the skill runs is structural; a reminder is
  not. `references/skill-rubric.md` shows the pattern.
- Wire the **critique gate** with a real separation, not an instruction to be
  self-critical. Paste `assets/critique-step.md` and pick the strongest wiring
  the skill's environment supports: call the `hpsr-critic` subagent where the
  `hpsr-research-team` plugin is installed; otherwise spawn a read-only critic
  with the bundled instruction; otherwise run the degraded single-session pass
  — which must label itself degraded in the output. A skill that asks the
  producing agent to review its own work has not passed check 11, and saying so
  plainly is more useful than a gate that reads as one.
- Wire what happens **after** the critique, or it is a report rather than a
  gate: route each finding (mechanical / retrieval / judgement / limitation /
  rejected), remediate with *targeted edits rather than a regeneration*, bound
  the re-critique to one or two rounds, and put `critique_ledger.py --check` in
  the skill's release step so an undispositioned critique cannot ship. State
  the classification asymmetry in the skill itself: when the route is unclear,
  escalate — misrouting a judgement call as mechanical is the error that costs
  something.

Then hand back to skill-creator for its normal test/eval loop. When you finish,
tell the user which checks you added, which you judged not-applicable and why,
and offer to run `audit_skill.py` on the result as a receipt.

## Audit mode — how to score

1. Run `scripts/audit_skill.py <skill-path>` (accepts a skill folder or a
   `.skill` zip). It reports, per check, `present` / `partial` / `absent` with
   the evidence lines it matched, plus an overall readout. It is keyword-and-
   structure triage in the spirit of the drift check: it tells you where to
   look, it does not certify.
2. Read the SKILL.md and references yourself for every `partial`/`absent`, and
   for a sample of `present` (a skill can name "verification" without actually
   verifying anything — confirm the check is real, not just mentioned).
3. Produce a short scorecard: each check with a verdict, one line of evidence
   or its absence, and a concrete proposed edit (ideally the exact text or the
   script to add). Rank by stakes: a missing verifier in an analysis skill is
   severe; a missing non-use gate in a puzzle skill is not.
4. Offer to apply the edits (that drops you into build mode) or hand the
   scorecard back for the user to act on.

Never inflate a score. An honest "this skill has no verifier and its outputs
can't be traced to sources" is more useful — and more in the spirit of the
report — than a green checkmark the skill hasn't earned.

## A note on proportionality

The report's own rule is proportionality, not convenience: low-risk uses
shouldn't carry controls designed for high-risk decisions, and high-risk uses
shouldn't be normalized because the interface looks polished. Apply the same
judgement here. The goal is not to make every skill heavy; it is to make every
skill *honest about what it is* — and to make the consequential ones
defensible by construction.
