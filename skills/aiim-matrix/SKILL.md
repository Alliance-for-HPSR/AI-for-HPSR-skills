---
name: aiim-matrix
description: Build an Alignment, Interest and Influence Matrix (AIIM) — the ODI RAPID stakeholder mapping tool — for a policy objective, producing an interactive editable webpage and a Word report. Use this whenever the user wants to map, scope or analyse stakeholders, policy actors, allies and opponents around a policy issue, reform, intervention or advocacy goal — phrases like "stakeholder mapping", "stakeholder analysis", "power mapping", "influence mapping", "who do we need to convince", "where do the key players stand", "political economy of actors", or any mention of AIIM. Trigger even if they only give a topic and a place with no background — the skill scopes the actors itself through web research. Not for org charts or internal project RACI matrices.
---

# AIIM matrix constructor

Build an evidence-based Alignment, Interest and Influence Matrix following Mendizabal's
RAPID/ODI methodology. Read `references/aiim-methodology.md` before starting the analysis —
it is short and the whole exercise is only as good as its fidelity to the method. Two
deliverables by default: an interactive, editable HTML matrix (from
`assets/aiim-template.html`) and a Word report.

## Step 0 — Pin down the policy objective

Alignment and interest mean nothing in the abstract; they are always relative to a specific
policy objective. Before listing a single actor, write a one-sentence objective ("Adopt a
sugar-sweetened beverage tax of at least 20% in the Philippines by 2027"), not a theme
("nutrition policy"). If the user gave only a broad topic, sharpen it into the most
plausible concrete objective, state that interpretation prominently, and carry on — or ask,
if the user is clearly present and the ambiguity is real. Also establish **whose matrix this
is**: the perspective shapes the strategy sections, and access (the green circles) depends
entirely on which real organisation is doing the influencing. Establish the perspective with
the user (it is part of the seed question in Step 1); if you must proceed unattended, you
may infer a perspective for the *strategy* framing — stating the inference prominently — but
never for the access layer, which without user input stays blank (see Step 3).

## Step 1 — Gather evidence

**Before searching, ask what the user already knows.** If the user is present (interactive
session), ask once — via AskUserQuestion if available, otherwise in plain text — whether they
have anything to seed the analysis: background documents or links, actors they already know
matter, stances they've heard first-hand, prior stakeholder analyses, and any sources to
prioritise or avoid. In the same exchange, establish **whose matrix this is and who they can
actually reach**: which real organisation (or team) is doing the influencing, and which
actors it has genuine working relationships with — funding, partnership, an ongoing joint
programme, people who take their calls. This feeds the access layer (Step 3) and cannot be
researched; only the user knows it. In the same exchange, offer the **verification depth**
choice: **standard** (deterministic checks + citation audit of load-bearing actors —
the default) or **audit-grade** (everything, including a full citation audit and the
adversarial pass — for matrices that will travel with a report or be defended in front of
sceptics). Flag the cost honestly: the model-driven tiers roughly double the run's token
cost. Unattended runs default to standard. People who commission an AIIM usually carry exactly the insider
knowledge that public sources miss, and it's cheaper to collect it up front than to have
them correct the matrix afterwards. Record anything supplied this way as evidence with
`"label": "User-provided: …"` and no URL — it counts like an interview in the methodology
(corroborate when possible). If the session is unattended, or the user says "just go", skip
the question and proceed in the mode below.

Two modes, depending on what you were given:

- **Background provided** (documents, notes, a brain-dump): mine it for actors and
  behavioural evidence first, then fill gaps with targeted web searches.
- **Topic only**: do live web research. This is the default expectation — the skill's value
  is that positions are defensible, not guessed.

**If an argument map exists for this topic** (output of the argument-map skill, or any
document mapping who-argues-what), treat it as prime seed evidence: its "who advances it"
attributions are behavioural evidence for both axes — advancing an argument at all is
interest; which side of the debate it lands on informs alignment. Carry the map's sources
through into the actor's evidence list rather than citing the map itself. Use the same
actor names the map uses (and vice versa when the map comes second), so downstream skills
that join the two files on actor name — e.g. message-strategy — get clean matches.

Aim for roughly 10–18 actors spanning the relevant categories (government ministries and
agencies, legislators, donors/funders, multilaterals, civil society and NGOs, professional
associations, private sector and industry, academia/think tanks, media, subnational actors —
whichever apply). Prefer specific named organisations over generic classes.

**Guard against elite skew — the predictable failure of this tool.** Web research over
English-language policy documents systematically over-represents policy elites: ministries,
donors, industry and national NGOs get well-documented dots while the people the objective
actually acts on stay invisible. AIIM is exactly a list of "who matters", so this bias is
both the most likely and the most damaging way the matrix goes wrong. Actively include the
**community and implementer side** — affected populations and their representative groups,
frontline and district-level workers, patient/consumer associations, informal-sector and
subnational actors, unions — even when they are harder to evidence. Two honesty rules
follow: an actor who genuinely belongs but can't yet be evidenced goes to the parking lot
(not dropped), and the outputs must *state the skew* — which categories are well-evidenced
versus thin, and that thinness usually reflects what is documented online, not who matters.
Low online visibility is itself a finding: an actor central to the objective but nearly
absent from the record is a signal to recommend primary engagement, not a reason to omit
them. (The verifier's category-coverage check and the audit-grade missing-voices critic
both test this, but it starts here, in who you look for.)

**Choosing the level of actor** — the perennial AIIM question. Plot at the level of the unit
that actually decides or acts on this objective (often a ministry directorate or agency, not
"the government"). Disaggregate a body into departments, units or named individuals only
when all three hold: (1) there is evidence the parts behave differently *on this objective*
(not just that they differ in general); (2) the parts can be engaged separately — their own
leadership, budget or public voice; and (3) the split would change the strategy. If you
suspect internal division but can only evidence one position, keep the parent actor and
record the tension in its positionality note rather than inventing a second dot. And if
almost every actor seems to need splitting, that is the tool signalling the policy objective
is still too broad — narrow the objective, not the actors.

For each actor, search for evidence of **current behaviour**: public statements, policy
documents, strategies, budget or funding commitments, legislative votes, event participation,
op-eds, press coverage, position papers. Capture 1–3 source URLs per actor.

**Run a media and social sweep for the key actors**, not just a documents search. Interest
is behavioural — "are they publicly speaking about this? going to events on it?" — and that
shows up in recent news coverage, op-eds, press releases, conference appearances, and the
actor's own social accounts (X/Twitter, LinkedIn, Facebook — whichever platforms carry the
country's policy conversation) long before it shows up in policy documents. Use targeted
queries (actor + issue + recent year; `site:x.com` / `site:linkedin.com` variants; the
actor's newsroom/press page). Treat a statement from an actor's *official* account as the
actor's own words — top of the source hierarchy — but check the account is really theirs;
tag such evidence `"label": "Official social/X post: …"`. Social platforms index patchily
through web search, so treat this sweep as best-effort: log the queries in the research log
even when they return nothing, since "no public voice found" is itself evidence of low
interest. One caution: the landscape you are sampling is itself AI- and
algorithm-mediated — the *apparent* weight of a stakeholder's voice online can be amplified,
astroturfed or simply better-optimised, so read volume as a weak signal of interest, not a
measure of it, and don't let a loud feed outrank a documented budget commitment or a quiet
but decisive actor. Rules that keep
the output honest:

- Only link URLs you actually visited or that came from search results — never construct or
  guess a URL. A matrix with fabricated sources is worse than one with none.
- Prefer sources in this order: (1) the actor's own words — official statements, policy
  documents, strategies, budgets, parliamentary records; (2) peer-reviewed and institutional
  analyses (WHO, ODI, journals); (3) reputable press — best for the politics, recency and
  conflict that official documents omit. A position resting *only* on press coverage cannot
  be `confidence: high`; note it in the positionality (e.g. "press reports suggest…").
- Note the *reason* for every position (the "positionality") — one or two sentences tying the
  placement to the evidence.
- An actor you believe matters but cannot evidence goes in the **parking lot**
  (`"parked": true`), not off the map and not guessed onto it. The methodology is explicit
  about this.
- Mark evidence `confidence` honestly: high (direct recent statements), medium (indirect or
  dated), low (inference from mandate/analogous behaviour).

**Keep a research log as you go.** Accountability is part of the deliverable: a reader must
be able to see how the matrix was made, not just the result. Maintain `research-log.csv`
(saved alongside `data.json`) with one row per source *consulted* — including sources you
read and discarded — with columns: `source` (title), `type` (official / institutional /
academic / press / user-provided), `url`, `date_accessed`, `key_finding` (one sentence —
what this source actually says that matters here), `actors_informed` (names), `used`
(yes / discarded — and if discarded, why: outdated, off-topic, unreliable). Also log the
search queries you ran as rows with `type: "search"`. Write rows as you research, not
reconstructed at the end — a reconstructed log quietly drops the dead ends, and the dead
ends are part of the audit trail.

## Step 2 — Score alignment and interest

Score each actor 0–100 on both axes, relative to the objective and to each other:

- **Alignment**: do they agree with the approach and its assumptions? 85+ = vocal champion;
  ~50 = ambivalent or internally split; 15 = actively opposes or pursues a rival approach.
- **Interest**: how much of a priority is this issue for them — engagement, not approval.
  Are they spending time, money and voice on it *at all*, for or against? Opposition is
  high interest. Low interest = it's simply not on their agenda. This is the most commonly
  misread axis (people assume interest means support), which is why the outputs must define
  it explicitly — the template and report structure below both do.

Common failure mode: timidly clustering everyone between 40 and 70. Real policy spaces have
champions, opponents and bystanders — use the full range, and position actors relative to
one another. Nudge coordinates a few points apart so labels don't overlap.

## Step 3 — Influence, access, actions, pathways

- Mark the **most influential** actors on the policy process (`"influential": true`, drawn
  as a red circle). Be selective — typically 3–6. Influence is about the policy process, not
  size or fame.
- Mark actors the commissioning organisation has a **direct relationship** with
  (`"accessible": true`, green circle) — its boundary partners. **This layer is
  categorically different from the others.** Alignment and interest are researchable claims
  about the actors' public behaviour; access is a claim about the *user's own
  relationships*, which is self-knowledge — in the workshop version of AIIM the team in the
  room simply knows its boundary partners, and no web search substitutes for that. So:
  green circles come only from what the user told you (the seed question), or from the rare
  case that is true by definition (the commissioning organisation itself, or its own
  country office/branch, appearing as an actor). If the user hasn't supplied relationships
  — unattended run, or they skipped the question — set no `accessible` flags, and state in
  both outputs that the access layer is deliberately blank pending the team's own
  knowledge (the page's edit panel has an accessibility checkbox per actor, so filling it
  in takes minutes). An assumed green circle is worse than a missing one: it fabricates
  the exact information the tool exists to elicit, and the "focus on influential AND
  accessible" strategy readout inherits the fabrication.
- Give every plotted actor a one-line **suggested approach**, reasoned from its quadrant
  (low interest → inform and raise salience; high-high → build alliance; high interest, low
  alignment → challenge, lobby, negotiate, neutralise; middle → use pilots and evaluations
  to shift minds) but tailored to the actor, and noting indirect routes (an accessible actor
  who can reach an inaccessible influential one).
- For the 3–6 **priority targets**, add a `pathway`: either a desired destination
  (`"to": {"interest": …, "alignment": …}` with a `note` describing the specific behaviour
  change) or `"hold": true` with a note for monitor-only stances.

## Step 4 — Build the interactive page

1. Assemble the data object:

```json
{
  "title": "SSB tax adoption — Philippines",
  "objective": "One concrete sentence.",
  "place": "Philippines", "date": "July 2026",
  "perspective": "Whose matrix this is (org name)",
  "types": ["Government", "Legislature", "Civil society", "Industry", "Donor", "Academia", "Media"],
  "actors": [{
    "id": "doh", "name": "Department of Health", "short": "DOH",
    "type": "Government", "side": "elite", "interest": 85, "alignment": 88,
    "influential": true, "accessible": true, "parked": false,
    "confidence": "high",
    "positionality": "Why it sits here, tied to the evidence.",
    "action": "Suggested approach.",
    "evidence": [{"label": "2025 policy statement (DOH)", "url": "https://…", "stype": "official"}],
    "pathway": {"to": {"interest": 90, "alignment": 92}, "note": "Specific behaviour change expected."}
  }]
}
```

Keep `types` to at most 8 (the palette has 8 slots — fold rarities into "Other"). Tag every
evidence item's `stype` (official / institutional / academic / press / social /
user-provided) — the verifier computes evidence-grade balance from these tags. Tag each
actor's `side`: `elite` (ministries, agencies, legislators, donors, multilaterals,
industry, national NGOs, academia) or `frontline` (affected populations and their
representative groups, implementers, frontline/district/subnational actors, patient and
consumer associations, unions, informal-sector) — this is what the verifier's elite-skew
check counts.

