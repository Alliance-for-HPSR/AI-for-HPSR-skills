---
name: comms-strategy
description: Turn a stakeholder matrix (AIIM) and a set of tested messages into a communications and engagement strategy — messenger, channel, venue, sequencing, coalition and timing against decision windows, as a phased plan. Use this whenever the user wants to plan how and when to engage, not just what to say — "comms strategy", "communications plan", "engagement plan", "influence plan", "advocacy strategy", "campaign plan", "how do we roll this out", "who delivers this and when", "sequencing", "engagement timeline", "which channels" — especially when an AIIM matrix (and ideally the message-testing output) already exists. This is the "how and when" step; the companion message-testing skill produces the "what to say" it builds on. If there's no AIIM yet, offer to run aiim-matrix first. Not for generic marketing or a media plan with no stakeholder targeting.
---

# Communications & engagement strategy

This skill plans *how and when* to engage: for each priority stakeholder and for the
campaign as a whole, it sets messenger, channel, venue, sequence, coalition and timing
against real decision windows, and lays them out as a phased plan. It is the "strategy and
timing" step of engagement. It builds on the AIIM (who matters, who's influential, who the
team can reach, and each target's pathway) and, ideally, on the tested messages from the
**message-testing** skill (what to say, already rehearsed). It does not re-draft or re-test
messages — that is message-testing's job; it routes and sequences them.

Where this sits in the family: **aiim-matrix** (who's who) → **argument-map** (what's
arguable) → **message-testing** (what to say) → **comms-strategy** (how/when — this skill).

The governing principle, from the *AI for HPSR* report's account of this exact use: AI can
organise the options and make assumptions visible, but the choices are political and
relational and stay with the practitioner. The plan can show that a finance-ministry brief,
a committee discussion and a civil-society mobilisation *could* be sequenced a certain way;
it cannot know whether the trust exists, whether the timing is politically realistic, or
whether a coalition would hold. So every element below is an **option with its assumptions
made explicit**, for a human team to decide — not a decision. And the two boundaries hold:
preparation is not participation (this prepares engagement, it cannot do it), and confident
political predictions are hypotheses, not forecasts.

## Step 1 — Load inputs

- **AIIM** (required): `data.json` or the page's `<script id="aiim-data">` tag. Use the
  influence flags, the **access layer** (green circles — who the team can actually reach),
  each target's **pathway** (the behaviour change sought), `side` (elite/frontline), and
  the media/social evidence (where each actor demonstrably speaks and listens).
- **Tested messages** (strongly preferred): `messages.json` from message-testing, or its
  Word dossier. If absent, you can still build the strategy from the AIIM, but flag that the
  messages it routes have not been rehearsed, and offer to run message-testing first.
- **Objective and perspective**: carry them verbatim from the AIIM, including whether the
  perspective was user-supplied or inferred, and whether the access layer is populated or
  blank.

## Step 2 — The core play

One or two paragraphs: the campaign's theory of change across actors — who moves first,
what that unlocks, where the leverage is. Derive it from the AIIM, not intuition: the most
influential *and* reachable actors (red + green) are usually where effort concentrates;
influential-but-unreachable actors may need an indirect route through a reachable ally; an
accessible-but-not-influential actor earns effort when it can move an influential one.
Name the sequence logic explicitly (e.g. "secure the revenue-credible technical actor
first, because the finance ministry will not move until the numbers are contested").

## Step 3 — Per-target engagement line

For each priority target (the AIIM's pathway actors), set out — each as an option with its
assumption visible:

1. **Messenger.** Who delivers, drawn from the AIIM **access layer**. Indirect routes count
   (a reachable ally who can reach an unreachable influential target). **If the access
   layer is blank** (the AIIM leaves it blank when the user gave no relationship info),
   name messenger *types* ("a revenue-credible voice — the revenue authority or a compliant
   manufacturer") and flag that the real choice awaits the team's relationships. Never
   assert a relationship the AIIM doesn't contain.
2. **Channel.** Where this actor demonstrably listens, from the AIIM's media/social
   evidence — a pre-budget submission, a committee hearing, a trade paper, a ministerial
   briefing, a specific convening. Note channel credibility: an institutional-logo brief
   carries reputational weight; a community channel depends on trust and local language; a
   public/audio product raises authenticity and attribution questions.
3. **Venue and moment.** The specific forum and the decision window that makes it timely
   (a budget cycle, a bill reading, a strategy launch, an election calendar).
4. **Message(s) to carry.** The tested message(s) for this target from message-testing,
   referenced by id — not re-drafted here.

## Step 4 — Sequencing, coalition and dependencies

- **Sequence.** Order the moves so each sets up the next; make the dependencies explicit.
- **Dependencies on evidence products.** Flag where a move needs an output that does not yet
  exist (a costing, a brief, a pilot result) — a common reason sequences stall.
- **Coalition.** Who needs to be aligned and moving together (from the AIIM's allies and
  accessible actors); what would make the coalition hold or fracture — noting the model
  cannot judge whether it actually will.

## Step 5 — Timeline

A phased plan (e.g. next quarter / 6 / 12 months) mapping the per-target moves onto the
policy calendar and decision windows. Keep it a Gantt-style table or a phased list, and
mark which moves are gated on the evidence products from Step 4.

## Step 6 — Translation across formats

The same evidence usually needs several forms. For the key moves, list the output each
requires — ministerial brief, budget slide, committee testimony, op-ed/media line, a
community-facing script in local language, a one-page visual for implementers — with the
credibility caveat for each channel (Step 3). Draft only if asked; the default is to
specify what's needed and leave drafting to a focused pass.

## Step 7 — Output

A Word engagement-strategy document (read the docx skill's SKILL.md first):

1. **Objective, perspective and inputs** — carried from the AIIM; access-layer and
   message-provenance status stated plainly.
2. **The core play** — Step 2.
3. **Engagement plan by target** — Step 3, one block per target.
4. **Sequence and coalition** — Step 4, with a dependency list.
5. **Timeline** — Step 5.
6. **Outputs needed** — Step 6 (the translation table).
7. **Risks and contingencies** — moves that could trigger documented opposition (from the
   argument map / AIIM), and what the team would do if a window closes or an actor hardens.
8. **Caveats and defensibility note** — AI organised the options; the team owns the choices;
   trust, timing and whether a coalition holds are human judgements the model cannot make;
   predictions are hypotheses. Close with the short note answering, in plain terms: what the
   plan is for (Purpose), whose perspective and who authorised it (Authority/Framing), how
   its moves trace to the AIIM and tested messages (Evidence), which calls are the team's
   not the model's (Interpretation), how far it was checked (Oversight), and who owns and
   must validate it (Accountability).

Optionally, a per-target one-page briefing sheet if the user wants something to hand a
messenger. If a Claude desktop is connected and the plan is something the team will revisit,
consider a self-contained HTML version they can keep.

## Quality bar

Every routing choice traces to the AIIM (messengers only from the access layer, or named as
provisional types when it's blank; channels only from evidenced behaviour); messages
referenced from message-testing, not re-invented; the sequence has explicit dependencies;
frontline-side engagement is planned as real participation, not a broadcast; every element
reads as an option with its assumption visible, not a decided fact; caveats and
defensibility note present. Tell the user where the plan is firmest and where it most needs
their political judgement — especially any messenger left provisional by a blank access
layer.
