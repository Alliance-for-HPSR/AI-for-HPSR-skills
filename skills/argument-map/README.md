# argument-map — mapping a contested policy debate

**Version 1** · Released alongside the *AI for HPSR* report.

## What it does

Turns a directional policy question into an interactive map of the debate:
every significant argument a node marked as supporting action, resisting it or
bridging, joined by supports, counters and bridges edges, with persona views
that resize nodes by what each stakeholder must answer. Every node cites a real
document where the argument is made. It delivers a self-contained HTML map, a
Word companion and a sources CSV.

## What it can and cannot establish

The skill's honesty stance is stated as non-negotiable: the arguments are
grounded, because each cites a source, but "the structure (decomposition,
edges, weights) is still analytical judgement". Every map carries a methods
note saying what was searched, when, and which layers are interpretive, and is
never to be presented as definitive or exhaustive. A map shows what is being
argued and by whom; it does not show who is right, and it is not an evidence
review of whether the policy works.

The structural hazard the skill names for itself is false symmetry: "A node map
is a symmetry machine: it renders every position as an equal-size node, which
quietly implies the sides are equally evidenced, equally held, and equally
legitimate. Often they are not." Three disciplines follow. Never pad a thin
side to look balanced, since a lopsided debate is itself a finding. Let the
evidence grade carry the difference between empirical and values claims, and
name the asymmetry in words, because equal node sizes will not. Watch for one
actor wearing many hats, where a well-resourced interest restated through
proxies looks like five independent constituencies.

Bridges are the skill's "most seductive and most falsifiable output", because a
model under pressure to find common ground will invent it. A bridge counts only
where the sources show both camps invoking it; a map with none is an honest
finding.

Stances are relative to the framing question, so reframing restructures the map
rather than relabelling it: it is an artefact of one framing, printed verbatim
on the map. Personas are salience devices, showing what a briefing must answer,
not what a person will say.

## Where a human must intervene

At the scope gate, which fixes the framing question, the source layers, the
verification depth and a named person or institution accountable for the
claims; where a run is unattended and no owner is knowable, the skill says so
rather than inventing one. And after verification, because verdicts have
consequences: unsupported nodes are never shipped as they stand, drift means
rewriting a summary down to what the source says, and a bridge judged one-sided
or analyst-inferred is demoted. The balance note is the analyst's to write.

## Requirements

A skills-capable system with web search and fetch, Python 3 for the build and
verification scripts, Node with the `docx` package for the Word companion,
Playwright and Chromium for the render check and static image, and a subagent
tool for the citation audit, manufactured-bridge check, steelman review and
missing-voices critic. Without subagents the map drops to structural checks and
the methods note must declare it unverified, which is itself a verification
outcome. Without a headless browser the Word file is built without its image
and says so. Every source layer is free and no platform is scraped;
`references/media-sources.md` sets out what social and video sources really
require.

## Known failure modes

- False symmetry, and padding a thin side to manufacture parity.
- Invented bridges, or one-sided common ground presented as shared.
- Contextual drift in steelman summaries, which the skill notes is "exactly
  where it creeps in": nothing fabricated, but the claim made more coherent or
  settled than the source supports.
- Sourcing a country's debate to think tanks outside it.
- A structure summary that contradicts the computed counts.
- A missing-voices critic that finds nothing, which usually means it was
  prompted too gently.

## Status

Available. Version 1. The viewer is deliberately unbranded so that maps built
by others do not read as an institutional product; branding belongs on a
companion memo, not on the map.
