# Contributing

This library is maintained by the Alliance for Health Policy and Systems Research. Contributions are welcome, and two kinds are especially useful.

## Tell us where a skill failed

More valuable than a fix. Open an issue describing what you asked for, what the skill produced, and what was wrong with it — the model and version you used, if you know them. Failure reports are how the limitations sections get written honestly, and a skill that has never failed in public is a skill nobody has tested.

## Propose a skill, or a change to one

Fork, work in a branch, open a pull request. Before you do, run your skill past `skills/hpsr-skill-discipline` — it audits against the disciplines the report asks for and will tell you what is missing. We will run it too.

What we look for:

- **A stated method, not a wrapper.** The skill should encode a way of working that a person could follow, and say where a person must intervene.
- **Gates.** Named points where the run stops for a human decision, placed where judgement is constitutive of the method rather than where it is convenient.
- **A process log.** Written as the run proceeds, not reconstructed afterwards. Queries as executed, decisions with reasons, provenance and read-depth of sources, model name, version and run date.
- **A README with real limitations.** What the method can and cannot establish; what its own checks share blind spots with. If the README reads like marketing, it is not finished.
- **An appropriateness gate.** The skill should be able to decline — for methods constituted by human reflexivity, where consent does not cover machine processing, or where community authority is at stake — and record why. A skill that can refuse is more defensible than one that cannot.
- **A CHANGELOG.** Every change that alters what the skill does gets a line and a version bump.

What we will push back on: skills that automate legitimacy-bearing work, that simulate people who should be consulted, that present agreement between AI passes as validity, or that make a claim the process cannot support.

## Adaptations for your own setting

You do not need our permission, and you do not need to contribute them back. If you do — a source hierarchy tuned to a national evidence base, a translated variant, an integration with a health information system — say in the pull request what setting it was built for and what you changed. Adaptations that stay honest about their scope are more useful than ones that claim generality.

## Provenance

If a contribution was itself produced with AI assistance, disclose that in the pull request in the terms the report sets out: tool and version, what it did, what you verified, what you are standing behind. We hold contributions to the standard the report asks of everyone else, including us.
