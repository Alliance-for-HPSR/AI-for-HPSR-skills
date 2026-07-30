# The six-step method in detail

This is the working detail behind the six steps in SKILL.md, distilled from
*Systems Tools for Complex Health Systems: A Guide to Creating Causal Loop Diagrams*
(de Pinho et al., Columbia Mailman / Alliance for Health Policy and Systems
Research, WHO, 2015). Read it when you need the fine print on naming, the IRD rules,
seeding the diagram, or the loop shortcut.

## Table of contents
1. Systems framing — why a CLD, and when
2. Step 1 — Rich picture (and its five traps)
3. Step 2 — Key variables (naming rules)
4. Step 3 — Interrelationship digraph (IRD)
5. Step 4 — Drivers and outcomes
6. Step 5 — Surfacing the CLD (seed → build → prune)
7. Step 6 — Polarity and feedback-loop typing
8. Behaviour-over-time graphs (optional)
9. Reviewing any CLD — the standard questions

---

## 1. Systems framing — why a CLD, and when

Health systems are **complex adaptive systems**: many actors with freedom to act,
whose actions are interconnected so one agent's move changes the context for others.
Cause and effect are hard to trace linearly, behaviour emerges from feedback, effects
are often delayed, and well-intentioned actions can produce counterintuitive results
long after — this is **policy resistance**. The common failure is to treat a *complex*
problem as merely *complicated* (decomposable, predictable, solvable by expertise)
and so "come up with the perfect solution for a problem that has not been adequately
understood" (a Type III error). A CLD is the tool for holding the complexity in view
before intervening.

Distinguish: **simple** (a recipe — reliably repeatable), **complicated** (a rocket —
hard but knowable, expertise transfers), **complex** (raising a child — every case
unique, relationships central, outcome uncertain). Use this skill for the complex.

## 2. Step 1 — Rich picture (and its five traps)

A rich picture represents *the situation at a moment in time* — elements,
relationships, emotions and interactions — richly enough to suggest many stories. Its
job is to get complexity onto the table before you reduce it. You are not producing
art; you are inventorying stakeholders, structures, processes, flows, pressures,
perceptions and reported facts, including things outside your control. Traps to avoid:

1. **Problem, not situation.** Representing only the "problematic" elements strips out
   the complexity and pre-limits solutions. Ask: does this represent the *situation*,
   or just my interpretation of the problem?
2. **Impoverished picture.** Thin pictures miss the point; useful ones are packed and
   carry multiple stories. Ask: have I included everything I know about the situation?
3. **Imposed analysis/structure.** Don't let an existing org chart or your pet theory
   take over. Jot interpretations down *as questions* elsewhere so they stop crowding
   the picture. Ask: is this telling one story or many?
4. **Words and wordiness.** Too much text hides patterns. Ask: do I have to read a lot
   to see the relationships?
5. **The "final version" trap.** It is never finished; add insights as they surface.

For an AI working with a user, "draw" the rich picture as a structured narrative or
inventory. In research-grounded mode, this is where literature, reports and data feed
in. The output of this step is shared understanding of the messy whole — not yet
variables.

## 3. Step 2 — Key variables (naming rules)

Distil ~10–14 variables (the guide says 10–12 to start; a couple more is fine). Rules:

- **Nouns**, not actions: "user fees", not "paying user fees".
- **Measurable or observable**, representing a quantity that changes over time. "State
  of mind" can't be measured; "staff motivation" can and does change.
- **Neutral**, not pre-loaded: "user fees" (not "high user fees"); "quality of care"
  (not "good/bad care").
- **Positive sense** where a direction exists: "staff motivation", not "staff
  demotivation" — keeps polarity reasoning clean. This is a default, not a rule:
  when the user's whole framing and the natural vicious-cycle story run on the
  negative pole ("CHW **attrition**", "**stock-outs**"), honour their framing rather
  than forcing an awkward inversion ("retention", "supply availability"). Fidelity to
  how the user sees the problem matters more than the convention; just stay
  consistent so polarities don't get muddled.
- **Perceived vs actual** when it matters: "perceptions of quality of care" can differ
  from "actual quality of care"; model both if the gap drives behaviour.
- Always **include the outcome of interest** as a variable.
- Prefer variables with real associations to others; collapse or drop orphans.

Define each variable in one line. A shared, explicit definition now prevents muddled
links later.

## 4. Step 3 — Interrelationship digraph (IRD)

The IRD forces you to consider *all* pairwise relationships before drawing loops, so
you surface the structure rather than re-draw your existing theory. Procedure:

1. Arrange the variables in a circle (conceptually).
2. Take them pairwise. For each pair, decide whether one **directly** influences the
   other. You need not find a link for every pair.
3. Draw an **influence arrow** from influencer to influenced.
4. Arrows go in **one direction** only. If two variables influence each other, draw
   the **stronger** direction (revisit later — a genuine mutual influence may become
   two arrows in the CLD).
5. The relationship must be **direct** — not routed through another listed variable.
6. Consider short-term, long-term and **unintended** effects; base calls on evidence
   or expert consensus where possible, and be aware of your own assumptions.

These arrows are the `edges` of the model. The IRD's value: it makes people think in
multiple directions rather than linearly, explores even controversial cause–effect
links, lets key issues emerge rather than being forced by the loudest voice, and
surfaces the assumptions behind disagreements — even where hard data is absent.

## 5. Step 4 — Drivers and outcomes

Count, for each variable, arrows **in** and **out**:
- more arrows **out** than in ⇒ behaves as a **driver** / root cause;
- more arrows **in** than out ⇒ behaves as an **outcome** / result.

