#!/usr/bin/env python3
"""
build_cld.py — Turn a causal-loop model (JSON) into deliverables.

Given a model file describing variables and polarized causal links, this script
computes the parts of a causal loop diagram that are error-prone to do by hand —
driver/outcome ranking (by arrow counts) and feedback-loop detection with
reinforcing/balancing classification — and emits:

  <name>.html            self-contained interactive diagram (drag, highlight
                         loops, flip polarities live, re-classify, export)
  <name>_report.md       structured written report following the 6-step method
  <name>_analysis.json   the computed drivers/outcomes and loops
  <name>.mmd             Mermaid source (reliable, editable)
  <name>.dot             Graphviz DOT source (reliable, editable)
  <name>.mdl             best-effort Vensim source (experimental)

The reinforcing/balancing rule follows the Columbia/Alliance guide: a loop is
REINFORCING when it contains an even number of negative (-) links, and BALANCING
when it contains an odd number. That parity test is exactly the kind of thing a
person miscounts on a busy diagram, which is why it lives in code here.

Usage:
    python build_cld.py MODEL.json [--outdir DIR] [--name NAME]
    python build_cld.py MODEL.json --formats html,report,mermaid,dot,vensim

Model schema (see model.schema.json for the annotated version):
{
  "issue": "the question driving the CLD",
  "reference_level": "national policy | district | facility | community | ...",
  "boundary": "what is in/out of scope and whose voices are included/excluded",
  "mode": "elicited | research-grounded",
  "outcome_of_interest": "<variable id>",
  "variables": [
    {"id": "user_fees", "label": "user fees",
     "definition": "out-of-pocket charge levied at point of care",
     "note": "optional — e.g. distinguishes perceived vs actual"}
  ],
  "edges": [
    {"from": "user_fees", "to": "access_to_care", "polarity": "-",
     "rationale": "higher fees deter care-seeking",
     "delay": false, "source": "optional citation for research-grounded mode"}
  ]
}
"""

import argparse
import html
import json
import os
import sys
from collections import defaultdict


# --------------------------------------------------------------------------- #
# Model loading / validation
# --------------------------------------------------------------------------- #

def load_model(path):
    with open(path, "r", encoding="utf-8") as fh:
        model = json.load(fh)

    variables = model.get("variables", [])
    edges = model.get("edges", [])

    ids = [v["id"] for v in variables]
    id_set = set(ids)
    if len(ids) != len(id_set):
        dupes = {i for i in ids if ids.count(i) > 1}
        raise ValueError(f"Duplicate variable ids: {sorted(dupes)}")

    problems = []
    for e in edges:
        for end in ("from", "to"):
            if e.get(end) not in id_set:
                problems.append(f"edge {e.get('from')}->{e.get('to')} references unknown id {e.get(end)!r}")
        pol = e.get("polarity", "+")
        if pol not in ("+", "-"):
            problems.append(f"edge {e.get('from')}->{e.get('to')} has bad polarity {pol!r} (use '+' or '-')")
        st = e.get("status")
        if st is not None and st not in ("evidence", "assumed", "contested"):
            problems.append(f"edge {e.get('from')}->{e.get('to')} has bad status {st!r} "
                            "(use 'evidence', 'assumed' or 'contested')")
    if problems:
        raise ValueError("Model problems:\n  " + "\n  ".join(problems))

    oi = model.get("outcome_of_interest")
    if oi and oi not in id_set:
        raise ValueError(f"outcome_of_interest {oi!r} is not a declared variable id")

    return model


# --------------------------------------------------------------------------- #
# Analysis: drivers / outcomes and feedback loops
# --------------------------------------------------------------------------- #

def degree_table(variables, edges):
    outd = defaultdict(int)
    ind = defaultdict(int)
    for e in edges:
        outd[e["from"]] += 1
        ind[e["to"]] += 1
    rows = []
    for v in variables:
        vid = v["id"]
        rows.append({
            "id": vid,
            "label": v.get("label", vid),
            "out": outd[vid],
            "in": ind[vid],
            "net_drive": outd[vid] - ind[vid],
        })
    return rows


def classify_roles(rows, outcome_id=None):
    """Drivers have more arrows out than in; outcomes more in than out.
    We rank rather than hard-threshold so the story stays legible."""
    for r in rows:
        if r["out"] > r["in"]:
            r["role"] = "driver"
        elif r["in"] > r["out"]:
            r["role"] = "outcome"
        else:
            r["role"] = "intermediate"
    if outcome_id:
        for r in rows:
            if r["id"] == outcome_id:
                r["role"] = "outcome_of_interest"
    return rows


def find_simple_cycles(node_ids, edges, max_len=12, max_cycles=400):
    """Enumerate directed simple cycles via DFS.

    Each cycle is canonicalised by rotating so its lexicographically smallest
    node id comes first; direction is preserved (a directed cycle and its
    reverse are genuinely different loops). Bounded so pathological graphs
    can't run away."""
    succ = defaultdict(list)
    for e in edges:
        succ[e["from"]].append(e["to"])

    order = {nid: i for i, nid in enumerate(node_ids)}
    seen = set()
    cycles = []

    def canon(path):
        # rotate so smallest-order node is first
        k = min(range(len(path)), key=lambda i: order[path[i]])
        return tuple(path[k:] + path[:k])

    def dfs(start, current, path, on_path):
        if len(cycles) >= max_cycles:
            return
        for nxt in succ[current]:
            if nxt == start and len(path) >= 2:
                c = canon(path)
                if c not in seen:
                    seen.add(c)
                    cycles.append(list(c))
            elif (nxt not in on_path
                  and order[nxt] > order[start]      # each cycle enumerated from its min node only
                  and len(path) < max_len):
                on_path.add(nxt)
                dfs(start, nxt, path + [nxt], on_path)
                on_path.discard(nxt)

    for start in node_ids:
        dfs(start, start, [start], {start})
        if len(cycles) >= max_cycles:
            break
    return cycles


def loop_polarity(cycle, edge_index):
    """A cycle is REINFORCING with an even count of '-' links, BALANCING with an
    odd count. Returns (kind, negatives)."""
    negatives = 0
    for a, b in zip(cycle, cycle[1:] + cycle[:1]):
        if edge_index[(a, b)]["polarity"] == "-":
            negatives += 1
    kind = "reinforcing" if negatives % 2 == 0 else "balancing"
    return kind, negatives


def analyse(model):
    variables = model["variables"]
    edges = model["edges"]
    node_ids = [v["id"] for v in variables]
    label_of = {v["id"]: v.get("label", v["id"]) for v in variables}
    edge_index = {(e["from"], e["to"]): e for e in edges}

    rows = classify_roles(degree_table(variables, edges), model.get("outcome_of_interest"))

    raw_cycles = find_simple_cycles(node_ids, edges)
    # Order loops: shorter first, then by node order — smaller loops usually
    # tell the cleaner story.
    raw_cycles.sort(key=lambda c: (len(c), c))

    loops = []
    r_count = b_count = 0
    for cyc in raw_cycles:
        kind, negatives = loop_polarity(cyc, edge_index)
        if kind == "reinforcing":
            r_count += 1
            tag = f"R{r_count}"
        else:
            b_count += 1
            tag = f"B{b_count}"
        loops.append({
            "tag": tag,
            "kind": kind,
            "negatives": negatives,
            "length": len(cyc),
            "nodes": cyc,
            "labels": [label_of[n] for n in cyc],
        })

    drivers = sorted([r for r in rows if r["out"] > 0],
                     key=lambda r: (-r["net_drive"], -r["out"]))[:6]
    outcomes = sorted([r for r in rows if r["in"] > 0],
                      key=lambda r: (r["net_drive"], -r["in"]))[:6]

    return {
        "degrees": rows,
        "top_drivers": drivers,
        "top_outcomes": outcomes,
        "loops": loops,
        "loop_summary": {"reinforcing": r_count, "balancing": b_count, "total": len(loops)},
    }


# --------------------------------------------------------------------------- #
# Exports: Mermaid, Graphviz, Vensim
# --------------------------------------------------------------------------- #

def _san(text):
    return text.replace('"', "'")


def to_mermaid(model):
    lines = ["flowchart LR"]
    for v in model["variables"]:
        lines.append(f'  {v["id"]}["{_san(v.get("label", v["id"]))}"]')
    for e in model["edges"]:
        sign = "+" if e.get("polarity", "+") == "+" else "-"
        delay = " (delay)" if e.get("delay") else ""
        lines.append(f'  {e["from"]} -->|"{sign}{delay}"| {e["to"]}')
    return "\n".join(lines) + "\n"


def to_dot(model):
    lines = ["digraph CLD {", '  rankdir=LR;', '  node [shape=box, style=rounded, fontname="Helvetica"];']
    for v in model["variables"]:
        lines.append(f'  "{v["id"]}" [label="{_san(v.get("label", v["id"]))}"];')
    for e in model["edges"]:
        pol = e.get("polarity", "+")
        color = "#1a6fc4" if pol == "+" else "#c0392b"
        style = "dashed" if e.get("delay") else "solid"
        lines.append(f'  "{e["from"]}" -> "{e["to"]}" '
                     f'[label="{pol}", color="{color}", fontcolor="{color}", style={style}];')
    lines.append("}")
    return "\n".join(lines) + "\n"


