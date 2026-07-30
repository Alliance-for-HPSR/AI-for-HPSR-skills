# Mapping method: from debate to grounded map

This file covers how to do the intellectual work well. The SKILL.md covers the
workflow; this covers the craft.

## Why grounding matters (and what RootCause didn't do)

The inspiration for this skill — RootCause's Argument Chess maps — is explicit
that its maps "were built with AI and are best understood as high-level thinking
tools rather than definitive analyses grounded in real-world data." That is a
legitimate design choice for a communications firm, but in evidence-adjacent
policy work a map that cannot show its receipts is a liability. The difference this skill
makes is that **every node is a claim someone actually makes, sourced to a
document where they make it** (or to evidence bearing on it). The map remains an
interpretive artefact — the decomposition, the edges, and the personas are
judgement calls — but the arguments themselves are real, findable, and checkable.

Be honest about which layer is which: sources ground the *nodes*; the *structure*
is analysis. Say so in the methods note.

## Decomposing a debate into nodes

**What makes a good node.** One argument = one claim that could be advanced in a
meeting. Not a topic ("equity concerns"), not a fact ("40% of facilities lack
connectivity"), but a claim with direction: "Deploying AI triage before basic
connectivity gaps are closed will widen urban–rural inequity." Facts are
sources or summary content; topics are clusters of nodes.

**Granularity.** 15–30 nodes for a full debate map; 8–15 for a focused sub-question.
Below 8 the map is a list wearing a costume; above ~35 it becomes unreadable and
arguments start duplicating. If research surfaces 50 candidate arguments, merge
near-duplicates and keep the strongest formulation of each (note variant framings
in the summary).

**Steelman everything.** Write each argument as its strongest proponents would,
in their register — including arguments the user (or you) find unpersuasive.
A map where one side's nodes read like caricatures is propaganda with extra
steps. The test: could a person who holds this view read the node and say "yes,
that's my argument"?

**Stances.** `pro` = supports the action/change in the framing question; `con` =
resists it. `bridge` is reserved for arguments that draw genuine support from
both camps — shared ground, not mushy compromise. "We should pilot before
scaling" is a bridge only if both sides actually invoke it; check the sources.
Expect bridges to be scarce (2–5 in a typical map). If you find none, say so
rather than manufacturing one — an honest map with no bridges is itself a
finding about the debate.

**Guard against false symmetry.** A node map is a symmetry machine: it renders
every position as an equal-size node, which quietly implies the sides are
equally evidenced, equally held, and equally legitimate. Often they are not.
Three disciplines keep the map honest:
- **Never pad to balance.** Do not invent weak nodes to make a lopsided debate
  look even. If one side genuinely has fewer or thinner arguments, that
  asymmetry *is* a finding — surface it, don't bury it under manufactured
  parity. (The parent report calls the opposite failure "manufactured
  consensus"; this is its balance-faking cousin.)
- **Let the `evidence` grade carry the difference.** When one camp rests on
  `strong`/`moderate` empirical claims and the other on `values`/`emerging`
  ones, that is real and important. Grade honestly and make the *structure
  summary say it in words* — the equal node sizes won't.
- **Watch for one actor wearing many hats.** A "side" that looks broad may be a
  single well-resourced interest (e.g. an industry association) restated through
  proxies, front groups and commissioned op-eds. Reflect that in `holders`
  ("industry association and affiliated outlets") rather than letting five
  near-identical nodes imply five independent constituencies.

Whenever the two camps are lopsided in count or evidence profile,
**set `balance_note`** — one or two sentences naming the asymmetry plainly (it
shows in the map's defensibility panel and the Word companion). `verify_map.py`
flags lopsided maps that lack one. The map shows *structure*; the balance note
and evidence grades stop that structure from being read as equivalence.

**Framing sensitivity.** Stances are relative to the framing question, so
reframing restructures the map — it does not just relabel it. A "maintain vs
roll back" map and an "increase?" map built from the same sources will differ:
arguments switch sides, contested evidence splits into a node per
interpretation (the same study can be one camp's "it failed" and the other's
"the dose was too weak"), and bridge nodes gain or lose load. This is a
feature: offering the user two framings of a live debate is often more
illuminating than one. But it is also why the framing must be confirmed at the
scope gate and stated verbatim on the map.

**The evidence field.** HPSR debates mix empirical claims with values claims,
and mislabelling one as the other is a classic rhetorical move the map should
expose, not repeat:
- `strong` / `moderate` / `emerging` — empirical claim, graded by the evidence found
- `contested` — empirical claim where credible sources genuinely conflict
- `values` — normative claim (equity, autonomy, sovereignty); evidence can inform
  but not settle it

## Sourcing rules

Every node carries 1–3 sources. In order of preference:
1. A document where an identifiable actor **makes this argument** (position paper,
   editorial, consultation response, parliamentary testimony, WHO/agency report)
2. A study or review providing **evidence bearing on** the claim (Europe PMC is
   free and has open full text; use the REST API:
   `https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=...&format=json`)
3. Quality journalism documenting that the argument is being made and by whom

Rules of the road:
- Never fabricate a source, and never cite a source you haven't fetched or seen
  in search results this session. A node you cannot source gets flagged to the
  user, not padded with a plausible-looking citation.
- `holders` should name real actor types, and real actors where the sources
  support it ("WHO's 2021 guidance; several LMIC health ministries in WHA
  discussions"), not vague "some critics".
- Prefer sources from the debate's own geography. A map about an African health
  policy debate sourced entirely to US/UK think tanks misrepresents who is
  arguing.
- Free source stack: web search, Europe PMC, WHO/IRIS and other agency
  repositories, country-filtered news via GDELT, Bluesky's public API,
  government consultation pages. For the full media/social layer — country
  media first, which social platforms are actually open, and the honest story
  on TikTok/Reels — see `media-sources.md`. Never scrape platforms; declare
  each layer's coverage and skew in the methods note.

## Edges

- `supports`: A strengthens B (evidence for, premise of, reinforces)
- `counters`: A is a rebuttal or undercutting of B. Draw the edge to the
  *specific* node it attacks, not vaguely at the other camp.
- `bridges`: connects a bridge node to nodes in both camps it resonates with —
  this is what makes bridges visually load-bearing.

Aim for 1–2.5 edges per node. Every node needs at least one edge (the validator
warns on orphans). Resist the temptation to connect everything: an edge should
represent a relationship someone would actually articulate. Use the optional
`note` field on an edge when the relationship isn't obvious from the two titles.

## Personas

Personas answer: *whose map is this?* Selecting one resizes nodes by salience —
what this actor cares about, is persuaded by, or must answer to. 6–10 per map.

- Build personas from the debate's actual stakeholder landscape, not a generic
  civics list. `references/personas-hpsr.md` has the HPSR starter library —
  adapt, rename, and cut to fit; never paste it in wholesale.
- Weights are 0–1 per node: 0.9–1.0 = central to how this persona engages the
  debate; ~0.5 = aware, secondary; 0.1–0.2 = barely registers. Unweighted nodes
  default to 0.45, so only assign weights where you mean them.
- Weight by *salience*, not agreement — a minister of finance weights a
  cost-escalation argument highly whether or not they buy it. This is what makes
  persona views useful for preparing briefings: they show what you must have an
  answer to.
- Give each persona a one-sentence description that says what they optimise for,
  and keep it respectful — real people of every persona type may see this map.

## Quality bar before shipping

Walk the map once as a skeptical reader from each camp:
- Does each side's strongest argument appear, in its strongest form?
- Is any node unsourced, or sourced to something that doesn't actually contain
  the argument? (Spot-check the load-bearing ones by re-opening the source.)
- Do the bridge nodes really draw from both sides, per the sources?
- Would the two toggles + persona view each tell a coherent story?
- Is the methods note honest about search scope, date, and what's interpretive?
