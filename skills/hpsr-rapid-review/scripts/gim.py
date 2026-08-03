#!/usr/bin/env python3
"""
gim.py — Global Index Medicus helper (query builder + normalizer).

GIM has no open API (its portal is bot-shielded), so this script does NOT search.
It (a) builds GIM-syntax queries you run via Claude-in-Chrome or on the GIM site,
and (b) normalizes the records you get back (Chrome-extracted or exported) into
the standard schema so they merge/screen/extract with the other sources. See
references/gim.md.

Subcommands
-----------
  queries    Build tw:() GIM-syntax search strings from plain concepts.
  normalize  Coerce GIM result rows (JSON) into the standard record schema.

Examples
--------
  python gim.py queries "community health worker" "retention" "Africa"
  python gim.py normalize gim_results.json --out gim.json
"""
import argparse
import json
import re
import sys

PORTAL = "https://search.bvsalud.org/gim/"
REGIONS = {  # for reference / site-scoped fallback
    "AIM": "African Index Medicus", "LILACS": "Latin America & Caribbean",
    "IMEMR": "Eastern Mediterranean", "IMSEAR": "South-East Asia",
    "WPRIM": "Western Pacific",
}


def build_queries(concepts):
    """GIM Text-Words syntax: phrases in straight quotes, AND assumed."""
    def term(c):
        return f'"{c}"' if " " in c else c
    tw = " AND ".join(term(c) for c in concepts)
    return {
        "text_words": f"tw:({tw})",
        "notes": [
            "Run in the GIM advanced search (search.bvsalud.org/gim) via "
            "Claude-in-Chrome or by the user.",
            "Use straight quotes only; AND is assumed between bare words.",
            "$ truncates (Brazil$ = Brazil, Brazilian). DeCS/MeSH for subjects.",
        ],
        "portal": PORTAL,
    }


def _norm_doi(doi):
    if not doi:
        return None
    return re.sub(r"^https?://doi\.org/", "", doi).lower().strip() or None


def normalize(items):
    """items: list of {title, authors, journal, year, doi?, url?, region?,
    source_index?, has_fulltext?, abstract?}."""
    out = []
    for i, it in enumerate(items):
        region = it.get("region") or REGIONS.get((it.get("source_index") or "").upper())
        url = it.get("url")
        has_ft = bool(it.get("has_fulltext")) or bool(url)
        out.append({
            "id": it.get("id") or f"gim-{i+1}",
            "source": "GIM",
            "pmid": it.get("pmid"), "pmcid": None,
            "doi": _norm_doi(it.get("doi")),
            "title": it.get("title"),
            "authors": it.get("authors"),
            "journal": it.get("journal"),
            "year": str(it.get("year")) if it.get("year") else None,
            "pub_types": [it.get("doc_type")] if it.get("doc_type") else ["journal (GIM)"],
            "cited_by": None,
            "is_oa": has_ft,
            "oa_url": url,
            "abstract": it.get("abstract"),
            "region": region,
            "source_index": it.get("source_index"),
            "sources": ["Global Index Medicus"],
        })
    return out


def _parse_ris(text):
    """Parse RIS (a common GIM/VHL export format)."""
    items, cur, authors = [], {}, []
    tagmap = {"TI": "title", "T1": "title", "JO": "journal", "JF": "journal",
              "T2": "journal", "DO": "doi", "AB": "abstract", "UR": "url",
              "DB": "source_index", "DP": "source_index"}
    for line in text.splitlines():
        m = re.match(r"^([A-Z][A-Z0-9])  - (.*)$", line)
        if not m:
            continue
        tag, val = m.group(1), m.group(2).strip()
        if tag == "ER":
            if authors:
                cur["authors"] = "; ".join(authors)
            if cur:
                items.append(cur)
            cur, authors = {}, []
        elif tag in ("AU", "A1"):
            authors.append(val)
        elif tag in ("PY", "Y1"):
            ym = re.match(r"(\d{4})", val)
            if ym:
                cur["year"] = ym.group(1)
        elif tag in tagmap and tagmap[tag] not in cur:
            cur[tagmap[tag]] = val
    if cur:
        if authors:
            cur["authors"] = "; ".join(authors)
        items.append(cur)
    return items


def _parse_csv(text):
    import csv as _csv
    import io as _io
    alias = {"title": ["title", "ti"], "authors": ["authors", "author", "au"],
             "journal": ["journal", "source", "jo", "jf"],
             "year": ["year", "py", "date"], "doi": ["doi"],
             "url": ["url", "link"], "abstract": ["abstract", "ab"],
             "source_index": ["database", "db", "index"], "region": ["region"]}
    items = []
    for row in _csv.DictReader(_io.StringIO(text)):
        low = {(k or "").strip().lower(): v for k, v in row.items()}
        item = {}
        for field, keys in alias.items():
            for k in keys:
                if low.get(k):
                    item[field] = low[k]
                    break
        if item:
            items.append(item)
    return items


def ingest(path):
    """Read downloaded GIM export file(s) — RIS / CSV / JSON — from a file or
    folder (e.g. the Cowork downloads folder) and normalize."""
    import os
    files = []
    if os.path.isdir(path):
        for fn in sorted(os.listdir(path)):
            if fn.lower().endswith((".ris", ".txt", ".nbib", ".csv", ".json")):
                files.append(os.path.join(path, fn))
    else:
        files = [path]
    items = []
    for f in files:
        text = open(f, encoding="utf-8", errors="replace").read()
        if f.lower().endswith(".json"):
            data = json.loads(text)
            items += data.get("items", data) if isinstance(data, dict) else data
        elif f.lower().endswith(".csv"):
            items += _parse_csv(text)
        else:
            items += _parse_ris(text)
    return normalize(items)


def _emit(obj, out):
    fh = open(out, "w") if out else sys.stdout
    try:
        json.dump(obj, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    finally:
        if out:
            fh.close()


def main():
    ap = argparse.ArgumentParser(description="GIM query builder / normalizer")
    sub = ap.add_subparsers(dest="cmd", required=True)
    q = sub.add_parser("queries")
    q.add_argument("concepts", nargs="+")
    q.add_argument("--out")
    n = sub.add_parser("normalize")
    n.add_argument("infile")
    n.add_argument("--out")
    ing = sub.add_parser("ingest", help="read downloaded export file(s) (RIS/CSV/JSON) from a file or folder")
    ing.add_argument("--path", required=True)
    ing.add_argument("--out")
    args = ap.parse_args()

    if args.cmd == "queries":
        _emit(build_queries(args.concepts), args.out)
    elif args.cmd == "normalize":
        with open(args.infile) as fh:
            data = json.load(fh)
        items = data.get("items", data) if isinstance(data, dict) else data
        recs = normalize(items)
        _emit({"count": len(recs), "records": recs}, args.out)
    elif args.cmd == "ingest":
        recs = ingest(args.path)
        _emit({"count": len(recs), "records": recs}, args.out)
        sys.stderr.write(f"[gim] ingested {len(recs)} records from {args.path}\n")


if __name__ == "__main__":
    main()
