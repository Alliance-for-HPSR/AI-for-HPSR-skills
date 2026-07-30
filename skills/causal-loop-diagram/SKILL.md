---
name: causal-loop-diagram
description: >-
  Build a causal loop diagram (CLD) for a health policy or health-systems problem
  using the Columbia Mailman / Alliance for Health Policy and Systems Research (WHO)
  six-step method — rich picture, key variables, interrelationship digraph,
  drivers/outcomes, the diagram, and reinforcing/balancing feedback loops — plus
  Meadows leverage points and policy-resistance analysis. Produces an interactive
  self-contained HTML diagram and a written report; exports Mermaid, Graphviz, Vensim.
  Use whenever the user wants to map the dynamics of a complex health-system issue:
  "causal loop diagram", "CLD", "systems map", "feedback loops", "reinforcing/balancing
  loops", "vicious cycle", "leverage points", "system dynamics of…", "map the system
  behind X", "why does this intervention keep failing", "where do we intervene" — even
  if they never say "CLD". Tuned for HPSR; composes with hpsr-rapid-review, aiim-matrix
  and argument-map. Not for a logframe / theory of change, or a quick verbal "what
  causes what" that needs no diagram.
---

# Causal loop diagram builder

A causal loop diagram is a picture of how a system feeds back on itself: variables
joined by signed arrows, closed into loops that either amplify change (reinforcing)
or resist it (balancing). It is the tool systems thinkers reach for when a health
problem is *complex* rather than merely complicated — when cause and effect are
tangled, delayed, and shaped by how people react to the system they are in. The
point is not a pretty diagram; it is to surface the feedback structure driving the
behaviour, challenge the mental models in the room, and find where a small,
well-placed change could shift the whole system.

This skill implements the method taught in *Systems Tools for Complex Health
Systems: A Guide to Creating Causal Loop Diagrams* (Helen de Pinho et al., Columbia
Mailman School of Public Health, coordinated by the Alliance for Health Policy and
Systems Research, WHO). It walks the same six steps a facilitator would, but adapts
them for you working with one person (or alone) instead of a room with sticky notes.

**Hold onto one idea throughout:** a CLD is a model of the *mental models* in play,
not ground truth. It is a "shorthand for what we perceive as current reality." Build
it with conviction, label every link as a claim, and treat it as always revisable.

## Defensible use (non-negotiable)

The WHO/Alliance guidance on AI in health policy and systems research (*AI for HPSR*)
addresses AI-drafted causal loop diagrams directly, and its cautions shape how this
skill must behave. Keep four things true of everything you produce:

- **Draft, then validate — the diagram is an elicitation aid, not the analysis.**
  An AI first pass recovers only a portion of the links and loops an expert group
  would map. So present the CLD as a *structured first pass to argue with*, and say
  plainly that it needs correcting, pruning and **validating with the stakeholders
  whose mental models it claims to represent**. Never present it as a finished
  finding.
- **Don't manufacture consensus.** Models smooth messy reality into tidy arrows; a
  clean diagram can bury contested causal claims and minority views. Surface
  disagreement instead of hiding it — mark links whose mechanism or direction is
  disputed as `"status": "contested"` (they render dotted with a "?" and are listed
  in the report), and note where you had to choose between competing readings.
- **Own the framing, keep a named owner.** The issue, boundary, reference level,
  variable definitions and *whose perspective* the map encodes are framing choices
  that stay with the user, not the model. Confirm them explicitly (below). A named
  person owns the claims before the diagram is used externally.
- **Govern by stakes.** Match how hard you push on verification and sourcing to the
  audience: a private thinking aid needs far less than a diagram feeding a ministerial
  brief or a publication. Record the level in the model's `stakes` field.

These are not add-ons; they are the difference between a defensible systems map and a
fluent but ungrounded one. Two features operationalise them, and you must feed both:

- **Log what you search and include.** As you research, record every input (uploaded
  document, dataset, URL) and every search query into the model's `provenance` field
  (schema below) — including what you deliberately *excluded* and why. The script
  renders this as a "Sources and search log" in the report and the HTML side panel,
  and as a standalone `_sources_log.md`. An empty provenance in research-grounded mode
  is itself a red flag. This is not optional bookkeeping: it is how another person
  inspects the framing and the evidence base.
- **The report self-assesses.** The script scores the model against the four
  commitments and cross-checks the five failures (a "Defensibility assessment"
  section), filled from what the model records — unmarked links, a missing owner, no
  declared stakes all show up as gaps. Read it back as a to-do list and close the gaps
  before the diagram goes anywhere consequential.

## What you produce

The central artifact you and the user co-create is a **model file** (JSON):
variables plus signed, directed links. Everything else is generated from it by
`scripts/build_cld.py`:

