# message-testing — rehearsing messages against stakeholder personas

**Version 1** · Released alongside the *AI for HPSR* report.

## What it does

Takes a stakeholder matrix and an argument map for a policy objective, drafts a message for each priority target, and rehearses each message against an evidence-grounded persona of the people it must reach. The output is a set of tested messages with the objections each is likely to meet. It produces what to say; the companion comms-strategy skill produces who delivers it, through which channel and when.

## What it can and cannot establish

A persona is a rehearsal device. It cannot supply consent, lived experience, representation or political accountability, and a message that survives persona testing has not been validated by anyone. It has been argued with by a model working from a documented record.

Three limits follow from how the personas are built, and the skill states all three itself.

Personas are bounded by the documented record. A persona is only as rich as what its subject has said in public, so the decisive objection may be one they have never stated publicly, and no persona can raise what its sources do not contain. This bites unevenly: community and frontline personas are systematically the thinnest and least reliable, which is exactly where the consequences of getting a message wrong are highest.

The same reasoning drafts the message, builds the persona and grades the rehearsal. That is a closed loop, and agreement inside it is not evidence. A persona that finds a message persuasive has told you the message is internally consistent with the record the persona was built from, not that it will work.

It prepares engagement and cannot do it. Rehearsing what a ministry might say is not consulting the ministry, and the skill treats any use that substitutes for that as out of scope.

## Where a human must intervene

The first gate comes before any persona is built. The skill asks whether persona testing is appropriate at all, and has three honest answers: proceed where the target is a well-documented institutional actor; proceed but mark the persona low-confidence and say so in the output where the target is thinly documented; or decline where the target is a community or group who should be engaged directly, recording the recommendation to engage them as the finding. Declining is a defensible outcome, not a failure.

The second is the message itself. Wording that carries a commitment, a claim about evidence, or an implication about who supports what is the team's to approve. The third is the decision about who is a target at all: the exclusions matter as much as the list, and both are recorded.

## Requirements

Needs the outputs of the aiim-matrix and argument-map skills, or equivalent documented material about actors and positions. Runs best in a system that supports skills, so the run log is written as it proceeds. Without web access the personas can only be built from material you supply, which narrows them further and should be stated in the output.

## Known failure modes

Persona-as-participant, which the report names as one of its five recurring failures and which this skill is designed to make harder rather than impossible. Drift toward a persona that agrees, since a model asked to voice an objection will often voice a manageable one. False confidence from thin sources, particularly for community actors. And treating a rehearsed message as a tested message when it has been tested against a construct, not an audience.

## Status

Available.
