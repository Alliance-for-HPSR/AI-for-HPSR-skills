#!/usr/bin/env python3
"""
snowball.py — citation chasing over the OpenAlex graph.

Systematic reviews snowball: from the included studies, follow references
(backward) and citing works (forward) to catch relevant studies that keyword
search missed. For an AI this is cheap and high-recall, so it's on by default for
included sets. Output normalizes to the standard schema and feeds back into
merge -> screening like any other source (deduped against what you already have).

Keyless OpenAlex (reuses openalex.py). Seeds are resolved by DOI or OpenAlex ID.

Usage
-----
  python snowball.py included.json --direction both --max-forward 30 --out snowball.json
  python snowball.py included.json --direction backward --out back.json
"""
import argparse
import json
import sys

import openalex  # reuse _get / _slim / keyless plumbing


def _load(path):
    with open(path) as fh:
        data = json.load(fh)
    return data.get("records", data) if isinstance(data, dict) else data


def _batch(ids, n=50):
    for i in range(0, len(ids), n):
        yield ids[i:i + n]


def resolve_seeds(seeds):
    """Return the OpenAlex work objects for seeds (by DOI, else OpenAlex id)."""
    dois = [s["doi"] for s in seeds if s.get("doi")]
    oa_ids = [s["id"] for s in seeds if str(s.get("id", "")).startswith("W")]
    works = {}
    for chunk in _batch(dois):
        filt = "doi:" + "|".join(chunk)
        data = openalex._get({"filter": filt, "per-page": "50"})
        for w in data.get("results", []):
            works[w["id"]] = w
    for chunk in _batch(oa_ids):
        filt = "openalex_id:" + "|".join(chunk)
        data = openalex._get({"filter": filt, "per-page": "50"})
        for w in data.get("results", []):
            works[w["id"]] = w
    return list(works.values())


def backward(seed_works):
    """Fetch the works referenced by the seeds."""
    ref_ids = []
    for w in seed_works:
        ref_ids.extend(w.get("referenced_works", []) or [])
    ref_ids = list(dict.fromkeys(ref_ids))          # dedupe, keep order
    out = []
    for chunk in _batch(ref_ids):
        filt = "openalex_id:" + "|".join(i.split("/")[-1] for i in chunk)
        data = openalex._get({"filter": filt, "per-page": "50"})
        for w in data.get("results", []):
            r = openalex._slim(w)
            r["snowball"] = "backward"
            out.append(r)
    return out


def forward(seed_works, max_per_seed=30):
    """Fetch works that cite each seed (most-cited first)."""
    out = []
    for w in seed_works:
        wid = w["id"].split("/")[-1]
        data = openalex._get({"filter": f"cites:{wid}", "per-page": str(min(max_per_seed, 200)),
                              "sort": "cited_by_count:desc"})
        for cw in data.get("results", [])[:max_per_seed]:
            r = openalex._slim(cw)
            r["snowball"] = "forward"
            out.append(r)
    return out


def snowball(seeds, direction="both", max_per_seed=30):
    seed_works = resolve_seeds(seeds)
    recs = []
    if direction in ("backward", "both"):
        recs += backward(seed_works)
    if direction in ("forward", "both"):
        recs += forward(seed_works, max_per_seed)
    # dedupe by id/doi, and drop anything already in the seed set
    seed_keys = {s.get("doi") for s in seeds} | {s.get("id") for s in seeds}
    seen, uniq = set(), []
    for r in recs:
        key = r.get("doi") or r.get("id")
        if key in seed_keys or key in seen:
            continue
        seen.add(key)
        uniq.append(r)
    return {"seeds_resolved": len(seed_works), "direction": direction,
            "count": len(uniq), "records": uniq}


def main():
    ap = argparse.ArgumentParser(description="Citation snowballing via OpenAlex")
    ap.add_argument("seeds")
    ap.add_argument("--direction", choices=["backward", "forward", "both"], default="both")
    ap.add_argument("--max-forward", type=int, default=30, dest="max_per_seed")
    ap.add_argument("--out")
    args = ap.parse_args()
    result = snowball(_load(args.seeds), direction=args.direction, max_per_seed=args.max_per_seed)
    payload = json.dumps(result, ensure_ascii=False, indent=2)
    if args.out:
        with open(args.out, "w") as fh:
            fh.write(payload + "\n")
    else:
        print(payload)
    sys.stderr.write(f"[snowball] {result['seeds_resolved']} seeds -> "
                     f"{result['count']} new candidates ({args.direction})\n")


if __name__ == "__main__":
    main()
