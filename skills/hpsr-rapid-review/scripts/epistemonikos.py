#!/usr/bin/env python3
"""
epistemonikos.py — Epistemonikos client (database of systematic reviews).

Epistemonikos is a multilingual database built for health decisions, indexing
systematic reviews, broad syntheses, and structured summaries. Because a rapid
review prioritises existing syntheses, it's a high-value source — often the
fastest route to the review-level evidence that anchors confidence.

Auth: the Epistemonikos API is **token-gated** (not keyless). Register for a free
token at dev@epistemonikos.org and set it as an environment variable in your own
shell — never paste it into chat:
    export EPISTEMONIKOS_API_TOKEN=your_token
Without a token, use the browser fallback: search epistemonikos.org via
Claude-in-Chrome (like GIM) and normalize what you find.

Records normalize to the standard schema so they merge/screen with other sources.

Usage
-----
  python epistemonikos.py search "community health worker retention" --reviews-only --max 50 --out epi.json
"""
import argparse
import json
import os
import sys
import urllib.parse
import urllib.request

BASE = "https://api.epistemonikos.org/v1/documents/search"
TOKEN = os.environ.get("EPISTEMONIKOS_API_TOKEN", "").strip()
REVIEW_CLASSES = "systematic-review,structured-summary-of-systematic-review,broad-synthesis"

_TOKEN_HELP = (
    "Epistemonikos needs a free API token (it is not keyless).\n"
    "  1. Request one from dev@epistemonikos.org\n"
    "  2. Set it in your OWN shell — do NOT paste it into chat:\n"
    "       export EPISTEMONIKOS_API_TOKEN=your_token\n"
    "No token? Use the browser fallback: search https://www.epistemonikos.org via\n"
    "Claude-in-Chrome and normalize the results (see references/epistemonikos.md)."
)


def _slim(d):
    ext = d.get("external_links") or {}
    doi = d.get("doi") or ext.get("doi")
    return {
        "id": d.get("id"),
        "source": "Epistemonikos",
        "pmid": d.get("pubmed_id") or d.get("pmid"),
        "pmcid": None,
        "doi": (doi or "").lower().replace("https://doi.org/", "") or None,
        "title": d.get("title"),
        "authors": d.get("authors"),
        "journal": d.get("publication") or d.get("journal"),
        "year": str(d.get("year")) if d.get("year") else None,
        "pub_types": [d.get("classification")] if d.get("classification") else ["review"],
        "classification": d.get("classification"),
        "cited_by": None,
        "is_oa": True,
        "is_preprint": False,
        "oa_url": ext.get("url") or (f"https://doi.org/{doi}" if doi else None),
        "abstract": d.get("abstract"),
        "sources": ["Epistemonikos"],
    }


def search(query, reviews_only=True, max_records=50):
    if not TOKEN:
        sys.exit(_TOKEN_HELP)
    fetched, page, out = 0, 1, []
    while fetched < max_records:
        params = {"q": query, "page": str(page), "show": "classification,external_links"}
        if reviews_only:
            params["classification"] = REVIEW_CLASSES
        url = f"{BASE}?{urllib.parse.urlencode(params)}"
        req = urllib.request.Request(url, headers={
            "Authorization": f'Token token="{TOKEN}"',
            "User-Agent": "hpsr-rapid-review",
        })
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                data = json.loads(resp.read())
        except urllib.error.HTTPError as e:
            if e.code == 401:
                sys.exit(_TOKEN_HELP)
            sys.exit(f"Epistemonikos HTTP {e.code}: {e.read()[:200]}")
        results = data.get("results", [])
        if not results:
            break
        for d in results:
            out.append(_slim(d))
            fetched += 1
            if fetched >= max_records:
                break
        info = data.get("search_info", {})
        if not info.get("next"):
            break
        page += 1
    return out


def main():
    ap = argparse.ArgumentParser(description="Epistemonikos client")
    s = ap.add_subparsers(dest="cmd", required=True).add_parser("search")
    s.add_argument("query")
    s.add_argument("--reviews-only", action="store_true", default=False,
                   help="restrict to systematic reviews / syntheses (recommended)")
    s.add_argument("--max", type=int, default=50, dest="max_records")
    s.add_argument("--out")
    args = ap.parse_args()
    recs = search(args.query, reviews_only=args.reviews_only, max_records=args.max_records)
    obj = {"query": args.query, "count": len(recs), "records": recs}
    fh = open(args.out, "w") if args.out else sys.stdout
    try:
        json.dump(obj, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    finally:
        if args.out:
            fh.close()


if __name__ == "__main__":
    main()
