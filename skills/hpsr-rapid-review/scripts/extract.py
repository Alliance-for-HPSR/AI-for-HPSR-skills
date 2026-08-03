#!/usr/bin/env python3
"""
extract.py — serialize a structured extraction into a CSV (and optional table).

The *judgement* — reading each included study and pulling the values — is done
by Claude following references/extraction.md, one record per study with each
value source-backed (quote/location) and a confidence. This script just turns
that extraction JSON into a tidy per-article CSV (the artefact reviewers asked
for: "what was pulled from each article"), and can render the same as a markdown
table for the report's evidence section.

For an effect-size review the key columns are commodity, setting, tax_instrument,
outcome, and **effect_size** — quantify, don't say "varies".

Extraction record (per study):
  {"id","first_author","year","source_type","design","commodity","setting",
   "tax_instrument","outcome","effect_size","pass_through","direction",
   "read_level","confidence","source_location","notes"}

Usage
-----
  python extract.py extraction.json --out extraction.csv
  python extract.py extraction.json --format md --out evidence_table.md
"""
import argparse
import csv
import io
import json
import sys

FIELDS = ["id", "first_author", "year", "source_type", "design", "population",
          "setting", "intervention", "comparator", "outcome", "effect_size",
          "direction", "read_level", "link", "confidence", "source_location", "notes"]


def best_link(r):
    """Best resolvable URL for a record: DOI -> PMC -> PubMed -> source URL."""
    if r.get("link"):
        return r["link"]
    if r.get("doi"):
        return f"https://doi.org/{r['doi']}"
    if r.get("pmcid"):
        return f"https://www.ncbi.nlm.nih.gov/pmc/articles/{r['pmcid']}/"
    if r.get("pmid"):
        return f"https://pubmed.ncbi.nlm.nih.gov/{r['pmid']}/"
    if r.get("oa_url"):
        return r["oa_url"]
    i = str(r.get("id") or "")
    if i.startswith("PMC"):
        return f"https://www.ncbi.nlm.nih.gov/pmc/articles/{i}/"
    if i.startswith("W"):
        return f"https://openalex.org/{i}"
    if i.isdigit():
        return f"https://pubmed.ncbi.nlm.nih.gov/{i}/"
    return "no persistent link available"


def _load(path):
    with open(path) as fh:
        data = json.load(fh)
    return data.get("records", data) if isinstance(data, dict) else data


def to_csv(records):
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=FIELDS, extrasaction="ignore")
    w.writeheader()
    for r in records:
        row = {k: r.get(k, "not reported") for k in FIELDS}
        row["link"] = best_link(r)          # always a resolvable link (or explicit none)
        for k, v in row.items():
            if v is None or v == "":
                row[k] = "not reported"
        w.writerow(row)
    return buf.getvalue()


def to_md(records, cols=None):
    cols = cols or ["first_author", "year", "design", "setting",
                    "intervention", "outcome", "effect_size", "read_level", "link", "confidence"]
    head = "| " + " | ".join(cols) + " |"
    sep = "| " + " | ".join("---" for _ in cols) + " |"
    rows = [head, sep]
    for r in records:
        rows.append("| " + " | ".join(str(r.get(c, "—") or "—") for c in cols) + " |")
    return "\n".join(rows)


def main():
    ap = argparse.ArgumentParser(description="Serialize structured extraction to CSV / table")
    ap.add_argument("infile")
    ap.add_argument("--format", choices=["csv", "md"], default="csv")
    ap.add_argument("--out")
    args = ap.parse_args()
    recs = _load(args.infile)
    out = to_csv(recs) if args.format == "csv" else to_md(recs)
    if args.out:
        with open(args.out, "w", newline="") as fh:
            fh.write(out)
        sys.stderr.write(f"[extract] wrote {args.out} ({len(recs)} studies)\n")
    else:
        sys.stdout.write(out)


if __name__ == "__main__":
    main()