def to_vensim(model):
    """Best-effort Vensim .mdl using the 'A FUNCTION OF(...)' causal syntax plus
    a circular auto-layout sketch. Experimental — open in Vensim and tidy the
    layout. Polarities are noted in comments because FUNCTION OF is unsigned."""
    import math
    causes = defaultdict(list)
    signs = {}
    for e in model["edges"]:
        causes[e["to"]].append(e["from"])
        signs[(e["from"], e["to"])] = e.get("polarity", "+")
    label_of = {v["id"]: v.get("label", v["id"]) for v in model["variables"]}

    def vname(vid):
        return label_of[vid].replace("\n", " ").strip()

    out = ["{UTF-8}"]
    # equations
    for v in model["variables"]:
        vid = v["id"]
        srcs = causes.get(vid, [])
        if srcs:
            arglist = ", ".join(vname(s) for s in srcs)
            out.append(f'{vname(vid)}  = A FUNCTION OF( {arglist} )')
        else:
            out.append(f'{vname(vid)}  = A FUNCTION OF( )')
        note = v.get("definition", "")
        out.append(f'\t~\t')
        out.append(f'\t~\t{note}\t|')
        out.append("")
    out.append("\\\\\\---/// Sketch information - do not modify anything except names")
    out.append("V300  Do not put anything below this section - it will be ignored")
    out.append("*View 1")
    out.append("$0,0,Helvetica|12||0-0-0|0-0-0|0-0-0|-1--1--1|-1--1--1|96,96,100,0")

    ids = [v["id"] for v in model["variables"]]
    idx = {vid: i + 1 for i, vid in enumerate(ids)}
    n = max(len(ids), 1)
    cx, cy, rad = 500, 400, 320
    for i, vid in enumerate(ids):
        ang = 2 * math.pi * i / n
        x = int(cx + rad * math.cos(ang))
        y = int(cy + rad * math.sin(ang))
        out.append(f'10,{idx[vid]},{vname(vid)},{x},{y},60,26,8,3,0,0,0,0,0,0,0,0,0,0')
    line_id = 100
    for e in model["edges"]:
        pol = e.get("polarity", "+")
        polnum = 43 if pol == "+" else 45  # arbitrary; user re-signs in Vensim
        out.append(f'1,{line_id},{idx[e["from"]]},{idx[e["to"]]},0,0,0,0,0,64,0,-1--1--1,,1|(0,0)|')
        line_id += 1
    out.append("///---\\\\\\")
    return "\n".join(out) + "\n"


# --------------------------------------------------------------------------- #
# Provenance log + defensibility assessment (AI for HPSR)
# --------------------------------------------------------------------------- #

def edge_status_counts(model):
    edges = model["edges"]
    return {
        "total": len(edges),
        "with_status": len([e for e in edges if e.get("status")]),
        "evidence": len([e for e in edges if e.get("status") == "evidence"]),
        "assumed": len([e for e in edges if e.get("status") == "assumed"]),
        "contested": len([e for e in edges if e.get("status") == "contested"]),
        "with_source": len([e for e in edges if e.get("source")]),
        "unmarked": len([e for e in edges if not e.get("status")]),
    }


def defensibility_assessment(model):
    """Score the diagram against the AI-for-HPSR four commitments. Returns a
    list of (commitment, status, detail) rows filled from what the model
    records, so gaps are visible rather than hidden."""
    c = edge_status_counts(model)
    n = c["total"]
    rows = []

    framing_fields = [("issue", "issue"), ("reference_level", "reference level"),
                      ("perspective", "perspective"), ("boundary", "boundary"),
                      ("owner", "named owner")]
    missing = [name for key, name in framing_fields if not model.get(key)]
    rows.append((
        "Own the framing",
        "Addressed" if not missing else "Partial",
        ("Issue, reference level, perspective and boundary are recorded and owned."
         if not missing else f"Recorded, but missing: {', '.join(missing)}.")
        + " Confirm the framing — and whose voices are excluded — with the team, "
          "and consider drawing an alternative-perspective version."))

    rows.append((
        "Preserve the evidence",
        "Addressed" if c["unmarked"] == 0 else "Partial",
        f"{c['with_status']}/{n} links carry an evidence status "
        f"({c['evidence']} evidence-backed, {c['assumed']} assumed, {c['contested']} contested); "
        f"{c['with_source']} carry a source."
        + ("" if c["unmarked"] == 0
           else f" {c['unmarked']} link(s) are unmarked — tag each as evidence/assumed/"
                "contested, and add sources on consequential links, before external use.")))

    rows.append((
        "Keep legitimacy-bearing work human & participatory",
        "Requires validation",
        "This is an AI-drafted first pass. "
        + ("A named owner is recorded. " if model.get("owner")
           else "No named owner is recorded yet. ")
        + "It must be validated with the stakeholders whose mental models it "
          "claims to represent before it informs any decision; simulated or inferred "
          "stakeholder views are not a substitute for their participation."))

    rows.append((
        "Govern according to stakes",
        "Addressed" if model.get("stakes") else "Gap",
        (f"Declared stakes/audience: {model['stakes']}"
         if model.get("stakes")
         else "No stakes/audience level recorded. State whether this is an internal "
              "thinking aid or feeds a brief/publication, and scale verification and "
              "sourcing accordingly.")))
    return rows, c


def five_failures_check(model, analysis):
    """Cross-check against the five characteristic failures. Returns bullet strings."""
    c = edge_status_counts(model)
    mode = model.get("mode", "elicited")
    bullets = []
    bullets.append(
        f"**Manufactured consensus** — {c['contested']} link(s) are marked contested, so "
        "disputed causal claims are surfaced rather than smoothed into confident arrows. "
        "Check that expert-disputed directions and minority readings are all flagged.")
    bullets.append(
        f"**Fluency is not accuracy** — {c['with_source']}/{c['total']} links cite a source and "
        "verification practice is itself modelled. Every consequential link should be checked "
        "against its source for meaning, not just plausibility.")
    vis = ("Retrieval through search skews toward well-indexed, English-language and "
           "high-income sources; see the excluded-inputs note in the search log. Local/LMIC "
           "grounding is the practitioner's responsibility."
           if mode == "research-grounded"
           else "Built from expert reasoning without external search, so no retrieval bias — "
                "but also no external corroboration; treat links as provisional.")
    bullets.append(f"**Visibility bias** — mode is *{mode}*. {vis}")
    bullets.append(
        "**Personas are not people / preparation is not participation** — no simulated "
        "stakeholder view stands in for a real one here; the diagram is an input to a "
        "human, participatory validation step, not a substitute for it.")
    return bullets


def to_sources_log(model):
    """Standalone search-and-inputs log (Markdown)."""
    p = model.get("provenance") or {}
    L = ["# Sources and search log\n"]
    L.append(f"Construction mode: **{model.get('mode', 'elicited')}**. "
             "This log records what was consulted and searched so the framing and the "
             "evidence base can be inspected and defended.\n")
    if p.get("generated"):
        L.append(f"_Compiled: {p['generated']}_\n")

    inputs = p.get("inputs") or []
    L.append("## Inputs included\n")
    if inputs:
        for it in inputs:
            ref = it.get("ref", "(unnamed)")
            typ = it.get("type", "input")
            inc = f" — used: {it['included']}" if it.get("included") else ""
            note = f" _({it['notes']})_" if it.get("notes") else ""
            L.append(f"- **[{typ}]** {ref}{inc}{note}")
    else:
        L.append("- No external inputs recorded"
                 + (" (elicited from expert reasoning)." if model.get("mode") != "research-grounded"
                    else " — add them for defensibility."))
    L.append("")

    searches = p.get("searches") or []
    L.append("## Searches run\n")
    if searches:
        for s in searches:
            tool = s.get("tool", "search")
            q = s.get("query", "")
            used = s.get("results_used") or []
            L.append(f"- **{tool}:** \"{q}\"")
            for u in used:
                L.append(f"    - used: {u}")
    else:
        L.append("- No external searches were run.")
    L.append("")

    excl = p.get("excluded") or []
    if excl:
        L.append("## Deliberately excluded / not done\n")
        for e in excl:
            L.append(f"- {e}")
        L.append("")
    if p.get("corpus_notes"):
        L.append("## Corpus note\n")
        L.append(p["corpus_notes"] + "\n")
    if not p:
        L.append("> No provenance was recorded in the model. In research-grounded mode, "
                 "record inputs, searches and exclusions in the model's `provenance` field "
                 "so the evidence base is inspectable.\n")
    return "\n".join(L)


# --------------------------------------------------------------------------- #
# Report (Markdown, follows the 6-step method)
# --------------------------------------------------------------------------- #