2. Copy `assets/aiim-template.html`, then replace the placeholder `__AIIM_DATA__` with the
   JSON (escape any `</` inside strings as `<\/`) and `__AIIM_TITLE__` in the `<title>` with
   the title. Do the substitution with Python or `sed` on the copy — don't retype the
   template.
3. Sanity-check: the JSON parses (`python3 -c "import json; json.load(open(...))"` on the
   data you injected), and no `__AIIM_` placeholder remains in the file
   (`grep -c __AIIM_ out.html` should be 0).
4. **Run the deterministic verifier** before building the outputs:
   `python3 scripts/verify_data.py data.json research-log.csv`. It link-checks every cited
   URL (a 403/406 from a bot-blocking domain is acceptable *only if* the URL was copied
   verbatim from a search result or fetch this session — never retyped from memory, which
   is how URLs get silently mangled; a 404 means re-find or drop and downgrade), and runs
   the schema, balance, log and consistency checks described in Step 6. Fix every FAIL and
   either fix or consciously accept every WARN before continuing; record outcomes in the
   research log.

The page gives users hover cards (positionality, approach, evidence links), click-to-edit,
drag-to-reposition, add/delete actors, pathway and ring toggles, and export buttons (JSON,
PNG, and a "Save updated page" that downloads the file with edits baked in) — you don't need
to build any of that, only supply good data.

