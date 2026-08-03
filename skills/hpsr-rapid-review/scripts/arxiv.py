#!/usr/bin/env python3
"""
arxiv.py — arXiv client for the HPSR rapid-review skill (AI / technical layer).

arXiv is where AI/ML/CS and quantitative-methods work lives — LLMs for evidence
synthesis, machine learning in health systems, computational methods — much of it
before (or instead of) journal publication, and largely invisible to Europe PMC
and OpenAlex. Add it when the question has an AI / computational / methods angle.

Everything from arXiv is a **preprint** (not peer-reviewed): records are flagged
`is_preprint` and `pub_types: ["preprint"]`, and appraisal/confidence must weight
that (treat like grey literature on the credibility axis). Records normalize to
the standard schema, so they merge/screen/extract with the other sources.

Open API, no key. arXiv asks for a >=3s delay between requests — this self-throttles.

Usage
-----
  python arxiv.py search '"large language models" AND "systematic review"' --max 30
  python arxiv.py search "evidence synthesis automation" --cat cs.AI cs.CL --max 40 --out arxiv.json
"""
import argparse
import datetime
import json
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

BASE = "https://export.arxiv.org/api/query"
NS = {"a": "http://www.w3.org/2005/Atom",
      "arxiv": "http://arxiv.org/schemas/atom",
      "os": "http://a9.com/-/spec/opensearch/1.1/"}
UA = "hpsr-rapid-review (mailto:hpsr-rapid-review@example.org)"
THROTTLE_S = 3.1  # arXiv API etiquette: >=3s between requests


def _append_log(path, rec):
    if not path:
        return
    rec = {"date_run": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), **rec}
    with open(path, "a") as fh:
        fh.write(json.dumps(rec, ensure_ascii=False) + "\n")


def _text(e, tag):
    el = e.find(tag, NS)
    return " ".join(el.text.split()) if el is not None and el.text else None


def _slim(e):
    aid = (_text(e, "a:id") or "").split("/abs/")[-1]
    authors = [a.find("a:name", NS).text for a in e.findall("a:author", NS)
               if a.find("a:name", NS) is not None]
    cats = [c.get("term") for c in e.findall("a:category", NS)]
    pub = _text(e, "a:published")
    pdf = [l.get("href") for l in e.findall("a:link", NS) if l.get("title") == "pdf"]
    doi = _text(e, "arxiv:doi")
    jref = _text(e, "arxiv:journal_ref")
    return {
        "id": aid,
        "source": "arXiv",
        "pmid": None, "pmcid": None,
        "doi": doi.lower() if doi else None,
        "title": _text(e, "a:title"),
        "authors": ", ".join(authors[:12]) or None,
        "journal": jref or "arXiv preprint",
        "year": pub[:4] if pub else None,
        "pub_types": ["preprint"],
        "categories": cats,
        "cited_by": None,
        "is_oa": True,
        "is_preprint": True,          # never peer-reviewed at time of posting
        "oa_url": pdf[0] if pdf else f"https://arxiv.org/abs/{aid}",
        "abstract": _text(e, "a:summary"),
        "sources": ["arXiv"],
    }


def search(query, max_records=50, categories=None, sort="relevance", log_path=None):
    q = query
    if categories:
        cat_clause = " OR ".join(f"cat:{c}" for c in categories)
        q = f"({q}) AND ({cat_clause})"
    fetched, start, logged = 0, 0, False
    page = min(max_records, 100)
    while fetched < max_records:
        params = {"search_query": q, "start": str(start),
                  "max_results": str(min(page, max_records - fetched)),
                  "sortBy": "submittedDate" if sort == "date" else "relevance",
                  "sortOrder": "descending"}
        url = f"{BASE}?{urllib.parse.urlencode(params)}"
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=60) as resp:
            root = ET.parse(resp).getroot()
        if not logged:
            total = root.find("os:totalResults", NS)
            _append_log(log_path, {"source": "arXiv", "query_input": query,
                                   "query_effective": q, "sort": sort,
                                   "categories": categories,
                                   "total_hits": total.text if total is not None else None,
                                   "retrieved_cap": max_records})
            logged = True
        entries = root.findall("a:entry", NS)
        if not entries:
            break
        for e in entries:
            yield _slim(e)
            fetched += 1
            if fetched >= max_records:
                return
        start += len(entries)
        time.sleep(THROTTLE_S)


def main():
    ap = argparse.ArgumentParser(description="arXiv client (AI/technical preprints)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("search")
    s.add_argument("query")
    s.add_argument("--max", type=int, default=100, dest="max_records")
    s.add_argument("--cat", nargs="+", help="arXiv categories, e.g. cs.AI cs.LG cs.CL")
    s.add_argument("--sort", choices=["relevance", "date"], default="relevance")
    s.add_argument("--out")
    s.add_argument("--log", help="append the executed search to this search-log file (JSONL)")
    args = ap.parse_args()

    if args.cmd == "search":
        recs = list(search(args.query, max_records=args.max_records,
                           categories=args.cat, sort=args.sort, log_path=args.log))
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
