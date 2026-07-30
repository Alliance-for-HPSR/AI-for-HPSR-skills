#!/usr/bin/env python3
"""Build the Gate 3 adjudication packet: a triaged, time-boxed review set.

    python build_adjudication_packet.py DATA --text-col COL --coded CODED.json
        [--id-col COL]
        [--disagreements DISAGREEMENTS.json]   # from agreement.py
        [--drift DRIFT.json]                   # from verify_quotes.py --drift-flags
        [--proposals PROPOSALS.json]           # from the residual pass
        [--budget-min 15] [--out-md packet.md] [--out-json packet.json]

Nobody reviews a thousand coded units. This assembles the units most likely
to be wrong, caps the packet at a stated time budget, and writes it as a
markdown worksheet a person can work through and mark up.

Three queues, in priority order:
  1. disagreement  - the two codings of the subsample differed here
  2. drift-risk    - heuristics say the code may claim more than the text says
  3. proposals     - residual-pass candidates for new codes

The packet carries an ADVERSARIAL instruction. A reviewer asked to "check"
confirms; a reviewer asked to argue against the code actually reads it.

PROPOSALS.json: list of {"code", "rationale", "response_ids": [...]}.
"""
import argparse
import json

SECONDS_PER_UNIT = 45  # empirical: read the response, read the code, decide


def load(path):
    import pandas as pd
    if path.lower().endswith((".xlsx", ".xlsm")):
        return pd.read_excel(path)
    sep = "\t" if path.lower().endswith(".tsv") else ","
    return pd.read_csv(path, sep=sep, dtype=str, keep_default_na=False)