## Step 5 — Build the Word report

Read the docx skill's SKILL.md and follow it. First render the static matrix image:

```bash
python3 scripts/render_matrix.py data.json matrix.png --pathways
```

Report structure (adapt headings to context):

1. **Objective and context** — the policy objective, whose perspective, method note (AIIM,
   Mendizabal/ODI RAPID; desk-based; date of evidence). Define both axes in one plain
   sentence each, in particular that **interest measures engagement/priority, not
   support** — an active opponent is high interest, low alignment.
2. **The matrix** — the PNG, with the red/green circle and dashed-arrow key.
3. **Stakeholder analysis** — a table: actor · type · position (quadrant + scores) ·
   influential/accessible flags · positionality · evidence (as real hyperlinks) ·
   verification verdict (from the Step 6 citation audit, where it ran).
4. **What to do** — strategy by quadrant, then the priority targets with their pathways of
   change and proposed influencing actions.
5. **Parking lot** — under-evidenced actors and what you'd need to find out.
6. **Caveats and next step** — a desk AIIM is a *starting point*: positions are hypotheses
   drawn from public behaviour at a point in time, and the methodology expects them to be
   challenged and corroborated, ideally in a workshop with people who know the actors. Say
   this plainly; recommend validating and re-scoring with the team, and revisiting the
   matrix over time to track movement against the pathways (the follow-up AIIM).
