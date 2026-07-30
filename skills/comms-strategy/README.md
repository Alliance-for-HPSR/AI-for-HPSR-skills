# comms-strategy — sequencing and routing an engagement plan

**Version 1** · Released alongside the *AI for HPSR* report.

## What it does

Takes an AIIM stakeholder matrix and, ideally, the tested messages from the
message-testing skill, and lays out how and when to engage: messenger, channel,
venue and decision window for each priority target, then the sequence,
dependencies, coalition, timeline and the output formats each move needs. It
produces a Word engagement strategy. It does not draft or re-test messages; it
routes them.

## What it can and cannot establish

The governing principle is taken from the report's account of this exact use.
AI can organise the options and make assumptions visible, but the choices are
political and relational and stay with the practitioner. The skill states what
this rules out: a plan "can show that a finance-ministry brief, a committee
discussion and a civil-society mobilisation could be sequenced a certain way;
it cannot know whether the trust exists, whether the timing is politically
realistic, or whether a coalition would hold". Every element of the plan is
therefore written as an option with its assumption visible, not as a decision.

Two boundaries hold throughout. Preparation is not participation: this prepares
engagement, it cannot do it. And confident political predictions are hypotheses
rather than forecasts.

Messengers are the sharpest constraint. They may be drawn only from the AIIM's
access layer, and the skill may never assert a relationship the AIIM does not
contain. Where the access layer is blank, because the user supplied no
relationship information, the plan names messenger types instead and flags that
the real choice awaits the team's own knowledge. Channels are likewise limited
to where an actor demonstrably speaks and listens on the evidence in the AIIM.

The plan inherits everything its inputs are limited by. If the AIIM
over-represents policy elites, so does the engagement plan. If the messages
were not rehearsed, the strategy routes untested wording and must say so. The
plan can identify where a coalition would need to hold; it cannot judge whether
it will.

## Where a human must intervene

At the point of decision, which is most of the plan. Timing against a political
calendar, whether a messenger will in fact carry a message, whether a
relationship exists at all, and whether a coalition survives contact are
judgements the skill hands back explicitly. The delivery message is required to
say where the plan is firmest and where it most needs the team's political
judgement.

Engagement with frontline and community actors must be planned as real
participation rather than as broadcast, which is a design decision, not a
preference. And a named owner has to accept the plan before it is used.

## Requirements

A skills-capable system, an AIIM matrix as `data.json` or from the interactive
page, and the docx skill for the output. The tested messages from
message-testing are strongly preferred; `messages.json` is what the skill
consumes.

There are no scripts and the skill does no fresh research, so its coverage is
exactly the coverage of its two inputs. Without an AIIM it should not run; the
skill offers to build one first. Without tested messages it can still produce a
plan, but must flag that what it routes has not been rehearsed.

## Known failure modes

- Asserting a messenger or relationship the access layer does not contain,
  which is the failure the blank-layer rule exists to prevent.
- A sequence read as a forecast rather than as an option set.
- Timing built on a policy calendar that has since moved.
- Broadcast to frontline actors dressed as engagement.
- Inheriting a stale, elite-skewed or unvalidated AIIM without saying so.
- Moves that stall because they depend on an evidence product, such as a
  costing or a pilot result, that does not yet exist.

## Status

Available. Version 1. It is the last step of a chain: aiim-matrix, then
argument-map, then message-testing, then this. Run out of order, its plan rests
on inputs it cannot check.
