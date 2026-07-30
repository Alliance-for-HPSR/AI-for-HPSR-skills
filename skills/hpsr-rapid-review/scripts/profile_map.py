#!/usr/bin/env python3
"""
profile_map.py — deterministic evidence map from a merged record set.

Replaces hand-rolled profiling at the mapping stage (Gate 2). Given merge.py
output, it reports counts by year, publication type, source provenance, read
route, and open-access availability, and lists the priority reviews/syntheses —
the artefact the user reviews before the review narrows its focus.

Usage
-----
  python profile_map.py merged.json --out map.json
"""
import argparse
import json
import re
import sys
from collections import Counter

_REVIEW = re.compile(r"review|meta-analysis|synthesis|umbrella|scoping", re.I)


def is_priority(r):
    types = " ".join(r.get("pub_types") or []).lower()
    title = (r.get("title") or "").lower()
    return bool(_REVIEW.search(types) or _REVIEW.search(title))


def profile(merged):
    recs = merged.get("records", merged) if isinstance(merged, dict) else merged
    years = Counter(r.get("year") for r in recs if r.get("year"))
    types = Counter()
    for r in recs:
        for t in (r.get("pub_types") or []):
            if t:
                types[t.lower()] += 1
    provenance = Counter()
    for r in recs:
        srcs = r.get("sources") or (["OpenAlex"] if r.get("source") == "OpenAlex" else ["Europe PMC"])
        provenance["+".join(sorted(srcs))] += 1
    routes = Counter(r.get("read_route") or ("epmc_fulltext" if r.get("has_fulltext")
                     else "abstract_only") for r in recs)
    prio = sorted([r for r in recs if is_priority(r)],
                  key=lambda r: -(r.get("cited_by") or 0))
    ys = [int(y) for y in years if str(y).isdigit()]
    return {
        "total_records": len(recs),
        "year_range": [min(ys), max(ys)] if ys else None,
        "by_year": dict(sorted(years.items())),
        "top_publication_types": types.most_common(8),
        "source_provenance": dict(provenance),
        "read_routes": dict(routes),
        "priority_reviews_count": len(prio),
        "priority_reviews": [
            {"id": r.get("pmcid") or r.get("pmid") or r.get("id"),
             "year": r.get("year"), "cited_by": r.get("cited_by"),
             "read_route": r.get("read_route"),
             "title": (r.get("title") or "")[:100]}
            for r in prio[:25]
        ],
    }


def main():
    ap = argparse.ArgumentParser(description="Profile a merged evidence set")
    ap.add_argument("merged")
    ap.add_argument("--out")
    args = ap.parse_args()
    with open(args.merged) as fh:
        merged = json.load(fh)
    m = profile(merged)
    if args.out:
        with open(args.out, "w") as fh:
            json.dump(m, fh, indent=2)
    else:
        print(json.dumps(m, indent=2))
    sys.stderr.write(
        f"[map] {m['total_records']} records | years {m['year_range']} | "
        f"{m['priority_reviews_count']} priority reviews | provenance {m['source_provenance']}\n"
    )


if __name__ == "__main__":
    main()