7. **Annex: research log** — the accountability layer. A table built from
   `research-log.csv`: source · type · link (real hyperlink) · date accessed · key finding ·
   actors informed · used/discarded. Include the search queries run (a short list is fine)
   and note any link-check results that affected confidence. This lets a reader audit how
   the matrix was made — which sources drove which placements, and what was looked at and
   set aside — rather than taking the dots on trust. Deliver `research-log.csv` alongside
   the report as a machine-readable copy.
8. **Defensibility note** — a short closing section (½–1 page) answering, in the reader's
   own governance language, the seven questions from the *AI for HPSR* defensibility test.
   Keep it concrete to *this* matrix, not boilerplate:
   - **Purpose** — what decision the matrix is meant to inform, and why a desk AIIM was the
     useful tool.
   - **Authority** — whose perspective it takes; note that the access (green-circle) layer
     is user-supplied or blank, never inferred (see Step 3).
   - **Framing** — who set the objective, the axes and the actor list; state that framing
     authority rests with the user/team, and record any material framing choices (scope,
     languages searched, what was excluded).
   - **Evidence** — how positions are traced to sources, the source hierarchy used, and the
     evidence-grade and elite-skew balance (from Tier 1) — including which actor categories
     are thin and why.
   - **Interpretation** — that scores and positionality are the model's reading of public
     behaviour, offered for the team's contextual judgement, not political fact.
   - **Oversight** — which verification tiers ran (Step 6) and what they changed.
   - **Accountability** — that the matrix is a hypothesis for a named team to validate,
     own and stand behind; it does not itself confer legitimacy on any placement.
   This section is what lets the matrix travel with a report and survive a sceptical reader.

