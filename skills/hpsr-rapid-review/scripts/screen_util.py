#!/usr/bin/env python3
"""
screen_util.py — deterministic scaffolding for auditable screening.

The *judgement* in screening is done by Claude following
references/screening-protocol.md. This script does only the mechanical,
reproducible parts around it:

  two passes  -> inter-pass agreement + Cohen's kappa, the disagreement set
                 (what the arbiter/human must look at), and a seeded random
                 verification sample of the agreements (what the human spot-
                 checks). Low-confidence agreements are pulled into review too.
  one pass    -> a seeded verification sample + all low-confidence / unclear
                 records for human check (the single-reviewer-with-verification
                 mode the WHO guide sanctions for rapid reviews).

Decision records are JSON: a list (or {"records":[...]}) of objects with at
least {"id": ..., "decision": "include|exclude|unclear", "confidence":
"high|medium|low"}. Extra fields (criterion, evidence, read_level) are ignored
here but should be kept for the audit trail.

Usage
-----
  python screen_util.py passA.json passB.json --seed 42 --sample-frac 0.15 --out screening.json
  python screen_util.py single_pass.json --seed 42 --sample-frac 0.20 --out screening.json
"""
import argparse
import json
import random
import sys

_CANON = {
    "include": "include", "in": "include", "yes": "include", "y": "include",
    "exclude": "exclude", "out": "exclude", "no": "exclude", "n": "exclude",
    "unclear": "unclear", "maybe": "unclear", "unsure": "unclear", "": "unclear",
}


def _load(path):
    with open(path) as fh:
        data = json.load(fh)
    recs = data.get("records", data) if isinstance(data, dict) else data
    out = {}
    for r in recs:
        rid = str(r.get("id"))
        out[rid] = {
            "id": rid,
            "decision": _CANON.get(str(r.get("decision", "")).strip().lower(), "unclear"),
            "confidence": str(r.get("confidence", "medium")).strip().lower(),
        }
    return out


def cohen_kappa(labels_a, labels_b):
    """Cohen's kappa over paired categorical labels."""
    n = len(labels_a)
    if n == 0:
        return None
    cats = sorted(set(labels_a) | set(labels_b))
    po = sum(1 for a, b in zip(labels_a, labels_b) if a == b) / n
    pa = {c: labels_a.count(c) / n for c in cats}
    pb = {c: labels_b.count(c) / n for c in cats}
    pe = sum(pa[c] * pb[c] for c in cats)
    if pe >= 1.0:
        return 1.0 if po >= 1.0 else 0.0
    return round((po - pe) / (1 - pe), 3)


def _low_conf(rec):
    return rec["confidence"] in ("low", "unclear") or rec["decision"] == "unclear"


def dual(pa, pb, seed, sample_frac):
    ids = sorted(set(pa) & set(pb))
    only_a = sorted(set(pa) - set(pb))
    only_b = sorted(set(pb) - set(pa))
    la = [pa[i]["decision"] for i in ids]
    lb = [pb[i]["decision"] for i in ids]
    agree = [i for i in ids if pa[i]["decision"] == pb[i]["decision"]]
    disagree = [i for i in ids if pa[i]["decision"] != pb[i]["decision"]]
    # agreements that are still shaky (either pass low-confidence) -> human review
    shaky_agree = [i for i in agree if _low_conf(pa[i]) or _low_conf(pb[i])]

    rng = random.Random(seed)
    confident_agree = [i for i in agree if i not in shaky_agree]
    k = max(1, round(len(confident_agree) * sample_frac)) if confident_agree else 0
    verify_sample = sorted(rng.sample(confident_agree, min(k, len(confident_agree))))

    to_arbiter = sorted(set(disagree))              # arbiter adjudicates these
    to_human = sorted(set(disagree) | set(shaky_agree) | set(verify_sample))
    return {
        "mode": "dual",
        "n_compared": len(ids),
        "records_only_in_pass_A": only_a,
        "records_only_in_pass_B": only_b,
        "raw_agreement": round(len(agree) / len(ids), 3) if ids else None,
        "cohen_kappa": cohen_kappa(la, lb),
        "n_disagree": len(disagree),
        "to_arbiter": to_arbiter,
        "shaky_agreements": shaky_agree,
        "verification_sample": verify_sample,
        "to_human_total": to_human,
        "note": "Kappa reassures only if the two passes were genuinely "
                "differentiated (framing / information / model). Identical "
                "passes inflate agreement without adding independence.",
    }


def single(pa, seed, sample_frac):
    ids = sorted(pa)
    low = [i for i in ids if _low_conf(pa[i])]
    confident = [i for i in ids if i not in low]
    rng = random.Random(seed)
    k = max(1, round(len(confident) * sample_frac)) if confident else 0
    verify_sample = sorted(rng.sample(confident, min(k, len(confident))))
    return {
        "mode": "single",
        "n": len(ids),
        "low_confidence_or_unclear": low,
        "verification_sample": verify_sample,
        "to_human_total": sorted(set(low) | set(verify_sample)),
        "note": "Single-reviewer-with-verification: human checks all low-conf / "
                "unclear plus a random sample of confident calls.",
    }


def main():
    ap = argparse.ArgumentParser(description="Screening agreement / sampling helper")
    ap.add_argument("passes", nargs="+", help="one JSON (single) or two JSONs (dual)")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--sample-frac", type=float, default=0.15)
    ap.add_argument("--out")
    args = ap.parse_args()

    if len(args.passes) == 1:
        result = single(_load(args.passes[0]), args.seed, args.sample_frac)
    elif len(args.passes) == 2:
        result = dual(_load(args.passes[0]), _load(args.passes[1]),
                      args.seed, args.sample_frac)
    else:
        sys.exit("Provide one JSON (single-pass) or two JSONs (dual-pass).")

    fh = open(args.out, "w") if args.out else sys.stdout
    try:
        json.dump(result, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    finally:
        if args.out:
            fh.close()
    if result["mode"] == "dual":
        sys.stderr.write(
            f"[screen] compared {result['n_compared']}: agreement "
            f"{result['raw_agreement']}, kappa {result['cohen_kappa']}, "
            f"{result['n_disagree']} to arbiter, "
            f"{len(result['to_human_total'])} to human.\n"
        )
    else:
        sys.stderr.write(
            f"[screen] {result['n']} records; "
            f"{len(result['to_human_total'])} to human "
            f"({len(result['low_confidence_or_unclear'])} low-conf + sample).\n"
        )


if __name__ == "__main__":
    main()
