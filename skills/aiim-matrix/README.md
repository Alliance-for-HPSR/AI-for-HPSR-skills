# aiim-matrix — Alignment, Interest and Influence Matrix

**Version 1** · Released alongside the *AI for HPSR* report.

## What it does

Builds an Alignment, Interest and Influence Matrix for one stated policy
objective, following Mendizabal's RAPID/ODI method: 10 to 18 named actors
scored on alignment and on interest, the most influential marked, a suggested
approach for each, and a pathway of intended behaviour change for priority
targets. It delivers an editable HTML matrix, a Word report and a research log
covering every source consulted, including those discarded.

## What it can and cannot establish

The matrix records where actors have publicly behaved as though they stand, on
the date it was built, in the documents the searches reached. Those placements
are hypotheses drawn from public behaviour at a point in time, which the method
expects to be challenged and corroborated with people who know the actors.
Scores are the model's reading of behaviour, not political fact, and the matrix
confers no legitimacy on any placement.

One layer is different in kind. Alignment and interest are researchable claims
about public conduct. Access, the green circles marking actors the
commissioning organisation can actually reach, is a claim about the user's own
relationships and cannot be researched. Green circles come only from what the
user supplies, or from the rare case true by definition; on an unattended run
the layer stays blank and both outputs must say so, because an assumed green
circle "fabricates the exact information the tool exists to elicit", and the
influential-and-accessible strategy readout inherits the fabrication.

Elite skew is named as "the predictable failure of this tool". Research over
English-language policy documents over-represents ministries, donors, industry
and national NGOs while the people the objective acts on stay thinly evidenced.
The outputs must say which categories are thin, and that thinness usually
reflects what is documented online rather than who matters. Volume of coverage
is a weak signal of interest, the landscape sampled being itself algorithmically
mediated. A position resting only on press coverage cannot be marked high
confidence, and an actor who belongs but cannot be evidenced goes to the parking
lot, not onto the map.

## Where a human must intervene

The seed question comes first because it collects what research cannot: the
objective, whose matrix this is, which actors the team has genuine working
relationships with, and the verification depth. Access is the hard gate.
Verification verdicts then need a person to see them, since unsupported
evidence is removed and the actor re-researched or parked. The last gate is the
team: the report must say a desk AIIM is a starting point to be validated and
re-scored, and the page is editable so they can do it.

## Requirements

A skills-capable system with web search and fetch, Python 3 with matplotlib for
the verifier and the static image, the docx skill for the report, a headless
browser for the render check, and a subagent tool for the citation audit.
Without subagents the audit is run by the context that built the matrix, and
the report must say it was not independent. Without a browser the render check
is skipped and noted. Without a harness that executes scripts and holds gates,
this is a method statement rather than a pipeline.

## Known failure modes

- Elite skew. The verifier counts frontline against elite actors but cannot
  find what was never searched for.
- Timid clustering of every actor between 40 and 70; the verifier flags narrow
  axis spread.
- Confusing interest with alignment, which produces an all-allies matrix.
  Opposition is high interest.
- Contextual drift: a positionality that makes an actor sound more coherent or
  settled than the source warrants. Nothing is factually wrong, so ordinary
  fact-checking misses it.
- Retyped or constructed URLs; only links actually visited may be cited.
- A research log reconstructed at the end, which drops the dead ends that are
  part of the audit trail.

## Status

Available. Version 1. No validation study has been carried out on the
placements it produces, and outputs carry no WHO or Alliance endorsement.