## Step 6 — Verify (the ladder)

Verification is where the matrix's honesty claims become real or stay decorative. Three
tiers, from cheapest to deepest; the depth was chosen at the scope gate (Step 1).

**Tier 1 — Deterministic (every run).** `scripts/verify_data.py data.json research-log.csv`
computes, rather than vibes: link integrity (every URL status-coded); balance metrics —
axis spread (the timid-clustering detector), opponents present, influential-set size,
evidence-grade distribution per quadrant (if one quadrant is all official sources and
another all press, that is either the debate's real shape or the matrix's bias — either
way it gets surfaced), press-only positions capped below high confidence; the **elite-skew
check** (are there any `frontline` actors at all, and how does their count and evidence
grade compare to `elite` actors — a matrix with zero community/implementer side is flagged,
per the report's visibility-bias warning); research-log completeness (searches logged, dead
ends present, every cited URL appears in the log); and consistency of computable claims
(counts, every plotted actor evidenced, parked actors carry reasons). It writes `verification-report.json`. Also run the **render check**: load
the built page headlessly at a desktop viewport (~1400px) and a phone viewport (~390px) —
zero JS errors, dots render, tooltip opens; screenshot both and *look* at them for label
collisions. If no headless browser is available, note that the render check was skipped.

**Tier 2 — Citation audit (standard: load-bearing actors; audit-grade: all plotted).**
The builder checking its own citations is grading its own homework. Spawn fresh-context
subagents (the Task/Agent tool) — one per actor or small batch — that receive ONLY the
actor's name, its positionality, its quadrant (in words, e.g. "opponent: low alignment,
high interest"), and its evidence list, with no access to the rest of the matrix or its
purpose. Each answers, per source: does this document actually support this positionality
and this placement direction, and is the attribution to this actor correct? Verdict:
supported / partial / unsupported / unreachable. Add a **contextual-drift** check to the
same pass: does the positionality's *wording* make the actor sound more coherent,
strategic or intentional than the source warrants — a negotiated compromise written up as
a "strategy", a contested internal position rendered as a settled one? This drift survives
ordinary fact-checking because nothing is factually wrong; it is caught only by comparing
wording against source for meaning. Flag drift as `partial` and soften the positionality. Load-bearing = influential actors,
opponents, and pathway targets. Verdicts ship visibly — a verification column in the
report's stakeholder table and rows in the research log — and they have consequences:
`unsupported` evidence is removed (re-research or park the actor), `partial` downgrades
confidence. If no subagent tool is available, do the audit pass yourself in a separate,
later pass with the same blind per-actor framing, and say in the report that the audit
was not independent.

**Tier 3 — Adversarial (audit-grade only).** Two checks that audits can't do:

- **Actor's-eye steelman**: for each load-bearing actor, a fresh subagent role-plays its
  communications director, given the actor's public record (its evidence list) and the
  matrix's claim about it: "Is this where you would say you stand on this objective? Is
  the positionality your actual position at full strength, or a caricature? What would
  you correct?" Placements that the actor's own advocate rejects get re-examined.
- **Missing-voices critic**: a fresh subagent searches specifically for actors NOT on the
  matrix — categories with no dot (unions? subnational? faith networks? consumer voices?),
  actors visible in the sources but never plotted, and the quiet beneficiaries/losers of
  the objective. It reports gaps; the builder answers each one (add, park, or justify
  absence) in the research log. This is stronger than the parking lot alone, which only
  holds actors the builder already thought of.

Report the verification outcome in the Word report's method note: which tiers ran, verdict
counts, what changed as a result (placements moved, evidence dropped, actors added). A
verification section that changed nothing should say so — that is itself information.

## Quality bar

Before delivering, check: objective stated up front and concrete; every plotted actor has a
positionality and (in research mode) at least one real, visited source; the Step 6 tiers
appropriate to the chosen depth all ran, `verification-report.json` has zero FAILs, and
the report's method note says what verification ran and what it changed; the research log
exists, was written during research (includes searches and
discarded sources), and appears as the report annex; opponents present (an all-allies
matrix usually means interest was confused with alignment); full use of both axes;
influential set small; parked actors listed rather than dropped; caveats included. Deliver
the page, the report and `research-log.csv`, and briefly tell the user the matrix is
editable — they can drag actors and save an updated copy from the page itself.
