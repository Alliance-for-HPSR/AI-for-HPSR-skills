#!/usr/bin/env python3
"""
mesh_lookup.py — MeSH expansion via NCBI E-utilities (secondary backend).

Europe PMC is the primary search backend for this skill. This helper exists for
one job: turn a plain concept into MeSH vocabulary so the Europe PMC (or PubMed)
query can be made more precise. It returns (a) how PubMed itself auto-translates
the term — its QueryTranslation shows the MeSH mapping PubMed applies — and
(b) matching MeSH headings with their entry-term synonyms.

Rate limit: NCBI allows 3 req/s without an API key, 10/s with one. This script
self-throttles and identifies itself. Set NCBI_API_KEY in the environment to go
faster.

Example
-------
  python mesh_lookup.py "community health worker"
  python mesh_lookup.py "task shifting" "health financing" --json
"""
import argparse
import json
import os
import sys
import time
import urllib.parse
import urllib.request

EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
TOOL = "hpsr-rapid-review"
EMAIL = "hpsr-rapid-review@example.org"
API_KEY = os.environ.get("NCBI_API_KEY")
THROTTLE_S = 0.11 if API_KEY else 0.34


def _get(path, params):
    params = {**params, "tool": TOOL, "email": EMAIL}
    if API_KEY:
        params["api_key"] = API_KEY
    url = f"{EUTILS}/{path}?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(url, headers={"User-Agent": f"{TOOL} (mailto:{EMAIL})"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return resp.read()


def pubmed_translation(term):
    """How PubMed auto-maps this term (reveals the MeSH expansion it applies)."""
    data = json.loads(_get("esearch.fcgi", {
        "db": "pubmed", "term": term, "retmode": "json", "retmax": "0",
    }))
    return data.get("esearchresult", {}).get("querytranslation", "")


def mesh_headings(term, max_headings=3):
    """Return matching MeSH headings with entry-term synonyms."""
    ids = json.loads(_get("esearch.fcgi", {
        "db": "mesh", "term": term, "retmode": "json", "retmax": str(max_headings),
    })).get("esearchresult", {}).get("idlist", [])
    if not ids:
        return []
    time.sleep(THROTTLE_S)
    # MeSH esummary returns a text record; parse the readable summary field.
    raw = json.loads(_get("esummary.fcgi", {
        "db": "mesh", "id": ",".join(ids), "retmode": "json",
    }))
    res = raw.get("result", {})
    out = []
    for uid in res.get("uids", []):
        rec = res.get(uid, {})
        out.append({
            "heading": rec.get("ds_meshterms", [rec.get("title")])[0]
            if rec.get("ds_meshterms") else rec.get("title"),
            "entry_terms": rec.get("ds_meshterms", []),
            "scope": (rec.get("ds_scopenote") or "").strip(),
        })
    return out


def expand(term):
    tr = pubmed_translation(term)
    time.sleep(THROTTLE_S)
    headings = mesh_headings(term)
    return {"term": term, "pubmed_translation": tr, "mesh": headings}


def main():
    ap = argparse.ArgumentParser(description="MeSH expansion via NCBI E-utilities")
    ap.add_argument("terms", nargs="+", help="One or more plain concepts")
    ap.add_argument("--json", action="store_true", help="Emit JSON")
    args = ap.parse_args()

    results = []
    for i, t in enumerate(args.terms):
        if i:
            time.sleep(THROTTLE_S)
        results.append(expand(t))

    if args.json:
        json.dump(results, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write("\n")
        return
    for r in results:
        print(f"\n### {r['term']}")
        print(f"PubMed maps this to:\n  {r['pubmed_translation'] or '(no mapping)'}")
        if r["mesh"]:
            print("MeSH headings:")
            for h in r["mesh"]:
                terms = ", ".join(h["entry_terms"][:8]) if h["entry_terms"] else h["heading"]
                print(f"  • {h['heading']}  [{terms}]")


if __name__ == "__main__":
    main()