def jload(path, default):
    if not path:
        return default
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("data_file")
    ap.add_argument("--text-col", required=True)
    ap.add_argument("--id-col", default=None)
    ap.add_argument("--coded", required=True)
    ap.add_argument("--disagreements", default=None)
    ap.add_argument("--drift", default=None)
    ap.add_argument("--proposals", default=None)
    ap.add_argument("--budget-min", type=int, default=15)
    ap.add_argument("--out-md", default="06_adjudication/packet.md")
    ap.add_argument("--out-json", default="06_adjudication/packet.json")
    args = ap.parse_args()

    df = load(args.data_file)
    ids = df[args.id_col].astype(str) if args.id_col else df.index.astype(str)
    texts = {i: str(t) for i, t in zip(ids, df[args.text_col])}

    coded = jload(args.coded, [])
    by_id = {str(r["response_id"]): r for r in coded}

    dis = jload(args.disagreements, {})
    dis_q = dis.get("disagreement_queue", dis if isinstance(dis, list) else [])
    drift = jload(args.drift, {})
    drift_q = drift.get("queue", drift if isinstance(drift, list) else [])
    proposals = jload(args.proposals, [])

    cap = max(1, (args.budget_min * 60) // SECONDS_PER_UNIT)

    seen, items = set(), []
    for d in dis_q:
        rid = str(d["response_id"])
        if rid in seen or len(items) >= cap:
            break
        seen.add(rid)
        items.append({
            "queue": "disagreement", "response_id": rid,
            "response": texts.get(rid, ""),
            "coding_a": d.get("coding_a", []), "coding_b": d.get("coding_b", []),
            "why": "the two codings of this response differed",
        })
    for d in drift_q:
        rid = str(d["response_id"])
        if rid in seen or len(items) >= cap:
            break
        seen.add(rid)
        items.append({
            "queue": "drift-risk", "response_id": rid,
            "response": d.get("response") or texts.get(rid, ""),
            "codes": d.get("codes", []), "anchors": d.get("anchors", []),
            "why": "; ".join(d.get("reasons", [])),
        })

    packet = {
        "budget_minutes": args.budget_min,
        "cap_units": cap,
        "units_in_packet": len(items),
        "units_total_coded": len(coded),
        "coverage_pct": round(100 * len(items) / len(coded), 1) if coded else 0.0,
        "queues": {
            "disagreement": sum(1 for i in items if i["queue"] == "disagreement"),
            "drift_risk": sum(1 for i in items if i["queue"] == "drift-risk"),
            "proposals": len(proposals),
        },
        "items": items,
        "proposals": proposals,
        "outcome": {
            "human_units_reviewed": 0,
            "changes_made": [],
            "reviewed_by": None,
            "reviewed_on": None,
            "note": "Update after review. If the gate is skipped, leave at 0 "
                    "and report that number in the deliverables.",
        },
    }

    lines = [
        "# Gate 3 — coding adjudication packet",
        "",
        f"**{len(items)} units, about {args.budget_min} minutes.** "
        f"That is {packet['coverage_pct']}% of {len(coded)} coded units — the ones "
        "most likely to be wrong, not a random sample.",
        "",
        "## How to review this",
        "",
        "**Argue against the assigned code. Do not confirm it.** For each unit, "
        "the question is not *could this code apply?* but *does this response "
        "actually say that?* A reviewer who sets out to check finds nothing; a "
        "reviewer who sets out to disagree finds the errors.",
        "",
        "Mark each unit `KEEP`, `CHANGE TO <code>`, or `DROP`, and add a line of "
        "reasoning where it is not obvious. Partial reviews are fine and useful — "
        "whatever you do here becomes the validation sample, and the report will "
        "state how many units a person actually read.",
        "",
        "Two things automated checks could not do for you, which is why this "
        "packet exists: they cannot tell whether a code claims more than the "
        "response supports, and they cannot adjudicate between two defensible "
        "codings. Both need reading.",
        "",
    ]
    if not items:
        lines += ["_No units flagged. Note that this means the heuristics found "
                  "nothing, not that the coding is correct._", ""]

    cur = None
    for it in items:
        if it["queue"] != cur:
            cur = it["queue"]
            head = ("Disagreement queue — the two codings differed"
                    if cur == "disagreement"
                    else "Drift-risk queue — the code may overstate the response")
            lines += [f"## {head}", ""]
        lines += [f"### [{it['response_id']}]", "",
                  "> " + (it["response"] or "(empty)").replace("\n", "\n> "), ""]
        if it["queue"] == "disagreement":
            lines += [f"- Coding A: `{'`, `'.join(it['coding_a']) or '(none)'}`",
                      f"- Coding B: `{'`, `'.join(it['coding_b']) or '(none)'}`"]
        else:
            lines += [f"- Assigned: `{'`, `'.join(it['codes']) or '(none)'}`",
                      f"- Anchors: {' | '.join(it['anchors']) or '(none)'}"]
        lines += [f"- Flagged because: {it['why']}", "", "**Decision:** ______", ""]

    if proposals:
        lines += ["## Code proposals from the residual pass", "",
                  "These responses fit nothing in the approved codebook. Accept, "
                  "reject, or merge each proposal.", ""]
        for p in proposals:
            lines += [f"### Proposed: `{p.get('code')}`", "",
                      p.get("rationale", ""), "",
                      f"Would apply to: {', '.join(str(x) for x in p.get('response_ids', []))}",
                      "", "**Decision:** ______", ""]

    lines += ["---", "",
              "After review, record the number of units read and what changed. "
              "That number is the external validation evidence for this analysis "
              "— the pipeline's own internal consistency is not."]

    import os
    for path, content in ((args.out_md, "\n".join(lines)),
                          (args.out_json, json.dumps(packet, indent=2, ensure_ascii=False))):
        d = os.path.dirname(path)
        if d:
            os.makedirs(d, exist_ok=True)
        open(path, "w", encoding="utf-8").write(content)

    print(json.dumps({k: v for k, v in packet.items() if k not in ("items", "proposals")},
                     indent=2))
    print(f"\nwrote {args.out_md} and {args.out_json}")


if __name__ == "__main__":
    main()