def to_report(model, analysis):
    label_of = {v["id"]: v.get("label", v["id"]) for v in model["variables"]}
    L = []
    w = L.append

    issue = model.get("issue", "(issue not stated)")
    w(f"# Causal loop diagram: {issue}\n")
    meta = []
    if model.get("reference_level"):
        meta.append(f"**Reference level:** {model['reference_level']}")
    if model.get("perspective"):
        meta.append(f"**Perspective (whose mental models):** {model['perspective']}")
    if model.get("mode"):
        meta.append(f"**Construction mode:** {model['mode']}")
    if meta:
        w("  \n".join(meta) + "\n")
    if model.get("boundary"):
        w(f"**Boundary and whose voices are included/excluded:** {model['boundary']}\n")

    # Disclosure / provenance — defensibility (AI for HPSR: own the framing,
    # preserve the evidence, keep a named owner, disclose how it was built).
    w("## How this diagram was built (disclosure)\n")
    mode = model.get("mode", "elicited")
    owner = model.get("owner")
    w(f"This causal loop diagram was **drafted with AI assistance** in **{mode}** mode "
      "and is a *first-pass elicitation aid, not a finished analysis*. AI-drafted causal "
      "maps recover only a portion of the links and loops an expert group would identify, "
      "so the draft-then-validate step is not optional: correct, prune and **validate it "
      "with the stakeholders whose mental models it claims to represent** before it "
      "informs a decision. A fluent diagram is not an accurate one, and a map that quietly "
      "smooths over contested causal claims manufactures a false consensus — the link "
      "status below is there to keep those disagreements visible.")
    if mode == "research-grounded":
        w("\nBecause the evidence was gathered through literature and web search, retrieval "
          "skews toward well-indexed, English-language and high-income sources; local, grey "
          "and unpublished knowledge relevant to this setting is likely under-represented. "
          "What was included and excluded is a framing choice to be owned and defended, not "
          "a neutral given.")
    w(f"\nMatch verification effort to the stakes: a light internal thinking aid needs less "
      "scrutiny than a diagram feeding a ministerial brief or a publication. "
      + (f"**Named owner of these claims:** {owner}.\n" if owner
         else "_Record a named person as owner of these claims before external use._\n"))

    w("> A causal loop diagram is never final. It is a shorthand for the story the "
      "group perceives as current reality — revise it as understanding shifts, and "
      "treat every link as a claim that can be checked.\n")

    # Defensibility assessment (AI for HPSR four commitments + five failures)
    rows, _c = defensibility_assessment(model)
    w("## Defensibility assessment\n")
    w("A structured check of this diagram against the AI-for-HPSR framework — the four "
      "commitments that make AI-supported work defensible, and a cross-check against the "
      "five characteristic failures. Read the status column as a to-do list, not a "
      "clean bill of health.\n")
    w("| Commitment | Status | How this diagram addresses it (and residual gaps) |")
    w("| --- | --- | --- |")
    for commitment, status, detail in rows:
        w(f"| **{commitment}** | {status} | {detail} |")
    w("")
    w("**Cross-check against the five characteristic failures:**\n")
    for b in five_failures_check(model, analysis):
        w(f"- {b}")
    w("")

    # Step 2 — variables
    w("## Key variables\n")
    w("Variables are named as neutral nouns that can rise or fall over time, so a "
      "link can be read as \"more of A leads to more/less of B\".\n")
    for v in model["variables"]:
        line = f"- **{v.get('label', v['id'])}**"
        if v.get("definition"):
            line += f" — {v['definition']}"
        if v.get("note"):
            line += f" _( {v['note']} )_"
        w(line)
    w("")

    # Step 4 — drivers & outcomes
    w("## Drivers and outcomes\n")
    w("Counting the arrows into and out of each variable surfaces where the system "
      "is driven from and where it lands. Variables with more outgoing arrows behave "
      "as drivers (root causes); those with more incoming arrows behave as outcomes.\n")
    w("| Variable | Arrows out | Arrows in | Behaves as |")
    w("| --- | :---: | :---: | --- |")
    role_word = {"driver": "driver", "outcome": "outcome",
                 "outcome_of_interest": "**outcome of interest**",
                 "intermediate": "intermediate"}
    for r in sorted(analysis["degrees"], key=lambda x: (-x["net_drive"], -x["out"])):
        w(f"| {r['label']} | {r['out']} | {r['in']} | {role_word[r['role']]} |")
    w("")

    # Step 6 — feedback loops
    ls = analysis["loop_summary"]
    w("## Feedback loops\n")
    w(f"The diagram contains **{ls['total']} feedback loop(s)**: "
      f"{ls['reinforcing']} reinforcing and {ls['balancing']} balancing. "
      "A loop is reinforcing when it carries an even number of negative links "
      "(it amplifies change — a virtuous or vicious cycle) and balancing when it "
      "carries an odd number (it resists change and seeks a goal).\n")
    if not analysis["loops"]:
        w("_No closed feedback loops were found. The current links form an open "
          "chain — consider whether a returning influence is missing, which is often "
          "where the interesting dynamics hide._\n")
    for lp in analysis["loops"]:
        chain = " → ".join(lp["labels"] + [lp["labels"][0]])
        kind = "Reinforcing" if lp["kind"] == "reinforcing" else "Balancing"
        w(f"### {lp['tag']} — {kind} loop ({lp['negatives']} negative link(s))\n")
        w(f"{chain}\n")

    # Link evidence status — keep contested/assumed claims visible.
    contested = [e for e in model["edges"] if e.get("status") == "contested"]
    assumed = [e for e in model["edges"] if e.get("status") == "assumed"]
    evidence = [e for e in model["edges"] if e.get("status") == "evidence"]
    unmarked = [e for e in model["edges"] if not e.get("status")]
    w("## Link evidence status\n")
    w("Every arrow is a causal *claim*. Marking how well each is grounded stops a fluent "
      "diagram from reading as settled fact and keeps genuine disagreement in view.\n")
    w(f"- **Evidence-backed:** {len(evidence)}  \n"
      f"- **Assumed / expert reasoning:** {len(assumed)}  \n"
      f"- **Contested (mechanism or direction disputed):** {len(contested)}  \n"
      f"- **Unmarked:** {len(unmarked)}\n")
    if contested:
        w("**Contested links to resolve with stakeholders:**")
        for e in contested:
            r = f" — {e['rationale']}" if e.get("rationale") else ""
            w(f"- {label_of[e['from']]} → {label_of[e['to']]} ({e.get('polarity','+')}){r}")
        w("")
    if unmarked:
        w("_Some links carry no status. Before external use, mark each as evidence-backed, "
          "assumed, or contested so a reviewer can see what rests on evidence versus "
          "judgement._\n")

    # Sources and search log (transparency on inputs and searches)
    log_md = to_sources_log(model)
    # demote the log's H1 to H2 so it nests in the report
    w(log_md.replace("# Sources and search log", "## Sources and search log", 1))

    # leverage points scaffold
    w("## Leverage points (Meadows)\n")
    w("Leverage points are places where a small, well-placed change can produce a "
      "large shift in behaviour. In ascending order of power:\n")
    w("- **Physical** — change amounts, inputs, stocks and physical structures "
      "(e.g. staffing). Most proximal to the outcome but lowest leverage.\n"
      "- **Informational** — change delays, information flows, and the balance "
      "between feedback loops; weaken vicious reinforcing loops, strengthen "
      "virtuous ones, create new connecting loops.\n"
      "- **Social** — change the rules and the goals of the system: who is allowed "
      "to do what, incentives, and what the system is ultimately trying to achieve. "
      "High leverage.\n"
      "- **Conscious** — shift the mindset or paradigm the system arises from. "
      "Highest leverage, greatest resistance.\n")
    w("_For each candidate leverage point, also ask where policy resistance or "
      "unintended consequences might arise, and how they could be mitigated — by "
      "adding or breaking a link or loop, changing a delay, or flipping a "
      "polarity._\n")

    w("## Questions for reviewing this diagram\n")
    for q in [
        "What is the underlying issue this diagram was built to understand?",
        "From whose reference level / perspective is it drawn?",
        "What information and whose mental models shaped it?",
        "What are the proximal and distal drivers, and how do they link?",
        "Which feedback loops dominate the behaviour, and how do they interact?",
        "Where is the realistic scope of influence, and what leverage does that permit?",
        "Where might policy resistance appear, and how could it be mitigated?",
        "How were the boundaries set — whose voices are left out, and what is missing?",
    ]:
        w(f"- {q}")
    w("")
    return "\n".join(L)


# --------------------------------------------------------------------------- #
# Static diagram (matplotlib) + Word report (python-docx)
# --------------------------------------------------------------------------- #

def _wrap(text, maxc=17):
    words, lines, cur = text.split(), [], ""
    for wd in words:
        if len((cur + " " + wd).strip()) > maxc and cur:
            lines.append(cur)
            cur = wd
        else:
            cur = (cur + " " + wd).strip()
    if cur:
        lines.append(cur)
    return lines or [text]


def _layout(model):
    """Port of the HTML force-directed layout so the static image matches the
    interactive one's shape. Deterministic (index-based jitter, no RNG)."""
    import math
    ids = [v["id"] for v in model["variables"]]
    n = max(len(ids), 1)
    label_of = {v["id"]: v.get("label", v["id"]) for v in model["variables"]}
    size = {}
    for vid in ids:
        lines = _wrap(label_of[vid])
        w = max(60, min(150, max(len(l) for l in lines) * 6.4 + 18))
        h = len(lines) * 13 + 14
        size[vid] = (w, h, lines)

    pos = {}
    R = max(200, n * 30)
    for i, vid in enumerate(ids):
        a = 2 * math.pi * i / n
        pos[vid] = [R * math.cos(a) + (i % 3 - 1) * 8, R * math.sin(a) + (i % 2 - .5) * 8]
    k = max(150, min(230, 900 / math.sqrt(n)))
    edges = model["edges"]
    for it in range(420):
        disp = {vid: [0.0, 0.0] for vid in ids}
        for i in range(n):
            for j in range(i + 1, n):
                a, b = pos[ids[i]], pos[ids[j]]
                dx, dy = a[0] - b[0], a[1] - b[1]
                d = math.hypot(dx, dy) or .01
                rep = k * k / d
                ux, uy = dx / d, dy / d
                disp[ids[i]][0] += ux * rep; disp[ids[i]][1] += uy * rep
                disp[ids[j]][0] -= ux * rep; disp[ids[j]][1] -= uy * rep
        for e in edges:
            a, b = pos[e["from"]], pos[e["to"]]
            dx, dy = a[0] - b[0], a[1] - b[1]
            d = math.hypot(dx, dy) or .01
            att = d * d / k
            ux, uy = dx / d, dy / d
            disp[e["from"]][0] -= ux * att; disp[e["from"]][1] -= uy * att
            disp[e["to"]][0] += ux * att; disp[e["to"]][1] += uy * att
        t = max(4, 40 * (1 - it / 420))
        for vid in ids:
            dp = disp[vid]
            dl = math.hypot(dp[0], dp[1]) or .01
            pos[vid][0] += dp[0] / dl * min(dl, t)
            pos[vid][1] += dp[1] / dl * min(dl, t)
    return pos, size


ROLE_FILL = {"outcome_of_interest": "#f4a13c", "driver": "#dbe9f7",
             "outcome": "#f7e4dc", "intermediate": "#eef2f6"}
