#!/usr/bin/env python3
"""
verify.py — draw a seeded, confidence-stratified verification sample.

AI outputs need spot-checking, not trust. This selects *which* items to re-check
at each step — extractions, screening decisions, or synthesis claims — so
verification is systematic and reproducible rather than ad hoc. The re-check
itself (re-opening the source and confirming the value/claim) is done against the
source; this tool picks the sample and records the result structure.

Sampling: stratify by a confidence field; take a fraction of each stratum with a
floor, and **always include every low-confidence / ambiguous item** (those are
where errors concentrate). Seeded, so the same review reproduces the same sample.

Usage
-----
  python verify.py sample extraction.json --field confidence --frac 0.2 --seed 42 --out to_verify.json
  python verify.py sample screening_log.json --field decision --frac 0.15 --out to_verify.json
"""
import argparse
import json
import math
import random
import sys

# strata (case-insensitive substrings) that are always checked in full
ALWAYS = ("low", "very low", "ambiguous", "unclear", "uncertain")


def _load(path):
    with open(path) as fh:
        data = json.load(fh)
    return data.get("records", data) if isinstance(data, dict) else data


def sample(records, field="confidence", frac=0.2, min_per_stratum=3, seed=42):
    rng = random.Random(seed)
    indexed = list(enumerate(records))
    strata = {}
    for i, r in indexed:
        key = str(r.get(field, "unspecified")).strip().lower()
        strata.setdefault(key, []).append((i, r))

    picked, summary = [], {}
    for key, items in strata.items():
        if any(a in key for a in ALWAYS):        # check all low-confidence/ambiguous
            chosen = items
        else:
            n = max(min_per_stratum, math.ceil(frac * len(items)))
            n = min(n, len(items))
            chosen = rng.sample(items, n)
        summary[key] = {"in_stratum": len(items), "sampled": len(chosen)}
        picked.extend(chosen)

    picked.sort(key=lambda t: t[0])
    return {
        "field": field, "frac": frac, "seed": seed,
        "total": len(records), "sampled": len(picked),
        "strata": summary,
        "to_verify": [{"index": i,
                       "id": r.get("id") or r.get("pmid") or r.get("pmcid"),
                       "record": r,
                       "verified": None,          # fill: true / false on re-check
                       "note": ""} for i, r in picked],
    }


def main():
    ap = argparse.ArgumentParser(description="Verification sampler")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("sample")
    s.add_argument("infile")
    s.add_argument("--field", default="confidence")
    s.add_argument("--frac", type=float, default=0.2)
    s.add_argument("--min", type=int, default=3, dest="min_per_stratum")
    s.add_argument("--seed", type=int, default=42)
    s.add_argument("--out")
    args = ap.parse_args()

    if args.cmd == "sample":
        out = sample(_load(args.infile), field=args.field, frac=args.frac,
                     min_per_stratum=args.min_per_stratum, seed=args.seed)
        payload = json.dumps(out, ensure_ascii=False, indent=2)
        if args.out:
            with open(args.out, "w") as fh:
                fh.write(payload + "\n")
        else:
            print(payload)
        sys.stderr.write(
            f"[verify] {out['sampled']}/{out['total']} sampled for check "
            f"across {len(out['strata'])} strata (seed {out['seed']})\n")


if __name__ == "__main__":
    main()
