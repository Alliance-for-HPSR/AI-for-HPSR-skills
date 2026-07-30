# Verification ladder

Verification depth is chosen at the scope gate (Stage 0) and declared in the
methods note. The principle throughout: **the context that built the map must
not be the only judge of it.** Deterministic checks don't care what you hoped
the map would say, and fresh-context subagents can't rationalize a stretch they
never made.

| Level | Name | What runs | When to choose |
|-------|------|-----------|----------------|
| L1 | Structural | build_map.py validation + verify_map.py + render check | Quick exploratory maps, internal thinking tools |
| L2 | Standard *(default)* | L1 + citation audit of load-bearing nodes | Anything shared beyond the user |
| L3 | Audit-grade | L2 extended to every node-source pair + steelman review + missing-voices critic | Maps that travel with a publication or into a contested room |

Roughly, L2 adds ~30–50% to a map's cost and L3 about doubles it — say so at
the gate so the choice is informed.

## Level 1 — structural (always runs)

```
python scripts/verify_map.py data.json --links --render <map>.html --out verification.json
```

Covers: link integrity (every cited URL fetched; dead ≠ unreachable-from-
shared-IP — the report distinguishes), balance indicators (evidence-grade mix
per camp, sources shared across camps, single-source nodes, whether each
camp's most-connected argument is actually engaged by the other side), and the
computed structure facts. **Cross-check the structure_summary against those
facts** — "the win-win claim is the most attacked node" must match the actual
incoming-counters count, or one of them is wrong. Render check runs both
desktop and phone viewports and fails on page errors.

A lopsided balance metric is not automatically a defect — a debate can really
be one camp's evidence against the other's values. The rule is: look at it,
decide, and if it stays lopsided, say so in the methods note.

## Level 2 — citation audit of load-bearing nodes

Load-bearing = all bridge nodes, all nodes graded `strong`, any node likely to
be quoted, and any node whose removal would change the structure summary.

For each, spawn a **fresh-context subagent** (Agent tool where available) that
receives ONLY the claim and its sources — not the map, not the framing
question, not why the node matters:

> Fetch each source below and answer strictly from what it contains.
> Claim: "<node title>: <node summary>"
> Attributed to: "<holders>"
> Sources: <label + URL list>
> For each source return JSON: {"verdict": "supported" | "partial" |
> "unsupported" | "unreachable", "drift": true | false, "note": "<one
> sentence>"}.
> - "partial" = the source bears on the claim but does not contain this
>   argument or attribution.
> - **"drift" = the node makes the claim sound more targeted, causal,
>   coherent or settled than the source actually supports** — even if no fact
>   is fabricated (a negotiated compromise written as a "strategy", a
>   contested pilot as "evidence of scale-up", a mixed finding as a clear
>   one). Judge meaning, not just presence of the fact. Set drift=true
>   whenever the node overstates, and say how in the note.
> Do not give the benefit of the doubt: if you cannot find it in the fetched
> text, it is not supported.

Checking *meaning, not only accuracy* is the point — contextual drift is the
failure that survives ordinary fact-checking, and steelman summaries are
exactly where it creeps in.

Batch several nodes per subagent (they're independent), run them in parallel.
Then act on verdicts: `unsupported` → fix the node or the citation, never
ship as-is; `partial` → soften the claim or add a better source; `drift=true`
→ rewrite the node summary down to what the source actually says; `unreachable`
→ retry from a different route once, then mark it. Write each verdict into the
data as `"verified": "<verdict>"` on the source object (and note any drift fix
in the search log) — the viewer displays it (✓ / △ / ✗ / ?) in the node panel
and sources table, and the audit becomes part of the artefact rather than a
private exercise.

### Manufactured-bridge check (run at L2 whenever a bridge is a headline finding; always at L3)

Bridges are the skill's most seductive and most falsifiable output — a model
under pressure to find common ground will invent it. Two layers guard against
this. First, `verify_map.py` flags any bridge node whose edges don't reach
*both* camps (structural smell test — a "bridge" to one side isn't bridging).
Second, for each surviving bridge, spawn a fresh-context subagent that receives
the bridge claim and its sources and must answer:

> This argument is claimed as common ground that BOTH sides of the debate
> invoke: "<bridge title>: <summary>". Attributed to: "<holders>". Sources:
> <list>. From the sources alone, do proponents AND opponents each actually
> advance or accept this — or is it common ground only one side offers (or
> that the analyst inferred)? Return {"verdict": "genuinely-shared" |
> "one-sided" | "analyst-inferred", "note": "<who really holds it, per the
> sources>"}.

`one-sided` or `analyst-inferred` → demote the node from bridge to the stance
that actually holds it, or keep it but relabel the summary as a *proposed*
bridge no one has yet taken up (and say so). A map's bridges must be real, or
the skill is manufacturing the consensus the parent report warns against.

## Level 3 — audit-grade

Extend the citation audit to **every node-source pair**, then add two
adversarial passes:

**Steelman review.** One fresh subagent per camp, prompted as that camp's
sharpest advocate: "You are <the camp's leading real actor type>. Here are the
arguments the map attributes to your side. For each: is this your argument at
full strength, or a caricature? What would you say that is missing?" Fold real
findings back into node summaries; a map that fails its steelman review is
propaganda with extra steps.

**Missing-voices critic.** A fresh subagent that receives the framing question
and the list of node titles/holders — and is instructed to search for what is
NOT there: actors, arguments, geographies and languages absent from the map.
Its findings become either new nodes (with sources, via the normal pipeline)
or declared gaps in the methods note. Assume it will find something; a critic
that finds nothing has usually been prompted too gently.

At L3, ship the full verification report (`verification.json` + a short
narrative of verdict counts, steelman changes and declared gaps) as an annex
alongside the map, and summarize it in the Word companion's method section.

## Declare it

Whatever level ran, the methods note states it: level, how many node-source
pairs were audited, verdict counts, and what was changed as a result. An
unverified map must say it is unverified — that is also a verification
outcome.
