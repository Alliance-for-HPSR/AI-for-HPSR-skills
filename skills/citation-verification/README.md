# citation-verification — checking whether sources support the claims made

**Version 1** · Released alongside the *AI for HPSR* report.

## What it does

Runs a six-phase check over a document with inline citations and a reference
list: source gathering, a claim-by-claim verification by one sub-agent, an
independent audit by a second, up to two rounds of resolution, a consolidated
report, and a pause for the user. It proposes corrections; it does not apply
them until told which ones to apply.

## What it can and cannot establish

It establishes whether the source text that was actually retrieved supports
each cited claim, using seven verdicts: supported, partially supported,
unsupported, editorial inference, source content potentially incomplete, source
inaccessible. That is a narrower question than whether the claim is true. The
skill is not for general fact-checking without a source document, and it cannot
tell you that a better source exists or that a citation is missing from the
literature; it can only flag a factual statement that probably needs one.

Every verdict is tagged with its evidence basis, and the tags carry the weight.
Provided sources and full-page fetches are high confidence. Partial fetches and
search snippets are provisional and are listed separately for manual review.
Source inaccessible is not the same as unsupported, and source content
potentially incomplete is not either; the skill keeps the distinction because
collapsing it produces false negatives. Where more than half the sources are
inaccessible or partial, the run pauses rather than producing a verification
that reads better than its evidence base.

Two sub-agents reading independently is a stronger check than one, and it is
what the design turns on. It is not proof. The skill's own remedy for
persistent disagreement is a person: unresolved disagreements after two rounds
are named as the top manual-check priority, because a human needs to read the
source. Agreement between the agents should be read the same way, as agreement
rather than as validation.

Editorial inference is not treated as an error. Some inferences are worth
keeping with softened language, and the skill leaves that to the user. Where an
impact or scale claim rests on an organisation describing its own work, the
verdict is flagged as an organisational source rather than downgraded.

## Where a human must intervene

At the source quality gate after Phase 1, where a weak source base should stop
the run rather than shape a report. At Phase 6, which is a mandatory pause: the
report is presented with its counts and no text in the original document has
been changed. On unresolved disagreements and on any verdict resting on partial
or snippet evidence. And on the corrections themselves, which are applied only
as approved, to a copy, leaving anything unflagged untouched.

## Requirements

A skills-capable system with sub-agents, web search and fetch, and file reading
for .docx, .pdf and .md. No connectors or MCP servers are needed. Pre-fetched
sources placed in the sources folder are the most reliable path, since
extraction completeness is then controlled by the user rather than by whatever
a blocked URL returns.

Without sub-agents, the audit and resolution phases collapse into a single
reading by the context that produced the first one, and the cross-check the
design depends on is gone. Without web access the skill runs only against
sources supplied locally. Without a harness that holds the pause, nothing
prevents a run from proceeding past Phase 6.

## Known failure modes

- Verifying against truncated text. The word-count rule and the incomplete
  verdict catch some of it; truncation is not always detectable.
- Leniency on deep-verification claims, which is why statistics, scale
  descriptors and outcome comparisons marked supported are re-checked by the
  second agent.
- Misattribution across a parent organisation, a sibling programme or a
  different initiative.
- Confusing metadata describing a subject with metadata describing the
  publication.
- Snippet-based verdicts read as though they were full-text ones.
- Two agents agreeing on a misreading.

## Status

Available. Version 1. This is the least instrumented skill in the library: it
bundles no verifier script and keeps no separate audit log, so its record is the
report itself, including the agent transcript and the source inventory.