`build_cld.py` computes this. Drivers with the most outgoing arrows are where
intervention leverage often begins; the outcome of interest is *often* arrow-heavy on
the incoming side. This ranking seeds Step 5.

**Outcome of interest vs. structural role — don't conflate them.** The
`outcome_of_interest` you set is a *focus/framing* choice (the thing the user cares
about). The driver/outcome split above is a *structural* read from arrow counts. They
usually coincide, but not always — especially when the outcome of interest is a
**rate or flow** variable (e.g. "attrition rate", "utilization") that sits *inside* the
feedback loops. Such a variable naturally has outgoing arrows and will read
structurally as a driver/hub, while the arrow-heaviest true sink is a downstream
*stock* or result (e.g. "primary care coverage"). This is not an error to fix: it is
faithful to the story — the rate is the pivot feeding the loops, and the stock is
where the damage lands. Name both in your write-up: keep the user's outcome of
interest as the focus, and point to the structural outcome as where the consequences
accumulate.

## 6. Step 5 — Surfacing the CLD (seed → build → prune)

Transforming the IRD into a CLD is iterative. There is no "final" CLD; aim for one
that tells a **clear story** without being overly complex or too simple.

**Seed.** Start small: the **outcome of interest** plus its main **drivers at the
reference level** — not the most distal drivers, but the ones at the level where the
user can act. A couple of drivers is enough; don't over-complicate the seed.

**Build out.** Working between the IRD and the seed:
- add the variables linked to the outcome and drivers;
- **add intermediate variables** that explain *how* one variable drives another when a
  direct link hides the mechanism (e.g. inserting "trust in the service" or "mothers'
  frustration" between resource adequacy and attendance);
- trace the loops associated with the outcome;
- **prune redundancy**: if A→B→C captures the mechanism, delete a direct A→C; drop
  smaller loops made redundant by larger encompassing ones;
- sometimes you must **add** arrows instead — where the IRD forced a single direction
  but the variables truly reinforce each other, add the reverse link.

**Delays.** Mark links carrying a **significant delay** (`"delay": true`). Delays are
often the source of the imbalances that accumulate in a system, so they matter for the
dynamics even when the polarity is unremarkable.

**Restraint.** Not every variable belongs. External elements that don't change, change
very slowly, or lie outside influence can be left out — including them "unnecessarily
complicates things". *Less is better*: show the feedback structure that produces the
observed behaviour, not every detail. Some of the most valuable loops reveal
connections the group hadn't noticed.

## 7. Step 6 — Polarity and feedback-loop typing

**Polarity of a link.** For each arrow, if variable A changes, does B move the **same**
direction (`+`) or the **opposite** (`−`)? "More staff remuneration → more staff
motivation" is `+`; "more user fees → less access" is `−`. (Some mappers use `s`/`o`
for same/opposite; `+`/`−` is preferred.) If you can't settle the sign, there are
probably **two mechanisms** bundled in one link — split them with an intermediate
variable, or the difference is a **delay**; either way, make it explicit.

**Not every link is in a loop.** You only classify **feedback loops** — closed chains
where the arrows all flow in a circular direction.

**Typing a loop (the shortcut).** Count the `−` links around the loop:
- **even** number of `−` (including zero) ⇒ **reinforcing (R)** — amplifies change; a
  **virtuous** cycle if it drives a desired variable up, **vicious** if down.
- **odd** number of `−` ⇒ **balancing (B)** — resists change, seeks a goal, produces
  stability or stalling.

`build_cld.py` enumerates the loops and applies this rule (and re-applies it live in
the HTML when you flip a polarity in edit mode). Always read each loop back as a
sentence; if the story matches perceived reality, the loop is "right enough".

**Mark how well each link is grounded (`status`).** As you set polarities, also record
each link's evidence status — `evidence`, `assumed`, or `contested`. This is not
bureaucracy: an AI-drawn map tends to render every relationship as an equally confident
arrow, which quietly manufactures consensus where the field would see live
disagreement. A link you inferred to complete a loop, or one where experts genuinely
dispute the direction, should be marked `contested` so it shows up dotted with a "?"
and lands in the report's list of things to resolve with stakeholders — rather than
passing as settled fact. Where a link's sign or existence is contested, that *is* the
finding to preserve, not smooth over.

Reinforcing loops left unchecked produce runaway growth or collapse; balancing loops
explain why a push produces no lasting change (classic policy resistance — e.g. more
quality of care raises utilization, which raises workload, which lowers motivation,
which lowers care, cancelling the gain until staffing is addressed).

## 8. Behaviour-over-time graphs (optional)

A behaviour-over-time graph (BOTG, a.k.a. reference mode) is a simple line of how one
variable has moved over a defined period. The x-axis is time with a clear start and
end; the y-axis names the variable and has a defined scale (numeric, or descriptive
low–high). BOTGs are useful in the rich-picture stage to capture dynamics and to
sanity-check that your loops could produce the observed pattern. Include them in the
report as narrative where the user has trend data.

## 9. Reviewing any CLD — the standard questions

When examining a finished (or someone else's) CLD, ask:
- What underlying issue was it built to understand?
- From whose reference level / perspective is it drawn?
- What information and process built it — how were mental models made explicit?
- What are the key variables and the outcome(s)?
- What are the main drivers — proximal and distal — and how do they link?
- Which feedback loops dominate, and how do they interact to produce the behaviour?
- Given the realistic scope of influence, what leverage is possible (see
  `leverage-points.md`)? What interventions, and what would they do to the system?
- Where might policy resistance appear, and how could it be mitigated?
- How were the boundaries set — whose voices are in, whose are left out, what's
  missing?
