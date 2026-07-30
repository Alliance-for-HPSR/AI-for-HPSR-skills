---
name: message-testing
description: Use a stakeholder matrix (AIIM) and an argument map to draft messages for each priority stakeholder and rehearse them against evidence-grounded personas of the people they must reach — exploring how different stakeholders would each read the same message, not just trying to defeat it. Use this whenever the user wants to craft or pressure-test what to say to policy stakeholders — "persona testing", "test this message", "how would the Ministry / industry / this committee react", "what should we say to X", "talking points", "message testing", "will this land", "rehearse our framing" — especially when an AIIM matrix and/or argument map already exist for the topic. Produces tested messages per target; hand its output to the comms-strategy skill to turn messages into a channel/sequencing/timing plan. If an input is missing, offer to run aiim-matrix or argument-map first. Not for generic marketing copy.
---

# Message testing

Two upstream analyses feed this skill: the **AIIM matrix** (who matters, where they stand,
where they need to move) and the **argument map** (what is being argued, by whom, which
arguments bridge camps). From them this skill drafts messages for each priority stakeholder
and rehearses each message against an evidence-grounded **persona** of the people it must
reach. It is the "anticipate how stakeholders will respond" step of engagement: it prepares
*what to say*. Turning tested messages into *how and when to deliver them* — channels,
messengers, sequencing, timing, coalition — is the separate **comms-strategy** skill; this
one stops at messages that have survived rehearsal.

Where this sits in the family: **aiim-matrix** (who's who) → **argument-map** (what's
arguable) → **message-testing** (what to say — this skill) → **comms-strategy** (how/when
to say it).

## The discipline (read before running)

The value of this skill is that messages are stress-tested against perspectives *beyond the
author's own*. That claim is only true if the test is **independent** — if the same
reasoning that wrote a message also builds the persona and grades the rehearsal, the persona
can only ever raise objections its author already thought of, and a "passed" message is just
the author agreeing with themselves. So this skill is built on the same rule as the rest of
the family (the AIIM citation audit, the rapid-review verification steps): **don't trust the
model's own output — build an independent check into the step, disclose it, and grade the
result.** Concretely that means blind subagent rehearsal (Step 5), a verification pass on
traceability (Step 6), a human gate before rehearsal (after Step 4), graded confidence, and
declared shortcuts. Where a check can't run (no subagent tool, unattended), the skill still
runs — but it *says so* and downgrades its own confidence rather than presenting an
un-checked result as tested.

**Declared shortcuts (state these in the output every run, with the model version and run
date).** This is a desk exercise with named limits, not fieldwork:

- *Two inputs only* — the AIIM and the argument map. No fresh research here; if a message
  needs a claim neither input supports, that is the signal to go back upstream, not to
  invent it.
- *Public record only* — both inputs capture publicly-documented positions and arguments,
  not private red lines, informal alliances, or relational and timing knowledge. An actor's
  decisive objection may be one they have never stated publicly; no persona can raise what
  is in neither input (see Step 7 coverage note).
- *Personas are bounded by the documented record* — a persona is only as rich as what the
  sources hold, and the record over-represents English-language policy elites, so frontline
  and community personas are systematically the thinnest and least reliable — exactly where
  the stakes (real participation) are highest.
- *No participation* — this prepares engagement; it cannot do it.