ROLE_EDGE = {"outcome_of_interest": "#d98420", "driver": "#9db8d2",
             "outcome": "#d9a892", "intermediate": "#c4d0da"}


def render_diagram_png(model, analysis, path, dpi=150):
    """Render the CLD to a PNG for embedding. Returns path, or None if
    matplotlib is unavailable."""
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
    except Exception:
        return None

    pos, size = _layout(model)
    role_of = {r["id"]: r["role"] for r in analysis["degrees"]}
    label_of = {v["id"]: v.get("label", v["id"]) for v in model["variables"]}

    xs = [pos[v][0] for v in pos]; ys = [pos[v][1] for v in pos]
    ws = [size[v][0] for v in pos]; hs = [size[v][1] for v in pos]
    pad = 90
    minx, maxx = min(x - w / 2 for x, w in zip(xs, ws)) - pad, max(x + w / 2 for x, w in zip(xs, ws)) + pad
    miny, maxy = min(y - h / 2 for y, h in zip(ys, hs)) - pad, max(y + h / 2 for y, h in zip(ys, hs)) + pad
    W = maxx - minx; H = maxy - miny
    fig_w = min(11, max(6.5, W / 90))
    fig_h = fig_w * H / W
    fig, ax = plt.subplots(figsize=(fig_w, fig_h), dpi=dpi)
    ax.set_xlim(minx, maxx); ax.set_ylim(miny, maxy)
    ax.set_aspect("equal"); ax.axis("off")

    boxes = {}
    for vid in pos:
        x, y = pos[vid]; w, h, lines = size[vid]
        role = role_of.get(vid, "intermediate")
        bp = FancyBboxPatch((x - w / 2, y - h / 2), w, h,
                            boxstyle="round,pad=2,rounding_size=6",
                            linewidth=1.2, facecolor=ROLE_FILL[role],
                            edgecolor=ROLE_EDGE[role], zorder=3)
        ax.add_patch(bp); boxes[vid] = bp
        ax.text(x, y, "\n".join(lines), ha="center", va="center",
                fontsize=6.8, color="#1f2933", zorder=4)

    recip = {(e["from"], e["to"]) for e in model["edges"]}
    for e in model["edges"]:
        a, b = pos[e["from"]], pos[e["to"]]
        pol = e.get("polarity", "+")
        color = "#1a6fc4" if pol == "+" else "#c0392b"
        if e.get("delay"):
            ls = (0, (6, 4))
        elif e.get("status") == "contested":
            ls = (0, (1, 2))
        else:
            ls = "solid"
        rad = 0.0
        if (e["to"], e["from"]) in recip:
            rad = 0.2 if e["from"] < e["to"] else -0.2
        arr = FancyArrowPatch(posA=a, posB=b, patchA=boxes[e["from"]], patchB=boxes[e["to"]],
                              connectionstyle=f"arc3,rad={rad}", arrowstyle="-|>",
                              mutation_scale=11, linewidth=1.5, color=color,
                              linestyle=ls, alpha=0.6 if e.get("status") == "contested" else 1.0,
                              shrinkA=1, shrinkB=3, zorder=2)
        ax.add_patch(arr)
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        dx, dy = b[0] - a[0], b[1] - a[1]
        ln = (dx * dx + dy * dy) ** .5 or 1
        mx += -dy / ln * rad * ln * 0.5; my += dx / ln * rad * ln * 0.5
        lab = ("+" if pol == "+" else "−") + ("?" if e.get("status") == "contested" else "")
        ax.text(mx, my, lab, ha="center", va="center", fontsize=9, fontweight="bold",
                color=color, zorder=5,
                bbox=dict(boxstyle="round,pad=0.1", fc="white", ec="none"))

    fig.savefig(path, bbox_inches="tight", facecolor="white", dpi=dpi)
    plt.close(fig)
    return path


def to_docx(model, analysis, out_path, image_path=None):
    """Self-contained Word report with an embedded diagram image. Returns
    out_path, or None if python-docx is unavailable."""
    try:
        from docx import Document
        from docx.shared import Pt, Inches, RGBColor
        from docx.enum.text import WD_ALIGN_PARAGRAPH
    except Exception:
        return None

    label_of = {v["id"]: v.get("label", v["id"]) for v in model["variables"]}
    doc = Document()

    issue = model.get("issue", "Causal loop diagram")
    doc.add_heading(f"Causal loop diagram: {issue}", level=0)

    def meta_line(lbl, val):
        p = doc.add_paragraph()
        r = p.add_run(lbl + " "); r.bold = True
        p.add_run(val)
    if model.get("reference_level"):
        meta_line("Reference level:", model["reference_level"])
    if model.get("perspective"):
        meta_line("Perspective (whose mental models):", model["perspective"])
    if model.get("mode"):
        meta_line("Construction mode:", model["mode"])
    if model.get("boundary"):
        meta_line("Boundary and whose voices are included/excluded:", model["boundary"])

    # Diagram image
    if image_path:
        doc.add_heading("The diagram", level=1)
        doc.add_picture(image_path, width=Inches(6.3))
        cap = doc.add_paragraph()
        cr = cap.add_run("Blue links are positive (+, same direction), red are negative "
                         "(−, opposite). Dashed = delay; dotted with “?” = contested claim. "
                         "Orange = outcome of interest.")
        cr.italic = True; cr.font.size = Pt(8.5)

    # Disclosure
    doc.add_heading("How this diagram was built (disclosure)", level=1)
    mode = model.get("mode", "elicited")
    doc.add_paragraph(
        f"This causal loop diagram was drafted with AI assistance in {mode} mode and is a "
        "first-pass elicitation aid, not a finished analysis. AI-drafted causal maps recover "
        "only a portion of the links and loops an expert group would identify, so the "
        "draft-then-validate step is not optional: correct, prune and validate it with the "
        "stakeholders whose mental models it claims to represent before it informs a decision. "
        "A fluent diagram is not an accurate one, and a map that quietly smooths over contested "
        "causal claims manufactures a false consensus — the link status below keeps those "
        "disagreements visible.")
    if mode == "research-grounded":
        doc.add_paragraph(
            "Because the evidence was gathered through literature and web search, retrieval "
            "skews toward well-indexed, English-language and high-income sources; local, grey "
            "and unpublished knowledge relevant to this setting is likely under-represented. "
            "What was included and excluded is a framing choice to be owned and defended.")
    owner = model.get("owner")
    doc.add_paragraph(
        "Match verification effort to the stakes: a light internal thinking aid needs less "
        "scrutiny than a diagram feeding a ministerial brief or a publication. "
        + (f"Named owner of these claims: {owner}."
           if owner else "Record a named person as owner of these claims before external use."))

    # Defensibility assessment
    rows, _c = defensibility_assessment(model)
    doc.add_heading("Defensibility assessment", level=1)
    doc.add_paragraph(
        "A structured check against the AI-for-HPSR framework — the four commitments that "
        "make AI-supported work defensible, and a cross-check against the five characteristic "
        "failures. Read the status column as a to-do list, not a clean bill of health.")
    dtbl = doc.add_table(rows=1, cols=3)
    dtbl.style = "Light Grid Accent 1"
    for c0, t in zip(dtbl.rows[0].cells, ["Commitment", "Status", "How it is addressed / residual gaps"]):
        c0.paragraphs[0].add_run(t).bold = True
    for commitment, status, detail in rows:
        cells = dtbl.add_row().cells
        cells[0].paragraphs[0].add_run(commitment).bold = True
        cells[1].text = status
        cells[2].text = detail
    doc.add_paragraph("Cross-check against the five characteristic failures:")
    for b in five_failures_check(model, analysis):
        p = doc.add_paragraph(style="List Bullet")
        # strip markdown bold markers for Word, bolding the lead phrase
        txt = b.replace("**", "")
        if " — " in txt:
            head, rest = txt.split(" — ", 1)
            p.add_run(head + " — ").bold = True
            p.add_run(rest)
        else:
            p.add_run(txt)

    # Key variables
    doc.add_heading("Key variables", level=1)
    for v in model["variables"]:
        p = doc.add_paragraph(style="List Bullet")
        r = p.add_run(v.get("label", v["id"])); r.bold = True
        if v.get("definition"):
            p.add_run(" — " + v["definition"])
        if v.get("note"):
            rn = p.add_run("  (" + v["note"] + ")"); rn.italic = True

    # Drivers and outcomes table
    doc.add_heading("Drivers and outcomes", level=1)
    doc.add_paragraph(
        "Counting the arrows into and out of each variable surfaces where the system is driven "
        "from and where it lands. More outgoing arrows → behaves as a driver; more incoming "
        "→ behaves as an outcome.")
    rows = sorted(analysis["degrees"], key=lambda x: (-x["net_drive"], -x["out"]))
    tbl = doc.add_table(rows=1, cols=4)
    tbl.style = "Light Grid Accent 1"
    hdr = tbl.rows[0].cells
    for c, t in zip(hdr, ["Variable", "Arrows out", "Arrows in", "Behaves as"]):
        c.paragraphs[0].add_run(t).bold = True
    role_word = {"driver": "driver", "outcome": "outcome",
                 "outcome_of_interest": "outcome of interest", "intermediate": "intermediate"}
    for r in rows:
        cells = tbl.add_row().cells
        cells[0].text = r["label"]; cells[1].text = str(r["out"])
        cells[2].text = str(r["in"]); cells[3].text = role_word[r["role"]]

    # Feedback loops
    ls = analysis["loop_summary"]
    doc.add_heading("Feedback loops", level=1)
    doc.add_paragraph(
        f"The diagram contains {ls['total']} feedback loop(s): {ls['reinforcing']} reinforcing "
        f"and {ls['balancing']} balancing. A loop is reinforcing with an even number of negative "
        "links (it amplifies change — a virtuous or vicious cycle) and balancing with an odd "
        "number (it resists change and seeks a goal).")
    for lp in analysis["loops"]:
        kind = "Reinforcing" if lp["kind"] == "reinforcing" else "Balancing"
        doc.add_heading(f"{lp['tag']} — {kind} loop ({lp['negatives']} negative link(s))", level=2)
        doc.add_paragraph(" → ".join(lp["labels"] + [lp["labels"][0]]))

    # Link evidence status
    contested = [e for e in model["edges"] if e.get("status") == "contested"]
    assumed = [e for e in model["edges"] if e.get("status") == "assumed"]
    evidence = [e for e in model["edges"] if e.get("status") == "evidence"]
    unmarked = [e for e in model["edges"] if not e.get("status")]
    doc.add_heading("Link evidence status", level=1)
    doc.add_paragraph(
        "Every arrow is a causal claim. Marking how well each is grounded stops a fluent diagram "
        "from reading as settled fact and keeps genuine disagreement in view.")
    for lbl, n in [("Evidence-backed", len(evidence)), ("Assumed / expert reasoning", len(assumed)),
                   ("Contested (mechanism or direction disputed)", len(contested)),
                   ("Unmarked", len(unmarked))]:
        p = doc.add_paragraph(style="List Bullet")
        p.add_run(f"{lbl}: ").bold = True; p.add_run(str(n))
    if contested:
        doc.add_paragraph("Contested links to resolve with stakeholders:")
        for e in contested:
            p = doc.add_paragraph(style="List Bullet")
            r = f" — {e['rationale']}" if e.get("rationale") else ""
            p.add_run(f"{label_of[e['from']]} → {label_of[e['to']]} ({e.get('polarity','+')}){r}")

    # Sources and search log
    p = model.get("provenance") or {}
    doc.add_heading("Sources and search log", level=1)
    doc.add_paragraph(
        f"Construction mode: {model.get('mode', 'elicited')}. This log records what was "
        "consulted and searched so the framing and evidence base can be inspected."
        + (f" Compiled: {p['generated']}." if p.get("generated") else ""))
    doc.add_heading("Inputs included", level=2)
    inputs = p.get("inputs") or []
    if inputs:
        for it in inputs:
            para = doc.add_paragraph(style="List Bullet")
            para.add_run(f"[{it.get('type', 'input')}] ").bold = True
            para.add_run(it.get("ref", "(unnamed)"))
            if it.get("included"):
                para.add_run(" — used: " + it["included"])
            if it.get("notes"):
                rn = para.add_run("  (" + it["notes"] + ")"); rn.italic = True
    else:
        doc.add_paragraph(
            "No external inputs recorded"
            + (" (elicited from expert reasoning)." if model.get("mode") != "research-grounded"
               else " — add them for defensibility."), style="List Bullet")
    doc.add_heading("Searches run", level=2)
    searches = p.get("searches") or []
    if searches:
        for s in searches:
            para = doc.add_paragraph(style="List Bullet")
            para.add_run(f"{s.get('tool', 'search')}: ").bold = True
            para.add_run("“" + s.get("query", "") + "”")
            for u in (s.get("results_used") or []):
                doc.add_paragraph("used: " + u, style="List Bullet 2"
                                  if "List Bullet 2" in [st.name for st in doc.styles] else "List Bullet")
    else:
        doc.add_paragraph("No external searches were run.", style="List Bullet")
    excl = p.get("excluded") or []
    if excl:
        doc.add_heading("Deliberately excluded / not done", level=2)
        for e in excl:
            doc.add_paragraph(e, style="List Bullet")
    if p.get("corpus_notes"):
        doc.add_heading("Corpus note", level=2)
        doc.add_paragraph(p["corpus_notes"])

    # Leverage points
    doc.add_heading("Leverage points (Meadows)", level=1)
    doc.add_paragraph("Places where a small, well-placed change can produce a large shift in "
                      "behaviour, in ascending order of power:")
    for lbl, txt in [
        ("Physical", "change amounts, inputs, stocks and physical structures (e.g. staffing). "
                     "Most proximal to the outcome but lowest leverage."),
        ("Informational", "change delays, information flows, and the balance between feedback "
                          "loops; weaken vicious reinforcing loops, strengthen virtuous ones."),
        ("Social", "change the rules and goals of the system — who may do what, incentives, "
                   "and what the system is trying to achieve. High leverage."),
        ("Conscious", "shift the mindset or paradigm the system arises from. Highest leverage, "
                      "greatest resistance."),
    ]:
        p = doc.add_paragraph(style="List Bullet")
        p.add_run(lbl + " — ").bold = True; p.add_run(txt)
    doc.add_paragraph(
        "For each candidate leverage point, also ask where policy resistance or unintended "
        "consequences might arise, and how to mitigate them — by adding or breaking a link or "
        "loop, changing a delay, or flipping a polarity.")

    # Review questions
    doc.add_heading("Questions for reviewing this diagram", level=1)
    for q in [
        "What is the underlying issue this diagram was built to understand?",
        "From whose reference level / perspective is it drawn?",
        "What information and whose mental models shaped it?",
        "What are the proximal and distal drivers, and how do they link?",
        "Which feedback loops dominate the behaviour, and how do they interact?",
        "Where is the realistic scope of influence, and what leverage does that permit?",
        "Where might policy resistance appear, and how could it be mitigated?",
        "How were the boundaries set — whose voices are left out, and what is missing?",
    ]:
        doc.add_paragraph(q, style="List Bullet")

    doc.save(out_path)
    return out_path


