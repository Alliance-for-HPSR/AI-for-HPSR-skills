#!/usr/bin/env python3
"""
merge.py — combine and dedupe records from multiple sources (Europe PMC +
OpenAlex) into one screening set, and report coverage transparency.

Dedupe key priority: normalized DOI -> PMID -> normalized title. When the same
work appears in more than one source, the records are merged: provenance is
unioned (so you can say "found in both" vs "unique to OpenAlex"), the richest
abstract is kept, and the best available read route is chosen.

It also emits a `coverage` block — per-source counts, overlap, and how many
studies each source contributed that the other missed. That block is the
evidence for the report's coverage statement and search appendix.

Read route per merged record:
  epmc_fulltext  — has a PMCID; free full text via Europe PMC fullTextXML
  oa_url         — open access elsewhere (OpenAlex/Unpaywall link; may need
                   manual/agent retrieval — not always machine-readable)
  abstract_only  — abstract available, no retrievable full text
  metadata_only  — nothing readable to screen on

Usage
-----
  python merge.py epmc_hits.json openalex_hits.json --out merged.json
  # then feed merged.json's OA records to epmc.py batch for full text.
"""
import argparse
import json
import re
import sys


def _load(path):
    with open(path) as fh:
        data = json.load(fh)
    return data.get("records", data) if isinstance(data, dict) else data


def _norm_doi(doi):
    if not doi:
        return None
    return re.sub(r"^https?://doi\.org/", "", doi).lower().strip() or None


def _norm_title(t):
    return re.sub(r"[^a-z0-9]+", " ", (t or "").lower()).strip()


def _provenance(rec):
    if rec.get("sources"):
        return list(rec["sources"])
    return ["OpenAlex"] if rec.get("source") == "OpenAlex" else ["Europe PMC"]


def _key(rec):
    d = _norm_doi(rec.get("doi"))
    if d:
        return ("doi", d)
    if rec.get("pmid"):
        return ("pmid", str(rec["pmid"]))
    t = _norm_title(rec.get("title"))
    return ("title", t) if t else ("id", rec.get("id"))


def _read_route(rec):
    if rec.get("pmcid"):
        return "epmc_fulltext"
    if rec.get("oa_url"):
        return "oa_url"
    if rec.get("abstract"):
        return "abstract_only"
    return "metadata_only"


def _merge_two(a, b):
    """Merge b into a (a wins on scalars unless empty); union provenance."""
    out = dict(a)
    for k, v in b.items():
        if k == "sources":
            continue
        if not out.get(k) and v:
            out[k] = v
    # prefer the longer abstract
    if len((b.get("abstract") or "")) > len((out.get("abstract") or "")):
        out["abstract"] = b["abstract"]
    # keep the max citation count
    out["cited_by"] = max(a.get("cited_by") or 0, b.get("cited_by") or 0)
    out["sources"] = sorted(set(_provenance(a)) | set(_provenance(b)))
    return out


def merge(files):
    clusters = {}
    per_source_total = {}
    for path in files:
        for rec in _load(path):
            for s in _provenance(rec):
                per_source_total[s] = per_source_total.get(s, 0) + 1
            rec = dict(rec)
            rec["sources"] = _provenance(rec)
            k = _key(rec)
            clusters[k] = _merge_two(clusters[k], rec) if k in clusters else rec

    records = list(clusters.values())
    for r in records:
        r["read_route"] = _read_route(r)

    # coverage transparency
    sources = sorted(per_source_total)
    unique_to = {s: 0 for s in sources}
    overlap = 0
    for r in records:
        if len(r["sources"]) == 1:
            unique_to[r["sources"][0]] = unique_to.get(r["sources"][0], 0) + 1
        else:
            overlap += 1
    route_counts = {}
    for r in records:
        route_counts[r["read_route"]] = route_counts.get(r["read_route"], 0) + 1

    coverage = {
        "records_per_source_before_dedupe": per_source_total,
        "total_unique_after_dedupe": len(records),
        "in_multiple_sources": overlap,
        "unique_to_source": unique_to,
        "read_route_counts": route_counts,
    }
    return {"count": len(records), "coverage": coverage, "records": records}


def main():
    ap = argparse.ArgumentParser(description="Merge/dedupe multi-source records")
    ap.add_argument("files", nargs="+", help="JSON files from epmc.py / openalex.py")
    ap.add_argument("--out")
    args = ap.parse_args()
    result = merge(args.files)
    fh = open(args.out, "w") if args.out else sys.stdout
    try:
        json.dump(result, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    finally:
        if args.out:
            fh.close()
    # brief human summary to stderr
    c = result["coverage"]
    sys.stderr.write(
        f"[merge] {c['total_unique_after_dedupe']} unique; "
        f"in both: {c['in_multiple_sources']}; "
        f"unique: {c['unique_to_source']}; routes: {c['read_route_counts']}\n"
    )


if __name__ == "__main__":
    main()
