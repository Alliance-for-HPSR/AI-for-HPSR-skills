# causal-loop-diagram — feedback structure for a health-system problem

**Version 1** · Released alongside the *AI for HPSR* report.

## What it does

Walks the six-step method taught in *Systems Tools for Complex Health Systems*
(de Pinho et al., Columbia Mailman / Alliance, WHO): rich picture, key
variables, interrelationship digraph, drivers and outcomes, the diagram itself,
and the classification of reinforcing and balancing loops, followed by a
leverage-point and policy-resistance analysis. It produces an interactive
self-contained HTML diagram, a Word and Markdown report, a sources log, and
Mermaid, Graphviz and Vensim exports.

## What it can and cannot establish

The skill insists on one idea throughout: a causal loop diagram is a model of
the mental models in play, not ground truth, a "shorthand for what we perceive
as current reality". It also states, following the report, that an AI first
pass recovers only a portion of the links and loops an expert group would map.
The diagram is therefore an elicitation aid, a structured first pass to argue
with, and must never be presented as a finished finding.

Two things in the output are computed rather than judged: the driver and
outcome ranking, which counts arrows in and out of each variable, and the
classification of each loop as reinforcing or balancing, which counts negative
links around it. Those are arithmetic and can be trusted. What they are
arithmetic *over* is a set of claims the model proposed, each marked as
`evidence`, `assumed` or `contested`. A loop is only as real as the links it
runs through.

Disagreement is the thing most easily lost. The skill's own warning is that
models smooth messy reality into tidy arrows, and that a clean diagram can bury
contested causal claims and minority views; contested links are marked, drawn
dotted and listed in the report for stakeholders to resolve. The report's
defensibility assessment is a self-assessment compiled from what the model
recorded, and it says so: read the status column as a to-do list, not a clean
bill of health.

The boundary, the reference level and whose perspective the map encodes are
framing choices that stay with the user. Drawing "the whole system" is
described as a failure mode. Leverage points are candidates for discussion, not
tested interventions.

## Where a human must intervene

Before building, to confirm the issue, the reference level, the perspective,
the boundary, the grounding mode and a named owner. These decide what the
diagram can mean, and the model should not set them silently.

After building, to read the printed loop summary critically and revisit the
edges when a loop count is implausible. And at the end, in validation with the
stakeholders whose mental models the diagram claims to represent. The skill is
explicit that no simulated stakeholder view stands in for a real one, and that
the diagram is an input to participatory validation, not a substitute for it.

## Requirements

A skills-capable system, Python 3, and `python-docx` and `matplotlib` for the
Word report and the diagram image. Without those libraries the script still
writes the Markdown report and says what was skipped. Research-grounded mode
needs web and literature access; in elicited mode there is no retrieval bias
because there is no retrieval, but equally no external corroboration, and links
should be read as provisional. Without a harness that runs the script and holds
the framing confirmation, the method still applies but the loop classification
and the defensibility assessment are not produced.

## Known failure modes

- Under-recovery: fewer links and loops than a group of experts would surface.
- Smoothing contested claims into confident arrows when link status is left
  unmarked.
- An empty provenance field in research-grounded mode, which the skill calls a
  red flag in itself.
- Visibility bias in research-grounded mode, retrieval skewing towards
  well-indexed, English-language and high-income sources.
- Treating a complex problem as a merely complicated one, and solving a problem
  that has not yet been understood.
- Rich-picture traps, above all representing the problem rather than the
  situation, which narrows the solution space before analysis starts.
- Ambiguous link polarity, which usually means two mechanisms are bundled into
  one arrow.

## Status

Available. Version 1. It is not a logframe or theory of change; those are
directional tools without feedback, and the skill declines to force them into
loops.