# --------------------------------------------------------------------------- #
# Interactive HTML
# --------------------------------------------------------------------------- #

HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITLE__</title>
<style>
  :root{
    --pos:#1a6fc4; --neg:#c0392b; --ink:#1f2933; --muted:#6b7683;
    --panel:#f6f8fa; --line:#e2e8ee; --reinf:#0e7c5a; --bal:#b3541e; --oi:#f4a13c;
  }
  *{box-sizing:border-box}
  html,body{margin:0;height:100%;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Helvetica,Arial,sans-serif;color:var(--ink);background:#fff}
  #wrap{display:flex;height:100vh;overflow:hidden}
  #graphwrap{flex:1;min-width:0;position:relative;height:100%;
     background:radial-gradient(circle at 1px 1px,#eef2f6 1px,transparent 0) 0 0/22px 22px}
  svg{width:100%;height:100%;display:block;cursor:grab}
  svg.grabbing{cursor:grabbing}
  #side{width:344px;flex:none;border-left:1px solid var(--line);background:var(--panel);overflow-y:auto;padding:18px 18px 60px}
  h1{font-size:16px;margin:0 0 4px}
  .sub{font-size:12px;color:var(--muted);margin:0 0 14px;line-height:1.4}
  h2{font-size:12px;text-transform:uppercase;letter-spacing:.05em;color:var(--muted);margin:20px 0 8px;border-bottom:1px solid var(--line);padding-bottom:4px}
  .loop{padding:8px 10px;border-radius:8px;background:#fff;border:1px solid var(--line);margin-bottom:7px;cursor:pointer;font-size:13px;transition:.12s}
  .loop:hover{border-color:#b9c6d2;box-shadow:0 1px 4px rgba(0,0,0,.06)}
  .loop.active{border-color:var(--ink);box-shadow:0 1px 8px rgba(0,0,0,.12)}
  .badge{display:inline-block;min-width:26px;text-align:center;font-weight:700;color:#fff;border-radius:5px;padding:1px 6px;margin-right:7px;font-size:12px}
  .badge.R{background:var(--reinf)} .badge.B{background:var(--bal)}
  .loop .path{color:var(--muted);font-size:12px;margin-top:3px;line-height:1.35}
  .legend{font-size:12px;line-height:1.7}
  .swatch{display:inline-block;width:22px;height:0;border-top:3px solid;vertical-align:middle;margin-right:6px}
  .chip{display:inline-block;width:12px;height:12px;border-radius:3px;vertical-align:middle;margin-right:6px}
  button{font:inherit;font-size:12px;border:1px solid var(--line);background:#fff;color:var(--ink);padding:6px 10px;border-radius:7px;cursor:pointer}
  button:hover{border-color:#b9c6d2}
  button.on{background:var(--ink);color:#fff;border-color:var(--ink)}
  .hint{font-size:11.5px;color:var(--muted);line-height:1.45;margin-top:6px}
  #detail{font-size:12.5px;line-height:1.5}
  #detail .def{color:var(--muted)}
  .count{font-weight:400;color:var(--muted)}
  .topbar{position:absolute;top:10px;left:10px;z-index:5;display:flex;gap:6px;flex-wrap:wrap;max-width:80%}
  .footer{font-size:11px;color:var(--muted);margin-top:18px;line-height:1.5}
</style>
</head>
<body>
<div id="wrap">
  <div id="graphwrap">
    <div class="topbar">
      <button id="btnOrganic" class="on">Organic layout</button>
      <button id="btnCircle">Circle (IRD)</button>
      <button id="btnEdit">Edit mode: off</button>
      <button id="btnPng">Export PNG</button>
      <button id="btnJson">Export model JSON</button>
      <button id="btnFit">Fit</button>
    </div>
    <svg id="svg"></svg>
  </div>
  <div id="side">
    <h1>__TITLE__</h1>
    <p class="sub">__SUBTITLE__</p>
    <h2>Legend</h2>
    <div class="legend">
      <div><span class="swatch" style="border-color:var(--pos)"></span> positive link (+): moves the same way</div>
      <div><span class="swatch" style="border-color:var(--neg)"></span> negative link (&minus;): moves the opposite way</div>
      <div><span class="swatch" style="border-color:var(--muted);border-top-style:dashed"></span> link with a significant delay</div>
      <div><span class="swatch" style="border-color:var(--muted);border-top-style:dotted"></span> dotted / &ldquo;?&rdquo; = contested link (mechanism or direction disputed)</div>
      <div style="margin-top:6px"><span class="chip" style="background:var(--oi)"></span> outcome of interest</div>
      <div><span class="chip" style="background:#dbe9f7"></span> behaves as a driver &nbsp;<span class="chip" style="background:#f7e4dc"></span> behaves as an outcome</div>
    </div>
    <h2>Feedback loops <span class="count" id="loopCount"></span></h2>
    <div class="hint">Click a loop to trace it. <span class="badge R">R</span> reinforcing (even # of &minus;, amplifies) &middot; <span class="badge B">B</span> balancing (odd # of &minus;, resists).</div>
    <div id="loops"></div>
    <h2>Selection</h2>
    <div id="detail" class="hint">Click a variable or a link to inspect it. In edit mode, click a link to flip its polarity &mdash; the loops re-classify automatically.</div>

    <h2 id="provHead" style="display:none">Sources &amp; search log</h2>
    <div id="prov" class="hint"></div>

    <div class="footer">Method: <em>Systems Tools for Complex Health Systems &mdash; A Guide to Creating Causal Loop Diagrams</em> (Columbia Mailman / Alliance for Health Policy and Systems Research, WHO). This diagram is a living model &mdash; revise it as understanding shifts.</div>
  </div>
</div>
<script>
const MODEL = __MODEL_JSON__;
const PROVENANCE = __PROVENANCE_JSON__;
const SVGNS="http://www.w3.org/2000/svg";
const COL={pos:"#1a6fc4",neg:"#c0392b",ink:"#1f2933"};

/* ---------- analysis (mirrors build_cld.py so live edits re-classify) ---------- */
function ek(a,b){return a+""+b;}
function analyse(model){
  const ids=model.variables.map(v=>v.id);
  const idx={}; model.edges.forEach(e=>idx[ek(e.from,e.to)]=e);
  const outd={},ind={}; ids.forEach(i=>{outd[i]=0;ind[i]=0;});
  model.edges.forEach(e=>{outd[e.from]++;ind[e.to]++;});
  const order={}; ids.forEach((n,i)=>order[n]=i);
  const succ={}; ids.forEach(n=>succ[n]=[]);
  model.edges.forEach(e=>{if(succ[e.from])succ[e.from].push(e.to);});
  const seen=new Set(),cyc=[],MAXLEN=12,MAXCYC=400;
  function canon(p){let k=0;for(let i=1;i<p.length;i++)if(order[p[i]]<order[p[k]])k=i;return p.slice(k).concat(p.slice(0,k));}
  function dfs(start,cur,path,onPath){
    if(cyc.length>=MAXCYC)return;
    for(const nx of succ[cur]){
      if(nx===start&&path.length>=2){const c=canon(path),key=c.join("");if(!seen.has(key)){seen.add(key);cyc.push(c);}}
      else if(!onPath.has(nx)&&order[nx]>order[start]&&path.length<MAXLEN){onPath.add(nx);dfs(start,nx,path.concat([nx]),onPath);onPath.delete(nx);}
    }
  }
  for(const s of ids){dfs(s,s,[s],new Set([s]));if(cyc.length>=MAXCYC)break;}
  cyc.sort((a,b)=>a.length-b.length||a.join().localeCompare(b.join()));
  let r=0,b=0;const loops=cyc.map(c=>{
    let neg=0;for(let i=0;i<c.length;i++){const e=idx[ek(c[i],c[(i+1)%c.length])];if(e&&e.polarity==="-")neg++;}
    const kind=neg%2===0?"reinforcing":"balancing";
    return {tag:kind==="reinforcing"?("R"+(++r)):("B"+(++b)),kind,neg,nodes:c};
  });
  return {outd,ind,loops};
}
function roleOf(id){
  if(id===MODEL.outcome_of_interest)return "oi";
  const o=deg.outd[id]||0,i=deg.ind[id]||0;
  return o>i?"driver":(i>o?"outcome":"inter");
}
const ROLEFILL={oi:"#f4a13c",driver:"#dbe9f7",outcome:"#f7e4dc",inter:"#eef2f6"};
const ROLESTROKE={oi:"#d98420",driver:"#9db8d2",outcome:"#d9a892",inter:"#c4d0da"};

/* ---------- node geometry ---------- */
const labelOf={}; MODEL.variables.forEach(v=>labelOf[v.id]=v.label||v.id);
function wrap(text,maxc){
  const words=text.split(/\s+/),lines=[];let cur="";
  for(const w of words){ if((cur+" "+w).trim().length>maxc && cur){lines.push(cur);cur=w;} else cur=(cur?cur+" ":"")+w; }
  if(cur)lines.push(cur); return lines.length?lines:[text];
}
const N={};   // id -> {x,y,w,h,lines}
MODEL.variables.forEach(v=>{
  const lines=wrap(v.label||v.id,17);
  const w=Math.max(60,Math.min(150,Math.max(...lines.map(l=>l.length))*6.4+18));
  const h=lines.length*13+14;
  N[v.id]={x:0,y:0,w,h,lines};
});

/* reciprocal edges get opposite curvature so both are visible */
const pairSeen=new Set();
MODEL.edges.forEach(e=>{
  const recip=MODEL.edges.some(o=>o.from===e.to&&o.to===e.from);
  e._curve = recip ? (e.from<e.to?1:-1) : 0;
});

/* ---------- layout ---------- */
let deg=analyse(MODEL);
function circleLayout(){
  const ids=MODEL.variables.map(v=>v.id),n=ids.length,R=Math.max(220,n*34);
  ids.forEach((id,i)=>{const a=2*Math.PI*i/n-Math.PI/2;N[id].x=R*Math.cos(a);N[id].y=R*Math.sin(a);});
}
function forceLayout(){
  const ids=MODEL.variables.map(v=>v.id),n=ids.length;
  const R=Math.max(200,n*30);
  ids.forEach((id,i)=>{const a=2*Math.PI*i/n;N[id].x=R*Math.cos(a)+(i%3-1)*8;N[id].y=R*Math.sin(a)+(i%2-.5)*8;});
  const k=Math.max(150,Math.min(230,900/Math.sqrt(n)));
  for(let it=0;it<420;it++){
    const disp={};ids.forEach(id=>disp[id]={x:0,y:0});
    for(let i=0;i<n;i++)for(let j=i+1;j<n;j++){
      const a=N[ids[i]],b=N[ids[j]];let dx=a.x-b.x,dy=a.y-b.y,d=Math.hypot(dx,dy)||.01;
      const rep=k*k/d; dx/=d;dy/=d;
      disp[ids[i]].x+=dx*rep;disp[ids[i]].y+=dy*rep;
      disp[ids[j]].x-=dx*rep;disp[ids[j]].y-=dy*rep;
    }
    MODEL.edges.forEach(e=>{
      const a=N[e.from],b=N[e.to];let dx=a.x-b.x,dy=a.y-b.y,d=Math.hypot(dx,dy)||.01;
      const att=d*d/k; const ux=dx/d,uy=dy/d;
      disp[e.from].x-=ux*att;disp[e.from].y-=uy*att;
      disp[e.to].x+=ux*att;disp[e.to].y+=uy*att;
    });
    const t=Math.max(4,40*(1-it/420));
    ids.forEach(id=>{const dp=disp[id],dl=Math.hypot(dp.x,dp.y)||.01;
      N[id].x+=dp.x/dl*Math.min(dl,t);N[id].y+=dp.y/dl*Math.min(dl,t);});
  }
}

/* ---------- SVG rendering ---------- */
const svg=document.getElementById("svg");
let T={x:0,y:0,k:1};
function applyT(){root.setAttribute("transform",`translate(${T.x},${T.y}) scale(${T.k})`);}
let root,edgeLayer,nodeLayer;
function defs(){
  const d=document.createElementNS(SVGNS,"defs");
  [["arrPos",COL.pos],["arrNeg",COL.neg],["arrHl",COL.ink]].forEach(([id,c])=>{
    const m=document.createElementNS(SVGNS,"marker");
    m.setAttribute("id",id);m.setAttribute("viewBox","0 0 10 10");m.setAttribute("refX","9");m.setAttribute("refY","5");
    m.setAttribute("markerWidth","7");m.setAttribute("markerHeight","7");m.setAttribute("orient","auto-start-reverse");
    const pa=document.createElementNS(SVGNS,"path");pa.setAttribute("d","M0,0 L10,5 L0,10 z");pa.setAttribute("fill",c);
    m.appendChild(pa);d.appendChild(m);
  });
  return d;
}
function border(node,tx,ty){ // point on node rect boundary toward (tx,ty)
  const dx=tx-node.x,dy=ty-node.y,hw=node.w/2+2,hh=node.h/2+2;
  if(dx===0&&dy===0)return {x:node.x,y:node.y};
  const fx=hw/Math.abs(dx||1e-6),fy=hh/Math.abs(dy||1e-6),f=Math.min(fx,fy);
  return {x:node.x+dx*f,y:node.y+dy*f};
}
function edgePath(e){
  const A=N[e.from],B=N[e.to];
  const s=border(A,B.x,B.y),t=border(B,A.x,A.y);
  const mx=(s.x+t.x)/2,my=(s.y+t.y)/2;
  let cx=mx,cy=my;
  if(e._curve){const dx=t.x-s.x,dy=t.y-s.y,len=Math.hypot(dx,dy)||1;const off=26*e._curve;cx=mx-dy/len*off;cy=my+dx/len*off;}
  return {d:`M${s.x},${s.y} Q${cx},${cy} ${t.x},${t.y}`,lx:.25*s.x+.5*cx+.25*t.x,ly:.25*s.y+.5*cy+.25*t.y};
}
const gEdges={},gLabels={},gNodes={};
function build(){
  svg.innerHTML="";
  root=document.createElementNS(SVGNS,"g");svg.appendChild(defs());svg.appendChild(root);
  edgeLayer=document.createElementNS(SVGNS,"g");nodeLayer=document.createElementNS(SVGNS,"g");
  root.appendChild(edgeLayer);root.appendChild(nodeLayer);
  MODEL.edges.forEach((e,i)=>{
    const g=document.createElementNS(SVGNS,"g");g.dataset.i=i;
    const p=document.createElementNS(SVGNS,"path");
    p.setAttribute("fill","none");p.setAttribute("stroke-width","2");p.style.cursor="pointer";
    const hit=document.createElementNS(SVGNS,"path");hit.setAttribute("fill","none");hit.setAttribute("stroke","transparent");hit.setAttribute("stroke-width","14");hit.style.cursor="pointer";
    const lb=document.createElementNS(SVGNS,"text");lb.setAttribute("font-size","14");lb.setAttribute("font-weight","bold");lb.setAttribute("text-anchor","middle");lb.setAttribute("dominant-baseline","central");
    const bg=document.createElementNS(SVGNS,"rect");bg.setAttribute("width","14");bg.setAttribute("height","14");bg.setAttribute("rx","3");bg.setAttribute("fill","#fff");
    g.appendChild(hit);g.appendChild(p);g.appendChild(bg);g.appendChild(lb);
    edgeLayer.appendChild(g);gEdges[i]={g,p,hit,lb,bg};
    const clk=()=>onEdge(i);hit.onclick=clk;p.onclick=clk;
  });
  MODEL.variables.forEach(v=>{
    const nd=N[v.id];
    const g=document.createElementNS(SVGNS,"g");g.style.cursor="grab";
    const r=document.createElementNS(SVGNS,"rect");r.setAttribute("rx","7");r.setAttribute("width",nd.w);r.setAttribute("height",nd.h);r.setAttribute("stroke-width","1.5");
    const tx=document.createElementNS(SVGNS,"text");tx.setAttribute("text-anchor","middle");tx.setAttribute("font-size","11");tx.setAttribute("fill",COL.ink);
    nd.lines.forEach((ln,i)=>{const ts=document.createElementNS(SVGNS,"tspan");ts.setAttribute("x",nd.w/2);ts.setAttribute("y",13+i*13);ts.textContent=ln;tx.appendChild(ts);});
    g.appendChild(r);g.appendChild(tx);nodeLayer.appendChild(g);
    gNodes[v.id]={g,r};
    nodeDrag(g,v.id);
    g.addEventListener("click",ev=>{if(!dragMoved)onNode(v.id);});
  });
  paint();
}
function paint(){
  MODEL.edges.forEach((e,i)=>{
    const ge=gEdges[i],{d,lx,ly}=edgePath(e);
    ge.p.setAttribute("d",d);ge.hit.setAttribute("d",d);
    const c=e.polarity==="-"?COL.neg:COL.pos;
    const contested=e.status==="contested";
    ge.p.setAttribute("stroke",c);
    ge.p.setAttribute("stroke-dasharray",e.delay?"6 4":(contested?"2 4":""));
    ge.p.setAttribute("opacity",contested?"0.6":"1");
    ge.p.setAttribute("marker-end",`url(#${e.polarity==="-"?"arrNeg":"arrPos"})`);
    ge.lb.setAttribute("x",lx);ge.lb.setAttribute("y",ly);ge.lb.setAttribute("fill",c);
    ge.lb.textContent=(e.polarity==="-"?"−":"+")+(contested?"?":"");
    const bw=contested?20:14;
    ge.bg.setAttribute("width",bw);ge.bg.setAttribute("x",lx-bw/2);ge.bg.setAttribute("y",ly-7);
  });
  MODEL.variables.forEach(v=>{
    const nd=N[v.id],gn=gNodes[v.id],role=roleOf(v.id);
    gn.g.setAttribute("transform",`translate(${nd.x-nd.w/2},${nd.y-nd.h/2})`);
    gn.r.setAttribute("fill",ROLEFILL[role]);gn.r.setAttribute("stroke",ROLESTROKE[role]);
  });
}
function fit(){
  const xs=[],ys=[];MODEL.variables.forEach(v=>{const n=N[v.id];xs.push(n.x-n.w/2,n.x+n.w/2);ys.push(n.y-n.h/2,n.y+n.h/2);});
  const minx=Math.min(...xs),maxx=Math.max(...xs),miny=Math.min(...ys),maxy=Math.max(...ys);
  const w=svg.clientWidth||1000,h=svg.clientHeight||700,pad=60;
  const k=Math.min((w-pad*2)/(maxx-minx||1),(h-pad*2)/(maxy-miny||1),1.4);
  T.k=k;T.x=w/2-(minx+maxx)/2*k;T.y=h/2-(miny+maxy)/2*k;applyT();
}

/* ---------- interaction ---------- */
let dragMoved=false;
function screenToWorld(cx,cy){const b=svg.getBoundingClientRect();return {x:(cx-b.left-T.x)/T.k,y:(cy-b.top-T.y)/T.k};}
function nodeDrag(g,id){
  let start=null;
  g.addEventListener("mousedown",ev=>{ev.stopPropagation();dragMoved=false;
    const w=screenToWorld(ev.clientX,ev.clientY);start={dx:N[id].x-w.x,dy:N[id].y-w.y};g.style.cursor="grabbing";
    function mv(e){const p=screenToWorld(e.clientX,e.clientY);N[id].x=p.x+start.dx;N[id].y=p.y+start.dy;dragMoved=true;paint();}
    function up(){window.removeEventListener("mousemove",mv);window.removeEventListener("mouseup",up);g.style.cursor="grab";setTimeout(()=>dragMoved=false,0);}
    window.addEventListener("mousemove",mv);window.addEventListener("mouseup",up);
  });
}
// pan + zoom on background
(function(){
  let pan=null;
  svg.addEventListener("mousedown",ev=>{if(ev.target===svg||ev.target===root){pan={x:ev.clientX-T.x,y:ev.clientY-T.y};svg.classList.add("grabbing");}});
  window.addEventListener("mousemove",ev=>{if(pan){T.x=ev.clientX-pan.x;T.y=ev.clientY-pan.y;applyT();}});
  window.addEventListener("mouseup",()=>{pan=null;svg.classList.remove("grabbing");});
  svg.addEventListener("wheel",ev=>{ev.preventDefault();const b=svg.getBoundingClientRect();const mx=ev.clientX-b.left,my=ev.clientY-b.top;
    const f=ev.deltaY<0?1.1:1/1.1;const nk=Math.max(.2,Math.min(3,T.k*f));
    T.x=mx-(mx-T.x)*(nk/T.k);T.y=my-(my-T.y)*(nk/T.k);T.k=nk;applyT();},{passive:false});
})();

/* ---------- panels ---------- */
let activeLoop=null;
function renderLoops(){
  const box=document.getElementById("loops");box.innerHTML="";
  const nr=deg.loops.filter(l=>l.kind==="reinforcing").length,nb=deg.loops.length-nr;
  document.getElementById("loopCount").textContent="("+nr+" R · "+nb+" B)";
  if(!deg.loops.length){box.innerHTML='<div class="hint">No closed feedback loops in the current model.</div>';return;}
  deg.loops.forEach(lp=>{
    const div=document.createElement("div");div.className="loop";
    const path=lp.nodes.map(n=>labelOf[n]).join(" → ")+" → "+labelOf[lp.nodes[0]];
    div.innerHTML='<span class="badge '+(lp.kind==="reinforcing"?"R":"B")+'">'+lp.tag+'</span>'+
      (lp.kind==="reinforcing"?"Reinforcing":"Balancing")+' <span class="count">('+lp.neg+" −)</span>"+
      '<div class="path">'+path+"</div>";
    div.onclick=()=>toggleLoop(lp,div);
    box.appendChild(div);
  });
}
function edgeIndexByPair(){const m={};MODEL.edges.forEach((e,i)=>m[ek(e.from,e.to)]=i);return m;}
function clearHl(){
  MODEL.edges.forEach((e,i)=>{gEdges[i].g.setAttribute("opacity","1");gEdges[i].p.setAttribute("stroke-width","2");});
  MODEL.variables.forEach(v=>{gNodes[v.id].g.setAttribute("opacity","1");gNodes[v.id].r.setAttribute("stroke-width","1.5");});
  document.querySelectorAll(".loop").forEach(d=>d.classList.remove("active"));activeLoop=null;
}
function toggleLoop(lp,div){
  if(activeLoop===lp.tag){clearHl();return;}
  clearHl();activeLoop=lp.tag;div.classList.add("active");
  const idx=edgeIndexByPair(),inLoop=new Set(),eset=new Set(lp.nodes);
  for(let i=0;i<lp.nodes.length;i++){const key=ek(lp.nodes[i],lp.nodes[(i+1)%lp.nodes.length]);if(idx[key]!=null)inLoop.add(idx[key]);}
  MODEL.edges.forEach((e,i)=>{if(!inLoop.has(i))gEdges[i].g.setAttribute("opacity","0.12");else gEdges[i].p.setAttribute("stroke-width","4");});
  MODEL.variables.forEach(v=>{if(!eset.has(v.id))gNodes[v.id].g.setAttribute("opacity","0.14");else gNodes[v.id].r.setAttribute("stroke-width","3");});
}
function onNode(id){
  const v=MODEL.variables.find(x=>x.id===id);const d=document.getElementById("detail");
  d.innerHTML="<strong>"+(v.label||id)+"</strong>"+(v.definition?'<div class="def">'+v.definition+"</div>":"")+
   (v.note?'<div class="def"><em>'+v.note+"</em></div>":"")+
   '<div class="def" style="margin-top:6px">arrows out: '+(deg.outd[id]||0)+" · in: "+(deg.ind[id]||0)+" · behaves as "+roleOf(id)+"</div>";
}
function onEdge(i){
  const e=MODEL.edges[i];
  if(editMode){e.polarity=e.polarity==="-"?"+":"-";recompute();}
  const d=document.getElementById("detail");
  d.innerHTML="<strong>"+labelOf[e.from]+" → "+labelOf[e.to]+"</strong>"+
   '<div class="def">polarity: '+e.polarity+(e.delay?" · delay":"")+(e.status?" · "+e.status:"")+"</div>"+
   (e.rationale?'<div class="def">'+e.rationale+"</div>":"")+
   (e.source?'<div class="def"><em>source: '+e.source+"</em></div>":"")+
   (editMode?'<div class="hint">Edit mode on — click the link again to flip polarity.</div>':"");
}
function recompute(){deg=analyse(MODEL);paint();renderLoops();if(activeLoop)clearHl();}

/* ---------- controls ---------- */
let editMode=false;
const bE=document.getElementById("btnEdit");
bE.onclick=()=>{editMode=!editMode;bE.textContent="Edit mode: "+(editMode?"on":"off");bE.classList.toggle("on",editMode);};
const bO=document.getElementById("btnOrganic"),bC=document.getElementById("btnCircle");
bO.onclick=()=>{bO.classList.add("on");bC.classList.remove("on");forceLayout();paint();fit();};
bC.onclick=()=>{bC.classList.add("on");bO.classList.remove("on");circleLayout();paint();fit();};
document.getElementById("btnFit").onclick=fit;
document.getElementById("btnJson").onclick=()=>{
  const blob=new Blob([JSON.stringify(MODEL,null,2)],{type:"application/json"});
  const a=document.createElement("a");a.href=URL.createObjectURL(blob);a.download="cld_model.json";a.click();
};
document.getElementById("btnPng").onclick=()=>{
  const xs=[],ys=[];MODEL.variables.forEach(v=>{const n=N[v.id];xs.push(n.x-n.w/2,n.x+n.w/2);ys.push(n.y-n.h/2,n.y+n.h/2);});
  const pad=40,minx=Math.min(...xs)-pad,miny=Math.min(...ys)-pad,w=Math.max(...xs)-minx+pad,h=Math.max(...ys)-miny+pad;
  const clone=root.cloneNode(true);clone.setAttribute("transform","");
  const s=document.createElementNS(SVGNS,"svg");s.setAttribute("xmlns",SVGNS);s.setAttribute("viewBox",`${minx} ${miny} ${w} ${h}`);s.setAttribute("width",w*2);s.setAttribute("height",h*2);
  s.appendChild(defs());s.appendChild(clone);
  const bgr=document.createElementNS(SVGNS,"rect");bgr.setAttribute("x",minx);bgr.setAttribute("y",miny);bgr.setAttribute("width",w);bgr.setAttribute("height",h);bgr.setAttribute("fill","#fff");s.insertBefore(bgr,s.firstChild);
  const str=new XMLSerializer().serializeToString(s);
  const img=new Image();img.onload=()=>{const cv=document.createElement("canvas");cv.width=w*2;cv.height=h*2;const cx=cv.getContext("2d");cx.drawImage(img,0,0);
    const a=document.createElement("a");a.href=cv.toDataURL("image/png");a.download="cld.png";a.click();};
  img.src="data:image/svg+xml;base64,"+btoa(unescape(encodeURIComponent(str)));
};

/* ---------- provenance / search log ---------- */
(function(){
  const p=PROVENANCE||{}; const el=document.getElementById("prov");
  const has=(p.inputs&&p.inputs.length)||(p.searches&&p.searches.length)||(p.excluded&&p.excluded.length);
  if(!has){ return; }
  document.getElementById("provHead").style.display="";
  const esc=s=>(s||"").replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;");
  let h="";
  h+='<div style="margin-bottom:4px">Mode: <strong>'+esc(MODEL.mode||"elicited")+"</strong>"+(p.generated?" · "+esc(p.generated):"")+"</div>";
  if(p.inputs&&p.inputs.length){
    h+='<div style="margin-top:6px;font-weight:600;color:#1f2933">Inputs included</div><ul style="margin:3px 0 0;padding-left:16px">';
    p.inputs.forEach(it=>{h+="<li>["+esc(it.type||"input")+"] "+esc(it.ref||"")+(it.included?" — "+esc(it.included):"")+"</li>";});
    h+="</ul>";
  }
  if(p.searches&&p.searches.length){
    h+='<div style="margin-top:6px;font-weight:600;color:#1f2933">Searches run</div><ul style="margin:3px 0 0;padding-left:16px">';
    p.searches.forEach(s=>{h+="<li>"+esc(s.tool||"search")+': &ldquo;'+esc(s.query||"")+"&rdquo;</li>";});
    h+="</ul>";
  }
  if(p.excluded&&p.excluded.length){
    h+='<div style="margin-top:6px;font-weight:600;color:#1f2933">Excluded / not done</div><ul style="margin:3px 0 0;padding-left:16px">';
    p.excluded.forEach(e=>{h+="<li>"+esc(e)+"</li>";});
    h+="</ul>";
  }
  if(p.corpus_notes){ h+='<div style="margin-top:6px;font-style:italic">'+esc(p.corpus_notes)+"</div>"; }
  el.innerHTML=h;
})();

/* ---------- go ---------- */
forceLayout();build();renderLoops();fit();
window.addEventListener("resize",fit);
</script>
</body>
</html>
"""


def to_html(model, analysis):
    title = model.get("issue", "Causal loop diagram")
    bits = []
    if model.get("reference_level"):
        bits.append(f"Reference level: {model['reference_level']}")
    if model.get("perspective"):
        bits.append(model["perspective"])
    if model.get("mode"):
        bits.append(model["mode"] + " · AI-drafted, validate before use")
    subtitle = " · ".join(bits) if bits else "Causal loop diagram"
    out = HTML_TEMPLATE
    out = out.replace("__TITLE__", html.escape(title))
    out = out.replace("__SUBTITLE__", html.escape(subtitle))
    out = out.replace("__MODEL_JSON__", json.dumps(model))
    out = out.replace("__PROVENANCE_JSON__", json.dumps(model.get("provenance") or {}))
    return out


# --------------------------------------------------------------------------- #
# CLI
# --------------------------------------------------------------------------- #

ALL_FORMATS = ["html", "report", "docx", "png", "log", "analysis", "mermaid", "dot", "vensim"]


def main():
    ap = argparse.ArgumentParser(description="Build CLD deliverables from a JSON model.")
    ap.add_argument("model", help="path to model JSON")
    ap.add_argument("--outdir", default=".", help="output directory")
    ap.add_argument("--name", default=None, help="basename for outputs (default: model filename)")
    ap.add_argument("--formats", default="all",
                    help="comma list of: " + ",".join(ALL_FORMATS) + " (default all)")
    args = ap.parse_args()

    model = load_model(args.model)
    analysis = analyse(model)

    os.makedirs(args.outdir, exist_ok=True)
    name = args.name or os.path.splitext(os.path.basename(args.model))[0]
    fmts = ALL_FORMATS if args.formats == "all" else [f.strip() for f in args.formats.split(",")]

    written = []

    def write(fn, text):
        p = os.path.join(args.outdir, fn)
        with open(p, "w", encoding="utf-8") as fh:
            fh.write(text)
        written.append(p)

    notes = []

    if "html" in fmts:
        write(f"{name}.html", to_html(model, analysis))
    if "report" in fmts:
        write(f"{name}_report.md", to_report(model, analysis))

    # A PNG of the diagram — emitted for "png", and also generated (into the
    # output dir) whenever the Word report needs an embedded image.
    png_path = os.path.join(args.outdir, f"{name}_diagram.png")
    need_png = ("png" in fmts) or ("docx" in fmts)
    have_png = False
    if need_png:
        if render_diagram_png(model, analysis, png_path) is not None:
            have_png = True
            if "png" in fmts:
                written.append(png_path)
        else:
            notes.append("PNG skipped: matplotlib not available (pip install matplotlib).")

    if "docx" in fmts:
        result = to_docx(model, analysis, os.path.join(args.outdir, f"{name}_report.docx"),
                         image_path=png_path if have_png else None)
        if result is not None:
            written.append(result)
            # if the PNG was only a means to the docx, don't leave it behind
            if have_png and "png" not in fmts and os.path.exists(png_path):
                os.remove(png_path)
        else:
            notes.append("Word report skipped: python-docx not available "
                         "(pip install python-docx). The Markdown report can be "
                         "converted with: pandoc NAME_report.md -o NAME_report.docx")

    if "log" in fmts:
        write(f"{name}_sources_log.md", to_sources_log(model))
    if "analysis" in fmts:
        write(f"{name}_analysis.json", json.dumps(analysis, indent=2))
    if "mermaid" in fmts:
        write(f"{name}.mmd", to_mermaid(model))
    if "dot" in fmts:
        write(f"{name}.dot", to_dot(model))
    if "vensim" in fmts:
        write(f"{name}.mdl", to_vensim(model))

    ls = analysis["loop_summary"]
    print(f"Model: {len(model['variables'])} variables, {len(model['edges'])} links")
    print(f"Loops: {ls['total']} total — {ls['reinforcing']} reinforcing, {ls['balancing']} balancing")
    if analysis["top_drivers"]:
        print("Top drivers:  " + ", ".join(d["label"] for d in analysis["top_drivers"][:4]))
    if analysis["top_outcomes"]:
        print("Top outcomes: " + ", ".join(o["label"] for o in analysis["top_outcomes"][:4]))
    print("Wrote:")
    for p in written:
        print("  " + p)
    for nt in notes:
        print("Note: " + nt)


if __name__ == "__main__":
    main()
