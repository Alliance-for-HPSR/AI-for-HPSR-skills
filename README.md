# AI for HPSR — skills library

Skills and agent teams accompanying the Alliance for Health Policy and Systems Research report *Artificial intelligence for health policy and systems research*.

A skill is a named, versioned bundle of instructions, context and constraints that an AI system loads when a particular kind of task comes up. It is plain text, not software: a description of a method, written precisely enough that a system can follow it and a reader can audit it.

The difference between a prompt and a skill is where the method lives. A prompt asks a model to behave a certain way this once. A skill makes the behaviour structural — the source hierarchy, the decision gates, the process log and the verification steps are built in rather than remembered. Discipline that depends on memory fails on the day someone is in a hurry.

Everything here is free to download, adapt and rebuild.

## Using them

**With a system that supports skills.** Copy the skill folder into your assistant's skills directory, or upload it where your tool expects skills to live. The system loads it when a relevant task arises. This is the fullest form: scripts run, gates hold, logs get written.

**With any other capable model, including open-weight models you host yourself.** Open the skill's `SKILL.md` and give it to the model as instructions at the start of the session, along with the reference files it points to. You will get most of the analytic discipline — the source hierarchy, the sequence of steps, the things it refuses to do, the structure of the output.

What you will not get, without a system built to run skills, is the part that enforces rather than asks: automatic invocation when the task arises, execution of the skill's scripts, controlled access to files and external sources, and a process log written as the run proceeds. The report calls this layer the harness, and it is where governance is actually implemented — a model can be told to stop at a checkpoint and carry on anyway; a workflow that will not resume without recorded sign-off cannot. A skill used this way is a method statement, not a pipeline. That is a reasonable way to work, and worth stating in your methods.

The agent teams depend more heavily on the harness still, because they rely on separated permissions between agents — a checker that cannot edit what it checks — and permissions belong to the system running them, not to the instructions.

**Read the README in each skill folder before relying on it.** That is where the limitations live: what the method can and cannot establish, where its evidence is thin, what its own checks will not catch.

## Adapting them

These are starting points. Fork them.

The obvious extensions are connections to sources we could not assume everyone has — a national health information system, an institutional repository, a licensed database, a survey platform, an internal document store. Where a skill retrieves evidence, the retrieval step is deliberately separable, so it can be pointed at your own sources without rewriting the method around it.

Others worth making: translating outputs and prompts into your team's working language; adjusting a source hierarchy so national and subnational sources rank above international ones; changing verification depth to match what your institution requires; replacing an appraisal framework with the one your field uses.

Contributions are welcome, particularly skills built in settings this library was not written in, and honest reports of where a skill failed. See `CONTRIBUTING.md`.

## What we are not saying

These skills were developed by the Alliance for Health Policy and Systems Research alongside the report, and several were built and used in the Alliance's own work — which is how their limitations were found.

**We are not responsible for what they produce.** They are methodological aids, not validated instruments. They carry no WHO or Alliance endorsement of any output generated with them, of any conclusion drawn from that output, or of any AI product used to run them. Outputs must be verified against sources by the people who will stand behind them, and responsibility for a claim rests with the named person or institution making it.

Mention of any tool, model or provider is descriptive, not an endorsement. Naming a system does not imply it is suitable for your data, your setting or your regulatory position. Questions of consent, data protection and sovereignty are yours to answer before anything sensitive is processed; Chapter 3.3 of the report sets out how.

Use of these skills is also subject to the terms of whatever AI system you run them on, which is not something we control.

## Start here: `hpsr-skill-discipline`

One skill in this library has the report itself as its subject, and it is the one to read first — whether you intend to build a skill, adapt one of ours, or judge whether any of this is trustworthy.

`hpsr-skill-discipline` encodes what the report asks of any AI-supported method: a documented process and audit trail, verifiers proportionate to what is at stake, an explicit check for drift as well as fabrication, preserved disagreement, human-owned framing and legitimacy-bearing work, AI-use disclosure, and an appropriateness gate that lets a skill decline. It runs in two modes — building those requirements into a new skill, and auditing an existing one against a ten-check rubric with evidence for each verdict.

It is how the report keeps being true of things built after it, including things built by people we will never meet. It is also the honest place to start reading, because it states what these skills are being held to, and you can then judge the rest against that standard rather than taking our word for it.

## The library

Nine skills for HPSR tasks, in lifecycle order.

| Skill | What it does | Report | Status |
|---|---|---|---|
| `hpsr-annotated-bibliography` | Builds a curated source list with a written annotation per entry against a standard template | 2.2, 2.6 | Available |
| `causal-loop-diagram` | Drafts candidate causal structures – variables, links, polarities, feedback loops – from qualitative material, for a team to argue with | 2.3, 2.5 | Available |
| `qualitative-coding` | Multi-pass coding under deliberately varied analytic lenses, with human gates on the codebook and on adjudication | 2.5 | Available |
| `hpsr-rapid-review` | Searches the literature, screens and appraises, synthesizes a decision-ready review with its shortcuts declared | 2.6 | Available |
| `citation-verification` | Checks whether cited sources actually support the claims made against them | 2.6, 3.3 | Available |
| `aiim-matrix` | Maps actors by alignment, interest and influence, with positions evidenced rather than guessed | 2.7 | Available |
| `argument-map` | Maps a contested policy debate as sourced positions, showing what supports, counters and bridges what | 2.7 | Available |
| `message-testing` | Rehearses draft messages against evidence-grounded personas of the people they must reach | 2.7 | Available |
| `comms-strategy` | Turns a stakeholder matrix and tested messages into messenger, channel, sequencing and timing decisions | 2.7 | Available |

The engagement skills are built to hand off to each other: an argument map seeds a stakeholder matrix, the matrix and the map together seed message testing, and tested messages seed the communications strategy. Each works alone, but the chain is where they earn their keep.

## Agent teams

`hpsr-research-team` (v0.6.0) is a principal-investigator protocol coordinating fourteen specialist agents — retrieval, country context, qualitative and quantitative analysis, health economics, systems thinking, policy analysis, fact-checking, adversarial critique, ethics screening, synthesis, data visualization and communications — with three human gates and a required audit log.

Where a skill makes one behaviour structural, a team makes checking structural: the fact-checker and critic are read-only by design, so their findings arrive as claims for a person to act on rather than as edits, and the synthesis writer has no web access, so it cannot introduce a source that has not been verified. See `teams/` for what it can and cannot do.

## Citing a skill

*Alliance for Health Policy and Systems Research. [Skill name], version [n]. AI for HPSR skills library; accessed [date].*

The version matters. Skills change, and an output is only reproducible against the version that produced it — the same reason the report asks you to record model names and versions in your disclosure.

## Licence

See `LICENCE`.