Two boundaries govern everything below, because a persona is a rehearsal device, not a
person (Argyle et al. 2023; and the *AI for HPSR* report's named failures):

- **Personas are not people.** A persona rehearses arguments and stress-tests wording; it
  cannot supply consent, lived experience, representation or political accountability.
  Where a message targets a community, patient, frontline or other frontline-side actor,
  the persona helps the team prepare — it never substitutes for engaging those people, and
  the output must say so and recommend the real participation instead.
- **Preparation is not participation.** Everything here is material for a human team to take
  into a real room.

Division of labour: the upstream skills establish the *facts* (positions, arguments,
sources); this skill only matches, drafts and rehearses. It adds no new claims about actors.

## Workspace and audit trail

This skill spawns subagents and can run unattended, so its reasoning has to be inspectable
after the fact — the record, not the good intention, is what makes a verdict demonstrable
later. Keep an append-only `AUDIT_LOG.md` in the working folder, written **as you go**, not
reconstructed at the end. Stamp the top with the model name/version and run date, then log,
with reasons: the inputs loaded and the join decisions; the intake appropriateness call
(below); the target list and exclusions; each persona built and any drift-softening; the
human-gate outcome (confirmed / edited / unattended-and-labelled); every rehearsal subagent
spawned and its verdict; and the Step 6 verification result (claims checked, mismatches).
`AUDIT_LOG.md` is a required output, alongside the dossier.

## Step 0 — Is persona-testing appropriate here?

Before building anything, decide — and log — whether simulating each intended target is a
defensible use, because a persona is a rehearsal device, not a stand-in for a person (see
boundaries). Three honest options per target:

- **Run** — the target is an organisation or role whose position is documented in the
  inputs; a persona rehearses your message against its public record. Fine.
- **Run as preparation only, limitation stated** — the target matters but its position is
  thinly documented; build the persona, but mark it low-confidence and state in the output
  that it prepares for, and must be replaced by, real engagement.
- **Decline, with a short non-use record** — for a community, patient, or other
  frontline/marginalised actor whose knowledge is largely *not* in the record, crafting
  messages *at* them from a simulated voice is the wrong tool. Do not build the persona;
  record why in `AUDIT_LOG.md`, and recommend the participatory work (engage those people
  directly) as the finding. Declining here is a defensible outcome, not a failure.

## Step 1 — Load and join the inputs

- **AIIM**: `data.json`, or extract the JSON from the interactive page's
  `<script id="aiim-data">` tag. Per actor: position (alignment/interest), influential,
  accessible, positionality, evidence, `side` (elite/frontline), suggested action, pathway.
- **Argument map**: the skill's JSON/HTML if available, else parse the Word report (its
  argument tables carry: argument, who advances it, evidence, sources).

Join on actor name (upstream skills keep names consistent; accept obvious fuzzy matches
like "GRA" ↔ "Ghana Revenue Authority" but record every mapping). Produce a **join
report**: actors matched, AIIM actors with no arguments in the map, arguments whose
advancers appear nowhere in the AIIM. Unmatched items are fine — report them, don't force
them; an AIIM target with **no arguments in the map is a coverage gap to declare**, not
just a flag. Save `join-report.json` alongside the outputs so a later iteration can diff
what changed. If either input is missing entirely, stop and offer to run the missing
upstream skill — messages not grounded in both are the guesswork this exists to avoid.

## Step 2 — Select targets

Default: the AIIM's priority targets (actors with a `pathway`), minus any `hold`/monitor
actors — you don't craft messages for an actor the strategy says to leave alone, though the
output should say *why* they're excluded and what would change that. Label each target
**elite** or **frontline** (from the AIIM `side` tag, or infer and note it). Flag any
frontline target specially: its message is preparation for real participation, not a
substitute (see boundaries).

## Step 3 — Draft messages for each target

For each target, assemble strictly from the two inputs:

1. **Where they are → where they need to go.** AIIM position, positionality, and the
   pathway's specific behaviour change. That behaviour change is the goal of every message —
   not "improved perception".
2. **What they currently argue.** Their arguments from the map (verbatim gist + sources),
   plus AIIM evidence. If the map has nothing for them, say so — the messages then lean on
   AIIM positionality alone and are flagged weaker (and lower-confidence at Step 5).
3. **The opening.** Choose the bridging or counter-argument most adjacent to what they
   already say. The heuristic that works: prefer arguments that *concede the valid core of
   the target's objection and redirect it* (to a flat-tax objector, offer the tiered
   design; to an enforcement sceptic, offer the enforcement-first compact) over arguments
   that restate our side's strongest case. A message that answers their actual objection on
   its own terms out-performs our best argument on ours.
