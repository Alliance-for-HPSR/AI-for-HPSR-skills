#!/usr/bin/env python3
"""
openalex.py — OpenAlex client for the HPSR rapid-review skill (coverage layer).

Why it's here: Europe PMC already contains all of PubMed/MEDLINE, so adding
PubMed as a search source is redundant. OpenAlex is different — it indexes far
more of the non-MEDLINE literature (health-policy, development, public-admin,
and LMIC/regional journals) that HPSR draws on and that PubMed/PMC under-index.
It's the coverage extension, not a duplicate.

Keys (changed 2026): OpenAlex moved to usage-based pricing, but **keyless access
still works** on a small daily allowance (~100 searches/day) — usually enough for
a rapid review, which fires only a couple dozen searches. So this client runs
**keyless by default**. Only if you hit the daily limit (HTTP 429) does it print
how to get a free key (~1,000 searches/day), which you set as an environment
variable in your own shell (never pasted into chat):
    export OPENALEX_API_KEY=your_key_here
If a key is set it's used automatically; if not, it just runs keyless.

Output records use the SAME slim schema as scripts/epmc.py (plus `sources`) so
scripts/merge.py can dedupe Europe PMC and OpenAlex results together.

Examples
--------
  python openalex.py search "community health worker retention LMIC" --max 100
  python openalex.py search "task shifting" --oa-only --from-year 2015 --out oa.json
"""
import argparse
import json
import os
import sys
import time
import urllib.parse
import urllib.request

BASE = "https://api.openalex.org/works"
API_KEY = os.environ.get("OPENALEX_API_KEY")
MAILTO = "hpsr-rapid-review@example.org"
THROTTLE_S = 0.2


_KEY_HELP = (
    "OpenAlex daily limit reached (HTTP 429). Keyless access allows roughly\n"
    "100 searches/day — usually enough for a rapid review — but this IP's\n"
    "allowance is used up for now (it resets at 00:00 UTC).\n"
    "To get more (a free key gives ~1,000 searches/day):\n"
    "  1. Create a free account at https://openalex.org\n"
    "  2. Copy your key from https://openalex.org/settings/api\n"
    "  3. Set it in your OWN shell — do NOT paste it into chat:\n"
    "       export OPENALEX_API_KEY=your_key_here\n"
    "It's a low-sensitivity free key (no billing risk on the free tier); keep it\n"
    "out of shared repos (gitignore any .env). Meanwhile the review can proceed\n"
    "on the other sources."
)


def _get(params):
    # Keyless by default (draws on OpenAlex's no-key daily allowance); use the
    # key only if the user set one in their environment.
    params = {**params, "mailto": MAILTO}
    if API_KEY:
        params["api_key"] = API_KEY
    url = f"{BASE}?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(url, headers={"User-Agent": f"hpsr-rapid-review (mailto:{MAILTO})"})
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            return json.loads(resp.read())
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace")
        if e.code == 429:
            sys.exit(_KEY_HELP)   # only now does the key actually help
        sys.exit(f"OpenAlex HTTP {e.code}: {body[:300]}")


def _reconstruct_abstract(inv):
    """OpenAlex stores abstracts as an inverted index {token: [positions]}."""
    if not inv:
        return None
    pos = {}
    for tok, idxs in inv.items():
        for i in idxs:
            pos[i] = tok
    return " ".join(pos[i] for i in sorted(pos)) or None


def _norm_doi(doi):
    if not doi:
        return None
    return doi.replace("https://doi.org/", "").replace("http://doi.org/", "").lower().strip()


