#!/usr/bin/env python3
"""
refs.py — build a numbered reference list from record metadata.

Takes a records JSON (from merge.py / screening — ideally the *included* set) and
emits a Vancouver-style numbered bibliography with resolvable links (DOI, PMID,
PMCID, or grey-lit URL). Deterministic: it formats whatever metadata the record
carries, so every included study gets a citation and nothing is invented.

Usage
-----
  python refs.py included.json --out references.md
  python refs.py included.json --format html --out references.html
"""
import argparse
import json
import sys


def _load(path):
    with open(path) as fh:
        data = json.load(fh)
    return data.get("records", data) if isinstance(data, dict) else data


def _link(r):
    if r.get("doi"):
        return f"https://doi.org/{r['doi']}"
    if r.get("pmcid"):
        return f"https://www.ncbi.nlm.nih.gov/pmc/articles/{r['pmcid']}/"
    if r.get("pmid"):
        return f"https://pubmed.ncbi.nlm.nih.gov/{r['pmid']}/"
    if r.get("oa_url"):
        return r["oa_url"]
    return None


def format_ref(r):
    """Vancouver-ish: Authors. Title. Journal/Publisher. Year. Link."""
    parts = []
    authors = (r.get("authors") or "").strip().rstrip(".")
    if authors:
        parts.append(authors + ".")
    title = (r.get("title") or "Untitled").strip().rstrip(".")
    parts.append(title + ".")
    venue = (r.get("journal") or "").strip().rstrip(".")
    if venue and venue.lower() != authors.lower():  # grey lit sets both to publisher
        parts.append(venue + ".")
    if r.get("year"):
        parts.append(f"{r['year']}.")
    ident = []
    if r.get("doi"):
        ident.append(f"doi:{r['doi']}")
    if r.get("pmid"):
        ident.append(f"PMID:{r['pmid']}")
    if r.get("pmcid"):
        ident.append(f"{r['pmcid']}")
    if not ident and r.get("oa_url"):
        ident.append(r["oa_url"])
    if ident:
        parts.append(" ".join(ident) + ".")
    return " ".join(parts)


def build(records, fmt="md"):
    # stable, reproducible ordering: by first author, then title
    recs = sorted(records, key=lambda r: ((r.get("authors") or "~").lower(),
                                          (r.get("title") or "").lower()))
    lines = []
    if fmt == "html":
        lines.append("<ol class='references'>")
        for r in recs:
            link = _link(r)
            txt = format_ref(r)
            if link:
                txt += f" <a href='{link}'>[link]</a>"
            lines.append(f"  <li>{txt}</li>")
        lines.append("</ol>")
    else:
        for i, r in enumerate(recs, 1):
            link = _link(r)
            txt = format_ref(r)
            if link:
                txt += f" {link}"
            lines.append(f"{i}. {txt}")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description="Build a reference list from records")
    ap.add_argument("infile")
    ap.add_argument("--format", choices=["md", "html"], default="md")
    ap.add_argument("--out")
    args = ap.parse_args()
    out = build(_load(args.infile), fmt=args.format)
    if args.out:
        with open(args.out, "w") as fh:
            fh.write(out + "\n")
        sys.stderr.write(f"[refs] wrote {args.out}\n")
    else:
        print(out)


if __name__ == "__main__":
    main()
