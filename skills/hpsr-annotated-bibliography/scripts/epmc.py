#!/usr/bin/env python3
"""
epmc.py — Europe PMC client for the HPSR rapid-review skill.

Europe PMC is the primary backend for this skill because it (a) ingests all of
PubMed and extends it, (b) searches full text (not just abstracts) across the
Open Access subset, (c) returns rich JSON metadata including OA / full-text
flags and citation counts, and (d) needs no API key.

Subcommands
-----------
  search    Run a query, return structured records as JSON (one per line or a
            JSON array). Includes OA/full-text availability so downstream
            screening knows what can be read in full vs. abstract-only.
  fulltext  Fetch the JATS full text for an Open Access article by PMCID, as
            raw XML or as readable extracted text (sections + abstract).
  batch     Given a JSON list of records (from `search`) on stdin or a file,
            attach full text where OA, abstract otherwise; emit enriched JSON.

Etiquette: identifies itself with tool+email params and self-throttles to stay
well under Europe PMC's fair-use limits. No key required.

Examples
--------
  python epmc.py search "community health worker retention AND LMIC" --page-size 25
  python epmc.py search "task shifting" --oa-only --from-year 2015 --out hits.json
  python epmc.py fulltext PMC6407563 --text
  python epmc.py batch --in hits.json --out enriched.json --max-fulltext 200
"""
import argparse
import datetime
import json
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

BASE = "https://www.ebi.ac.uk/europepmc/webservices/rest"
TOOL = "hpsr-rapid-review"
# Replace with a real contact if running many queries; Europe PMC asks for one.
EMAIL = "hpsr-rapid-review@example.org"
UA = f"{TOOL} (mailto:{EMAIL})"
THROTTLE_S = 0.34  # ~3 req/s, deliberately conservative


def _get(url, accept="application/json"):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": accept})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return resp.read()


def _append_log(path, rec):
    """Append one executed-search record (JSON line) to the search log."""
    if not path:
        return
    rec = {"date_run": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
           **rec}
    with open(path, "a") as fh:
        fh.write(json.dumps(rec, ensure_ascii=False) + "\n")


# The subset of fields worth carrying forward for screening/appraisal.
def _slim(r):
    ji = r.get("journalInfo", {}) or {}
    journal = (ji.get("journal", {}) or {}).get("title")
    pub_types = [p for p in (r.get("pubTypeList", {}) or {}).get("pubType", [])]
    keywords = (r.get("keywordList", {}) or {}).get("keyword", [])
    return {
        "id": r.get("id"),
        "source": r.get("source"),          # MED, PMC, PPR (preprint), etc.
        "pmid": r.get("pmid"),
        "pmcid": r.get("pmcid"),
        "doi": r.get("doi"),
        "title": r.get("title"),
        "authors": r.get("authorString"),
        "journal": journal,
        "year": r.get("pubYear"),
        "pub_types": pub_types,             # e.g. Review, Systematic Review, ...
        "is_preprint": r.get("source") == "PPR" or any(
            "preprint" in (p or "").lower() for p in pub_types),  # medRxiv/bioRxiv/etc.
        "is_retracted": any("retract" in (p or "").lower() for p in pub_types),
        "keywords": keywords,
        "cited_by": r.get("citedByCount"),
        "is_oa": r.get("isOpenAccess") == "Y",
        "in_epmc": r.get("inEPMC") == "Y",  # full text machine-readable here
        "in_pmc": r.get("inPMC") == "Y",
        "has_fulltext": (r.get("inEPMC") == "Y") and bool(r.get("pmcid")),
        "abstract": r.get("abstractText"),
    }


def search(query, page_size=25, max_records=None, result_type="core",
           sort=None, oa_only=False, from_year=None, to_year=None, log_path=None):
    """Yield slimmed records. Handles cursor paging transparently."""
    q = query
    if oa_only:
        q = f"({q}) AND (OPEN_ACCESS:Y)"
    if from_year or to_year:
        lo = from_year or 1900
        hi = to_year or 3000
        q = f"({q}) AND (PUB_YEAR:[{lo} TO {hi}])"

    cursor = "*"
    fetched = 0
    logged = False
    while True:
        params = {
            "query": q,
            "format": "json",
            "resultType": result_type,   # 'core' = full metadata + abstract
            "pageSize": str(min(page_size, 1000)),
            "cursorMark": cursor,
            "tool": TOOL,
            "email": EMAIL,
        }
        if sort:
            params["sort"] = sort        # e.g. "CITED desc", "P_PDATE_D desc"
        url = f"{BASE}/search?{urllib.parse.urlencode(params)}"
        data = json.loads(_get(url))
        if not logged:  # record the executed search once, with its total hit count
            _append_log(log_path, {
                "source": "Europe PMC", "query_input": query, "query_effective": q,
                "sort": sort or "relevance", "oa_only": oa_only,
                "from_year": from_year, "to_year": to_year,
                "total_hits": data.get("hitCount"), "retrieved_cap": max_records,
            })
            logged = True
        results = data.get("resultList", {}).get("result", [])
        if not results:
            break
        for r in results:
            yield _slim(r)
            fetched += 1
            if max_records and fetched >= max_records:
                return
        next_cursor = data.get("nextCursorMark")
        if not next_cursor or next_cursor == cursor:
            break
        cursor = next_cursor
        time.sleep(THROTTLE_S)