4. **Draft messages.** 2–3 per target, each: a framing sentence in the register the target
   uses (fiscal language for a finance ministry, member-interest language for an industry
   body), one supporting evidence point, and a concrete ask tied to the pathway's behaviour
   change. Every factual claim must cite the exact input source it rests on (Step 6 will
   verify the cite, so record it now, don't just assert traceability).

Note the intended **messenger and channel only as an open placeholder** to be decided in
comms-strategy — do not assert who delivers it here.

## Step 4 — Build the personas

For each target, build a **persona strictly from cited material**: its arguments in the
map, its positionality and quoted statements in the AIIM, its `side` and interests. Write a
**provenance table** first — each persona trait → its exact source. The persona knows only
what the documents support: its documented objections, framings and interests, and nothing
else. If the documented base is thin, say the persona is thin — do not pad it.

**Contextual-drift check.** Before using a persona, check that its wording doesn't make the
actor sound more coherent, strategic or settled than its cited arguments warrant (a
negotiated compromise written up as a "strategy"; a contested internal position rendered as
a single settled one). Soften any trait that drifts past its source, mark the personas
that required softening as lower-confidence, and **carry the drift flags into the human gate
below** so a person, not the model alone, signs off on whether the softened persona still
reflects the actor — substring checks can't catch meaning-drift, so it is routed to human
review rather than resolved silently.

### GATE — confirm personas before rehearsing

The personas are the instrument every message is graded against, so a wrong persona
silently corrupts every downstream verdict. **Pause here and put the target list, the
exclusions with reasons, and each persona's provenance table in front of the user for
confirmation before any rehearsal.** Default to pausing; run straight through only if the
user explicitly asked for an unattended pass, and label the output accordingly — and even
then the gate degrades honestly: record in `AUDIT_LOG.md` that it ran unattended with no
human sign-off, never skip it silently. (If a persona rests on a mis-scored AIIM actor, or
carries a drift flag from the check above, this is where it gets caught — before it shapes
what to say, not after.)

Because this skill is agentic (it spawns rehearsal subagents), the autonomy is bounded on
purpose: each subagent gets only the material named in Step 5 (a provenance table + the bare
message) and nothing else, attribution to source is kept intact through to the output, and
`AUDIT_LOG.md` records every subagent spawned — so the more the run does on its own, the more
of its working is on the record, not less.

## Step 5 — Rehearse independently: explore, don't just attack

The point is to see how the message reads **through different stakeholders' eyes**, so the
team walks in having thought beyond its own assumptions — closer to exploring a cast of
perspectives than to a security-style attempt to break the message. It only counts as a
test if the reader is **independent of the author**.

**Run the rehearsal in fresh context.** For each message, spawn a fresh-context subagent
(the Task/Agent tool) that receives ONLY the target's persona provenance table and the bare
message text — **not** the drafting rationale, the chosen opening, the pathway, or the
objective. It reacts cold, as the target, reaching only for objections and framings in the
provenance table (or "no documented objection" if none applies): what lands, what is
misread, which objection surfaces, and — the constructive half — what would make the target
*more* receptive. Then run a **second blind subagent per "other in the room"** — the
personas of allies whose support the message shouldn't cost and opponents who could
weaponise it — each seeing only its own provenance table and the message. A message rarely
reaches only one actor; the question is not only "does the target accept it" but "who else
reads it differently, and does that matter?"

If no subagent tool is available, do the rehearsal in a separate later pass holding only the
provenance table in context (never the drafting rationale), and **state in the output that
the rehearsal was not independent** — do not present a self-graded result as a test.

**Verdict per message:** *lands* (no documented objection defeats it and it doesn't cost an
ally), *needs revision* (a documented objection lands — revise once and re-rehearse), or
*misfires* (it triggers a worse documented argument, e.g. an earmarking promise that awakens
the "leaking base" evasion line, or it alienates an ally). Record the short exchange, not
just the verdict. **Attach a confidence level to every verdict** (high / moderate / low),
keyed to how thick the persona is and how direct its sources are: a *lands* off a two-trait
persona is not the same result as a *lands* off a richly documented one, and the output must
not let them read alike.

Epistemics, stated wherever results appear: this rehearses *coherence against each
stakeholder's documented argument repertoire*. It is a rehearsal partner, not a prediction
of what real people will do — political reaction depends on relationships, timing and
informal knowledge the documents don't hold. Treat every "will land / will misfire" as a
hypothesis to check with people who know the actors. The real test is the room.

## Step 6 — Verify traceability

Before writing the output, verify — don't assume — that the messages are grounded. Re-open
the cited input for **every message's factual claim and every persona trait a verdict
leaned on**, and confirm the source actually says it (quote the supporting line). Fix or cut
anything that doesn't check. Disclose the check in the output: how many claims/traits were
verified, and any mismatches found. This is the difference between "asserted-traceable" and
"verified-traceable".

## Step 7 — Output

A Word document (read the docx skill's SKILL.md first):

1. **Objective, inputs and declared shortcuts** — the shared policy objective; which AIIM
   and argument map fed this (titles, dates); perspective and access-layer status carried
   from the AIIM; the **declared-shortcuts block** (from the top of this skill), stamped
   with the model name/version and run date; and whether the rehearsal was independent
   (subagents) or a disclosed self-graded fallback.
2. **Targets and exclusions** — who's covered, who's excluded (hold/monitor) and why; each
   target labelled elite/frontline; frontline targets flagged for real participation.
3. **Per-target message dossier** — position → pathway; what they argue; the opening; the
   final messages after rehearsal, each with its verdict, confidence level, and the short
   rehearsal exchange.
4. **Message table** — target × message × verdict × confidence, for scanning.
5. **What changed in rehearsal** — the messages revised or dropped and why. This delta is
   the evidence the rehearsal did something; if every message "lands" untouched, either the
   personas were too soft or the rehearsal wasn't independent — investigate and say which.
6. **Coverage note** — the two inputs capture only publicly-documented positions and
   arguments, not private positions, informal relationships or unstated constraints; name
   "validate with people who know the actors" as a **required next step**, not a caveat.
   List any target with no arguments in the map as a declared coverage gap.
7. **Caveats, standing limitations and defensibility note** — personas are not people;
   preparation is not participation; predictions are hypotheses. State the **standing
   visibility-bias limitation every run**: personas inherit the elite/English bias of the
   AIIM and argument map, so frontline and community personas are systematically the
   thinnest and least reliable, exactly where real participation matters most. Then the
   **AI-use disclosure** — an itemised ledger of which steps the model ran (join, drafting,
   persona construction, rehearsal, verdicts) and what a human checked (the Step 4 gate, the
   Step 6 verification), with the rehearsal's independence status and the verification sample
   size. Close with the short defensibility note answering, in plain terms: what these
   messages are for (Purpose), whose perspective they serve and who authorised the framing
   (Authority/Framing), how every claim traces to a verified source (Evidence), which
   judgements are the team's not the model's (Interpretation), how far it was checked
   (Oversight), and who must own and test them before use (Accountability).
8. **Annexes** — join report; persona provenance tables (with drift-softening noted); full
   rehearsal exchanges.

Also deliver `join-report.json`, `AUDIT_LOG.md` (the as-you-go trail), and a machine-readable
`messages.json` (target → messages with verdicts and confidence) so **comms-strategy** can
consume the surviving messages.

## Quality bar

Independent rehearsal actually ran (fresh-context subagents that never saw the drafting
rationale) — or the self-graded fallback is disclosed and the result's confidence
downgraded; the Step 4 human gate was offered (or an unattended pass explicitly requested
and labelled); every message claim and verdict-bearing persona trait verified against its
source at Step 6, with the sample disclosed; every verdict carries a confidence level;
personas checked for contextual drift; targets labelled elite/frontline with the frontline
set's weakness stated; declared shortcuts, coverage note, standing visibility-bias
limitation and AI-use disclosure all present; hold/monitor actors excluded with reasons;
frontline targets flagged for real participation, never replaced by their persona; the
Step 0 appropriateness call made and logged (including any target declined with a non-use
record); `AUDIT_LOG.md` written as-you-go and delivered. Tell the user which messages
changed in rehearsal and why, whether the rehearsal was independent, any target you declined
to simulate and why, and that the tested set is ready for comms-strategy to sequence and
route.
