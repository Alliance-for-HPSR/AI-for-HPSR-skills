#!/usr/bin/env python3
"""Compare two codings of the same subsample.

    python agreement.py CODED_A.json CODED_B.json [--out disagreements.json]

Each file: JSON list of {"response_id": "...", "codes": ["code1", ...]}.

PRIMARY OUTPUT: the disagreement queue — every response the two codings
assigned differently, with what each said. Disagreements are not noise to be
averaged away; they mark the passages that need human judgement, and they are
the input to Gate 3.

SECONDARY OUTPUT: agreement statistics. These belong in the methods note, and
they must be described there as a RELIABILITY figure. High agreement does not
mean the coding is right: two coders drawing on the same model share blind
spots and can agree while being consistently wrong. Validity requires evidence
external to the model — a person reading the source text.
"""
import argparse
import json
import sys


def load(path):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    return {str(d["response_id"]): set(d.get("codes", []) or []) for d in data}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("coded_a")
    ap.add_argument("coded_b")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    a, b = load(args.coded_a), load(args.coded_b)
    shared = sorted(set(a) & set(b))
    if not shared:
        print(json.dumps({"error": "no shared response_ids"}))
        sys.exit(1)

    # --- primary: the disagreement queue
    disagreements = []
    for r in shared:
        if a[r] != b[r]:
            disagreements.append({
                "response_id": r,
                "coding_a": sorted(a[r]),
                "coding_b": sorted(b[r]),
                "agreed_on": sorted(a[r] & b[r]),
                "only_a": sorted(a[r] - b[r]),
                "only_b": sorted(b[r] - a[r]),
            })
    disagreements.sort(key=lambda d: -(len(d["only_a"]) + len(d["only_b"])))

    # --- secondary: statistics
    codes = sorted({c for r in shared for c in a[r] | b[r]})
    per_code = {}
    for c in codes:
        both = sum(1 for r in shared if c in a[r] and c in b[r])
        only_a = sum(1 for r in shared if c in a[r] and c not in b[r])
        only_b = sum(1 for r in shared if c not in a[r] and c in b[r])
        neither = len(shared) - both - only_a - only_b
        denom = 2 * both + only_a + only_b
        pa = (2 * both / denom) if denom else None
        per_code[c] = {
            "n_a": both + only_a,
            "n_b": both + only_b,
            "percent_agreement": round((both + neither) / len(shared), 3),
            "positive_agreement": round(pa, 3) if pa is not None else None,
        }

    jaccards = []
    for r in shared:
        u = a[r] | b[r]
        jaccards.append(len(a[r] & b[r]) / len(u) if u else 1.0)

    report = {
        "shared_responses": len(shared),
        "n_disagreements": len(disagreements),
        "disagreement_rate": round(len(disagreements) / len(shared), 3),
        "disagreement_queue": disagreements,
        "statistics": {
            "mean_response_jaccard": round(sum(jaccards) / len(jaccards), 3),
            "per_code": per_code,
        },
        "how_to_report": (
            "Send disagreement_queue to Gate 3 for human adjudication. Put the "
            "statistics in the methods note and call them a reliability check. "
            "percent_agreement is inflated for rare codes; use "
            "positive_agreement there. positive_agreement < 0.5 means "
            "unreliable-as-coded, not wrong. Never describe any of these "
            "figures as validation."
        ),
    }
    js = json.dumps(report, indent=2, ensure_ascii=False)
    print(js)
    if args.out:
        open(args.out, "w", encoding="utf-8").write(js)


if __name__ == "__main__":
    main()