def get_fulltext_xml(pmcid):
    """Return JATS XML bytes for an OA article, or None if unavailable."""
    if not pmcid:
        return None
    pmcid = pmcid if pmcid.upper().startswith("PMC") else f"PMC{pmcid}"
    url = f"{BASE}/{pmcid}/fullTextXML"
    try:
        return _get(url, accept="application/xml")
    except Exception:
        return None


def _text(el):
    return "".join(el.itertext()).strip() if el is not None else ""


# Section titles that are not part of the narrative worth reading for synthesis.
_SKIP_SECTIONS = (
    "acknowledg", "reference", "footnote", "funding", "competing interest",
    "conflict of interest", "author contribution", "supplementary",
    "supporting information", "data availability", "abbreviation",
)


def _render_sec(sec, depth, out):
    st = sec.find("./title")
    title = _text(st)
    if title and any(k in title.lower() for k in _SKIP_SECTIONS):
        return
    if title:
        out.append("\n" + ("#" * min(depth + 1, 4)) + " " + title)
    for p in sec.findall("./p"):
        t = _text(p)
        if t:
            out.append(t)
    for sub in sec.findall("./sec"):
        _render_sec(sub, depth + 1, out)


def jats_to_text(xml_bytes):
    """Lightweight JATS -> readable text: title, abstract, then body sections.

    Not a perfect renderer — it drops tables/figures and back matter (refs,
    acknowledgments, funding) — but it gives a clean, quotable reading copy of
    the narrative for appraisal & synthesis.
    """
    if not xml_bytes:
        return ""
    try:
        root = ET.fromstring(xml_bytes)
    except ET.ParseError:
        return ""
    out = []
    title = root.find(".//front//article-title")
    if title is not None:
        out.append("# " + _text(title))
    for ab in root.findall(".//front//abstract"):
        txt = _text(ab)
        if txt:
            out.append("\n## Abstract\n" + txt)
    body = root.find(".//body")
    if body is not None:
        top_secs = body.findall("./sec")
        if top_secs:
            for sec in top_secs:
                _render_sec(sec, 1, out)
        else:  # flat article, no sections
            for p in body.findall(".//p"):
                t = _text(p)
                if t:
                    out.append(t)
    return "\n".join(out).strip()


def batch_enrich(records, max_fulltext=200):
    """Attach full text for every OA record, up to a generous ceiling.

    Default is high on purpose: an AI reading full text is cheap, so read all the
    OA-available *included* studies rather than a human-sized sample. `max_fulltext`
    is a safety ceiling, not a target — lower it only to deliberately prioritise a
    large set (and say so in the report). Non-OA records stay abstract-only.
    """
    pulled = 0
    for rec in records:
        if rec.get("has_fulltext") and pulled < max_fulltext:
            xml = get_fulltext_xml(rec.get("pmcid"))
            time.sleep(THROTTLE_S)
            text = jats_to_text(xml) if xml else ""
            if len(text) > 200:  # got a usable narrative
                rec["fulltext"] = text
                rec["read_level"] = "full_text"
                pulled += 1
                continue
        if rec.get("abstract"):
            rec["read_level"] = "abstract_only"
        else:
            rec["read_level"] = "metadata_only"  # nothing readable to screen on
    return records


def _emit(obj, out):
    fh = open(out, "w") if out else sys.stdout
    try:
        json.dump(obj, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    finally:
        if out:
            fh.close()


def main():
    ap = argparse.ArgumentParser(description="Europe PMC client for HPSR rapid reviews")
    sub = ap.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("search", help="Search Europe PMC")
    s.add_argument("query")
    s.add_argument("--page-size", type=int, default=25)
    s.add_argument("--max", type=int, default=200, dest="max_records")
    s.add_argument("--oa-only", action="store_true")
    s.add_argument("--from-year", type=int)
    s.add_argument("--to-year", type=int)
    s.add_argument("--sort", help='e.g. "CITED desc" or "P_PDATE_D desc"')
    s.add_argument("--out")
    s.add_argument("--log", help="append the executed search to this search-log file (JSONL)")

    f = sub.add_parser("fulltext", help="Fetch OA full text by PMCID")
    f.add_argument("pmcid")
    f.add_argument("--text", action="store_true", help="Extract readable text (default: raw XML)")
    f.add_argument("--out")

    b = sub.add_parser("batch", help="Enrich a JSON list of records with full text")
    b.add_argument("--in", dest="infile", required=True)
    b.add_argument("--out")
    b.add_argument("--max-fulltext", type=int, default=200,
                   help="ceiling on OA full texts to pull (default high — read all OA where feasible)")

    args = ap.parse_args()

    if args.cmd == "search":
        recs = list(search(
            args.query, page_size=args.page_size, max_records=args.max_records,
            oa_only=args.oa_only, from_year=args.from_year, to_year=args.to_year,
            sort=args.sort, log_path=args.log,
        ))
        _emit({"query": args.query, "count": len(recs), "records": recs}, args.out)

    elif args.cmd == "fulltext":
        xml = get_fulltext_xml(args.pmcid)
        if xml is None:
            sys.exit(f"No OA full text available for {args.pmcid}")
        content = jats_to_text(xml) if args.text else xml.decode("utf-8", "replace")
        if args.out:
            with open(args.out, "w") as fh:
                fh.write(content)
        else:
            sys.stdout.write(content + "\n")

    elif args.cmd == "batch":
        with open(args.infile) as fh:
            data = json.load(fh)
        records = data.get("records", data) if isinstance(data, dict) else data
        enriched = batch_enrich(records, max_fulltext=args.max_fulltext)
        _emit({"count": len(enriched), "records": enriched}, args.out)


if __name__ == "__main__":
    main()