- an **interactive HTML diagram** — self-contained (no internet needed), with
  colour-coded +/− links, delay marks, drivers/outcomes styling, a live list of
  reinforcing/balancing loops you can click to trace, an edit mode that flips a
  link's polarity and re-classifies the loops on the spot, and PNG / model-JSON
  export;
- a **written report** documenting each step, the loops, a **defensibility
  assessment** (four commitments + five-failures cross-check), a **sources & search
  log**, and a leverage-point analysis — emitted as Markdown (`_report.md`) and,
  self-contained, as a **Word document** (`_report.docx`) with a rendered **image of
  the diagram embedded**;
- a standalone **sources & search log** (`_sources_log.md`) and a **PNG** of the
  diagram (`_diagram.png`) on request;
- **exports** on request: Mermaid (`.mmd`), Graphviz (`.dot`), and best-effort
  Vensim (`.mdl`).

The Word report and the PNG are produced by the script itself (via `python-docx` and
`matplotlib`), so Word is a guaranteed, self-contained output — no `pandoc` or separate
`docx` skill required. If those libraries are missing in the runtime, the script says so
and still writes the Markdown, which you can convert with `pandoc _report.md -o
_report.docx`; `pip install python-docx matplotlib` restores the built-in path.

The script also does the two things people most often get wrong by hand: counting
arrows to rank drivers vs outcomes, and counting negative links around each loop to
classify it. Trust it for those.

## Before you start: two choices

