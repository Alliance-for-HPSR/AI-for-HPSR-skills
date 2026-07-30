#!/usr/bin/env python3
"""
scholar.py — Google Scholar helper (query builder + normalizer).

**Off by default; opt-in and user-owned.** In benchmarking, Scholar was the
largest single source of literature that database-only search missed (country/
agency reports, policy analyses, book chapters, working papers, differently-
indexed journals) — so it's high-value. But Scholar has no API and its terms
prohibit automated querying, so it runs only when the user explicitly opts in.
This script does NOT search; it builds the Scholar URLs you drive in the user's
own browser (Claude-in-Chrome) and normalizes the results back into the standard
schema.

Guardrails (the same posture as Publish or Perish, the standard academic Scholar
tool): the user's own browser and session; low-volume, human-paced queries (cache,
don't re-query); paginate with the stopping rule below; and **if Google shows a
CAPTCHA, hand it to the user to solve — never solve it yourself.** Google may still
rate-limit or return HTTP 429; if so, stop for a while. Treat this as a deliberate,
user-owned choice (see README "Access, terms of service, and ethics").

Pagination stopping rule (references/method.md): continue while a page yields >=1
screen-eligible record; stop after 2 consecutive low-yield pages; log the last
page reached.

Subcommands
-----------
  queries    Build Scholar search URLs from concepts (+ optional year floor).
  normalize  Coerce Scholar result rows (JSON) into the standard record schema.

Examples
--------
  python scholar.py queries "national public health agency" "emergency response" --since 2015
  python scholar.py normalize scholar_results.json --out scholar.json
"""
import argparse
import json
import re
import sys
import urllib.parse

BASE = "https://scholar.google.com/scholar"


def build_queries(concepts, since=None, per_page=20):
    q = " ".join(f'"{c}"' if " " in c else c for c in concepts)
    params = {"q": q, "hl": "en", "num": str(min(per_page, 20))}
    if since:
        params["as_ylo"] = str(since)
    url = f"{BASE}?{urllib.parse.urlencode(params)}"
    return {
        "query": q,
        "url": url,
        "pagination": "append &start=10,20,30… for pages 2,3,4…",
        "notes": [
            "Drive in the user's browser via Claude-in-Chrome; read results and "
            "normalize with `scholar.py normalize`.",
            "Prefer the [PDF] link when present — it is the full text to read.",
            "Stopping rule: paginate while a page yields >=1 eligible record; "
            "stop after 2 consecutive low-yield pages; log the last page.",
            "Legitimate moderate-paced retrieval only; never solve a CAPTCHA.",
        ],
    }


def _norm_doi(doi):
    if not doi:
        return None
    return re.sub(r"^https?://doi\.org/", "", doi).lower().strip() or None


def normalize(items):
    """items: list of {title, authors?, venue?, year?, url?, pdf_url?, doi?,
    cited_by?, snippet?}."""
    out = []
    for i, it in enumerate(items):
        pdf = it.get("pdf_url")
        link = pdf or it.get("url")
        out.append({
            "id": it.get("id") or f"scholar-{i+1}",
            "source": "Scholar",
            "pmid": it.get("pmid"), "pmcid": None,
            "doi": _norm_doi(it.get("doi")),
            "title": it.get("title"),
            "authors": it.get("authors"),
            "journal": it.get("venue") or it.get("publisher"),
            "year": str(it.get("year")) if it.get("year") else None,
            "pub_types": [it.get("doc_type")] if it.get("doc_type") else ["scholar record"],
            "cited_by": it.get("cited_by"),
            "is_oa": bool(pdf),
            "is_preprint": False,
            "oa_url": pdf,               # the readable full text, if any
            "link": link,
            "abstract": it.get("snippet"),
            "sources": ["Google Scholar"],
        })
    return out


def _emit(obj, out):
    fh = open(out, "w") if out else sys.stdout
    try:
        json.dump(obj, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    finally:
        if out:
            fh.close()


def main():
    ap = argparse.ArgumentParser(description="Google Scholar query builder / normalizer")
    sub = ap.add_subparsers(dest="cmd", required=True)
    q = sub.add_parser("queries")
    q.add_argument("concepts", nargs="+")
    q.add_argument("--since", type=int)
    q.add_argument("--out")
    n = sub.add_parser("normalize")
    n.add_argument("infile")
    n.add_argument("--out")
    args = ap.parse_args()

    if args.cmd == "queries":
        _emit(build_queries(args.concepts, since=args.since), args.out)
    elif args.cmd == "normalize":
        with open(args.infile) as fh:
            data = json.load(fh)
        items = data.get("items", data) if isinstance(data, dict) else data
        recs = normalize(items)
        _emit({"count": len(recs), "records": recs}, args.out)


if __name__ == "__main__":
    main()