def _slim(w):
    ids = w.get("ids", {}) or {}
    pmid = ids.get("pmid")
    if pmid:
        pmid = pmid.rsplit("/", 1)[-1]
    pmcid = ids.get("pmcid")
    if pmcid:
        pmcid = pmcid.rsplit("/", 1)[-1]  # e.g. .../PMC1234567 -> PMC1234567
    loc = w.get("primary_location") or {}
    src = (loc.get("source") or {})
    oa = w.get("open_access", {}) or {}
    best = w.get("best_oa_location") or {}
    return {
        "id": (w.get("id") or "").rsplit("/", 1)[-1],   # OpenAlex work ID
        "source": "OpenAlex",
        "pmid": pmid,
        "pmcid": pmcid,
        "doi": _norm_doi(w.get("doi")),
        "title": w.get("title") or w.get("display_name"),
        "authors": ", ".join(a.get("author", {}).get("display_name", "")
                             for a in (w.get("authorships") or [])[:12]) or None,
        "journal": src.get("display_name"),
        "in_doaj": src.get("is_in_doaj"),
        "year": str(w.get("publication_year")) if w.get("publication_year") else None,
        "pub_types": [w.get("type")] if w.get("type") else [],
        "is_preprint": w.get("type") == "preprint",
        "is_retracted": bool(w.get("is_retracted")),
        "cited_by": w.get("cited_by_count"),
        "is_oa": bool(oa.get("is_oa")),
        "oa_status": oa.get("oa_status"),
        "oa_url": best.get("pdf_url") or best.get("landing_page_url") or oa.get("oa_url"),
        # full text isn't fetched here; OA works with a PMCID can be read via
        # Europe PMC's fullTextXML (free) — merge.py flags those.
        "abstract": _reconstruct_abstract(w.get("abstract_inverted_index")),
        "sources": ["OpenAlex"],
    }


def _append_log(path, rec):
    if not path:
        return
    import datetime
    rec = {"date_run": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), **rec}
    with open(path, "a") as fh:
        fh.write(json.dumps(rec, ensure_ascii=False) + "\n")


def search(query, max_records=100, per_page=100, oa_only=False,
           from_year=None, to_year=None, types=None, log_path=None):
    filters = []
    if oa_only:
        filters.append("open_access.is_oa:true")
    if from_year:
        filters.append(f"from_publication_date:{from_year}-01-01")
    if to_year:
        filters.append(f"to_publication_date:{to_year}-12-31")
    if types:  # e.g. "article,review"
        filters.append(f"type:{types}")

    cursor = "*"
    fetched = 0
    logged = False
    while True:
        params = {
            "search": query,           # ?search= is the supported way (filter-search deprecated)
            "per-page": str(min(per_page, 200)),
            "cursor": cursor,
        }
        if filters:
            params["filter"] = ",".join(filters)
        data = _get(params)
        if not logged:
            _append_log(log_path, {
                "source": "OpenAlex", "query_input": query,
                "filters": filters, "total_hits": data.get("meta", {}).get("count"),
                "retrieved_cap": max_records,
            })
            logged = True
        results = data.get("results", [])
        if not results:
            break
        for w in results:
            yield _slim(w)
            fetched += 1
            if fetched >= max_records:
                return
        cursor = data.get("meta", {}).get("next_cursor")
        if not cursor:
            break
        time.sleep(THROTTLE_S)


def main():
    ap = argparse.ArgumentParser(description="OpenAlex client (coverage layer) for HPSR rapid reviews")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("search")
    s.add_argument("query")
    s.add_argument("--max", type=int, default=200, dest="max_records")
    s.add_argument("--per-page", type=int, default=100)
    s.add_argument("--oa-only", action="store_true")
    s.add_argument("--from-year", type=int)
    s.add_argument("--to-year", type=int)
    s.add_argument("--types", help='comma list, e.g. "article,review"')
    s.add_argument("--out")
    s.add_argument("--log", help="append the executed search to this search-log file (JSONL)")
    args = ap.parse_args()

    if args.cmd == "search":
        recs = list(search(args.query, max_records=args.max_records, per_page=args.per_page,
                           oa_only=args.oa_only, from_year=args.from_year,
                           to_year=args.to_year, types=args.types, log_path=args.log))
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