**Scope — and confirm the framing before building.** A CLD needs a boundary, and the
boundary is a framing choice the user owns. Establish, from the user or by reasonable
inference, and **state back for confirmation** before you build: the **issue/question**
driving the diagram; the **reference level** they can actually influence (national
policy? district? facility? community? an NGO?); the **perspective** — *whose* mental
models the map encodes (a ministry's picture differs from a community health worker's
or a mother's); and the **boundary** — what is in scope and whose voices are included
or left out. Drawing "the whole system" is a failure mode; draw the part that bears on
the issue at the chosen level. Record perspective in the model's `perspective` field
and a responsible person in `owner`. Where it would change the story, **offer to draw
an alternative-perspective version** (e.g. the same issue from a less powerful actor's
vantage) — divergence between the two is itself a finding, not noise.

**Grounding mode** (the user picked "offer both", so ask if unstated):
- **elicited** (default): build from what the user tells you plus careful reasoning,
  the way the workshop runs it — fast, mental-model-driven, explicitly provisional.
- **research-grounded**: before committing links, search the literature and web to
  justify variables and causal links, and record a `source` on edges where you
  have one. Slower but defensible. The `hpsr-rapid-review` skill is the natural way
  to gather that evidence; use it, then bring the findings back here. Do research
  *first*, build the model *after*. **As you go, log each search query and each input
  into `provenance`** (and note what you excluded) so the search trail is inspectable —
  this is the transparency half of "preserve the evidence".

Record the choice in the model's `mode` field — it shows on the diagram and report.

## The workflow

Read `references/method.md` for the full detail of each step (naming rules, the IRD
rules, the seed-model technique, the loop shortcut). The short version:

**1 — Rich picture.** Capture the *situation*, not just the "problem". Inventory the
stakeholders, structures, processes, flows, pressures, perceptions and emotions
around the issue — including things you have little control over. In research-
grounded mode this is where the literature comes in. You are not drawing art; you
are making sure the complexity is on the table before you reduce it. Guard against
the classic trap of representing only the problematic bits, which quietly narrows
the solution space. Summarise it as a short narrative or inventory.

**2 — Key variables.** Distil ~10–14 variables. Name each as a **neutral noun** that
can go up or down over time, so a link reads as "more of A → more/less of B":
- nouns, not actions ("user fees", not "paying user fees");
- measurable or observable, representing a quantity that changes over time;
- neutral, not pre-loaded ("quality of care", not "poor care"; "user fees", not
  "high user fees");
- phrased in the positive sense where possible ("staff motivation", not "staff
  demotivation");
- distinguish perceived from actual when it matters ("perceived quality" vs "actual
  quality").
Include the **outcome of interest** explicitly. Define every variable in one line so
there is a shared understanding of what it captures.

**3 — Interrelationship digraph (IRD).** Consider the variables pairwise and ask, for
each pair, whether one **directly** influences the other. Direct means not via a
third listed variable. If the influence runs both ways, draw the **stronger**
direction only (you can revisit). Think about short-term, long-term and unintended
effects, and try to set your own theory aside — the IRD exists precisely to stop you
jumping straight to the diagram you already believe. These pairwise influences are
the `edges` of your model. (In the HTML, the "Circle (IRD)" layout shows exactly
this view.)

**4 — Drivers and outcomes.** Run the script; it counts arrows in and out of each
variable. More arrows **out** ⇒ the variable behaves as a **driver** (a root cause);
more arrows **in** ⇒ it behaves as an **outcome**. This tells you where the system is
driven from and where it lands — and gives you the seed for the diagram.

**5 — Surface the causal loop diagram.** Start from a **seed**: the outcome of
interest plus its main drivers *at the reference level* (not the most distal ones).
Then build outward using the IRD — add the intermediate variables that explain *how*
one thing drives another, look for links that close into loops, drop links that are
redundant once a longer pathway captures the mechanism (if A→B→C carries the story,
delete a direct A→C), and mark links that carry a significant **delay** (`"delay":
true`) since delays are where imbalances accumulate. Keep it lean: *less is better*.
The aim is a diagram that "tells a clear story about a complex reality without being
overly complex (and not too simple)". You do not have to include every variable.

**6 — Polarity and feedback loops.** Give every link a **polarity**: `+` if the two
variables move the **same** way (more remuneration → more motivation), `−` if they
move **opposite** ways (more user fees → less access). If a link's sign is genuinely
ambiguous, that usually signals two mechanisms are bundled together — split them with
an intermediate variable or flag a delay. Then let the script find the loops and
classify them: a loop with an **even** number of `−` links is **reinforcing** (a
virtuous or vicious cycle that amplifies change); an **odd** number makes it
**balancing** (it resists change and seeks a goal). Read each loop back as a story
("as trust rises, attendance rises, outcomes improve, which further builds
trust…") — if the story rings true, the loop is "right enough".

**Then — leverage and resistance.** Using the loops, identify **leverage points** with
Meadows' four ascending levels (physical → informational → social → conscious) and
name likely points of **policy resistance** and how to mitigate them. This analysis
goes in the report; the framework and the strategic-intervention table are in
`references/leverage-points.md` — read it before writing this section.

Throughout, remember **ongoing revision**: identifying the loops often changes your
understanding and sends you back to adjust variables or links. That is the method
working, not a mistake.

## Building and running the model

Assemble the model as JSON. The annotated schema and a filled example are in
`references/model-schema.md`; a complete worked model ships at
`assets/example-neonatal-model.json` (the guide's neonatal-mortality case — a good
shape to imitate). Minimal shape:

```json
{
  "issue": "…", "reference_level": "…", "perspective": "whose mental models",
  "boundary": "…", "mode": "elicited", "owner": "responsible person",
  "outcome_of_interest": "death_risk_neonate",
  "variables": [{"id": "user_fees", "label": "user fees", "definition": "…"}],
  "edges": [{"from": "user_fees", "to": "access_to_care", "polarity": "-",
             "rationale": "…", "delay": false, "status": "assumed"}]
}
```

Give each edge a `status` — `"evidence"` (grounded in a source or data), `"assumed"`
(expert reasoning), or `"contested"` (mechanism or direction disputed). This is the
mechanism that keeps disagreement visible; contested links render dotted with a "?"
and are listed in the report for stakeholders to resolve.

Write it to a file, then:

```bash
python3 scripts/build_cld.py model.json --outdir OUT --name my_cld
# specific formats only (choose from: html, report, docx, png, analysis,
# mermaid, dot, vensim):
python3 scripts/build_cld.py model.json --outdir OUT --formats html,report,docx
```

The script prints the driver/outcome ranking and the loop tally, and writes the
HTML, report, analysis JSON, and exports. **Read the printed loop summary and the
report back critically** — if the loop count is implausible, or a link you expected
to close a loop doesn't, revisit the edges. Iterate on the model until the loops tell
a coherent story; regenerating is cheap.

## Delivering

- Send the **HTML** with `SendUserFile`. Because a CLD is something users return to,
  edit, and show colleagues, also persist it as an artifact with
  `mcp__remote-devices__create_artifact` on the returned `file_uuid` when a desktop
  is connected (see the host guidance on persisted artifacts).
- Send the **Word report** (`_report.docx`) — the script already built it, with the
  diagram embedded; no extra step. Send the Markdown too if the user prefers it. Only
  reach for the `docx` skill when the user wants heavier styling or a house template
  layered on top.
- Mention the other export formats are available and produce them if asked.
- In your message, give a short read of the system: the outcome, the main drivers,
  the dominant loops (which vicious cycle is in play, which balancing loop is
  holding an intervention back), and the highest-value leverage points. Keep it
  tight — the diagram and report carry the detail.

## Scope notes

Use this for **complex** health-system problems with feedback, delay, and reactive
behaviour. If the user actually wants a linear results chain, logframe, or theory of
change, that is a different (directional, non-feedback) tool — say so rather than
forcing it into loops. If they only want a quick verbal "what causes what", answer
directly; reach for the full build when a diagram earns its keep. For the evidence
behind the links, compose with `hpsr-rapid-review`; for the actors around the issue,
`aiim-matrix`; for the arguments in a contested debate, `argument-map`.
