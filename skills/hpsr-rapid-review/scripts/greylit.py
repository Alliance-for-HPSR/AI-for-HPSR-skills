#!/usr/bin/env python3
"""
greylit.py — scaffolding for the OPTIONAL grey-literature layer.

Grey literature (institutional reports, policy documents, evaluations, working
papers) is where a lot of HPSR evidence lives and is the main thing Europe PMC +
OpenAlex still miss. This helper does NOT search the web itself — the running
agent does that with its own web_search / web_fetch (or Claude-in-Chrome) tools.
What this script provides is the deterministic, reproducible scaffolding around
that:

  queries    Build search strings from your concepts: an OPEN discovery query
             (surfaces whoever published relevant work — no institutional bias),
             plus site-scoped queries for the principled ANCHORS (multilateral /
             normative bodies). --examples also emits queries for a non-exhaustive
             set of example institutes. (Per the WHO guide, restricting grey-lit
             search to key websites is a legitimate rapid-review shortcut.)
  sources    Print the anchor list and the non-exhaustive institute examples.
  normalize  Coerce the items you found (title, publisher, year, url, ...) into
             the SAME record schema as epmc.py / openalex.py, tagged
             source="grey" with a source-type note (multilateral / institute /
             other), so grey items flow through merge.py -> screening -> appraisal
             alongside journal records.

Research institutes / think tanks are NOT a fixed authority list — the field is
huge and any roster is partial and biased. Discover them per question; the built-in
examples are seeds, not endorsements. See references/grey-literature.md.

Examples
--------
  python greylit.py queries "community health worker retention" "LMIC"
  python greylit.py queries "health financing" --examples
  python greylit.py sources
  python greylit.py normalize found.json --out grey.json
"""
import argparse
import json
import re
import sys

# PRINCIPLED ANCHORS — multilateral / normative bodies. These are on a fixed list
# because they are authoritative *aggregators and norm-setters* (not one voice
# among many), which gives a defensible reason to always search them.
ANCHORS = [
    ("WHO IRIS", "iris.who.int"),
    ("WHO Alliance HPSR", "ahpsr.who.int"),
    ("Global Index Medicus", "globalindexmedicus.net"),
    ("GIM / VHL (BIREME)", "search.bvsalud.org"),
    ("World Bank Open Knowledge Repository", "openknowledge.worldbank.org"),
    ("OECD", "oecd.org"),
    ("PAHO IRIS", "iris.paho.org"),
    ("UNICEF", "unicef.org"),
    ("Global Fund", "theglobalfund.org"),
    ("Gavi", "gavi.org"),
]

# Research institutes / think tanks are deliberately NOT a fixed authority list.
# The field is huge and any roster is partial and biased (typically toward
# Global-North, Anglophone institutions). So for these, DISCOVER who actually
# published relevant work on the question via an open search (see build_queries).
# The list below is only a NON-EXHAUSTIVE set of examples to optionally seed a
# search — edit it freely; inclusion here is neither an endorsement nor a ranking,
# and omission means nothing.
INSTITUTE_EXAMPLES = [
    ("ODI Global", "odi.org"),
    ("Institute of Development Studies", "ids.ac.uk"),
    ("Center for Global Development", "cgdev.org"),
    ("Results for Development", "r4d.org"),
    ("ThinkWell", "thinkwell.global"),
    ("RAND", "rand.org"),
    ("Chatham House", "chathamhouse.org"),
    ("APHRC (Nairobi)", "aphrc.org"),
    ("Public Health Foundation of India", "phfi.org"),
    ("KIT Royal Tropical Institute", "kit.nl"),
    ("LSHTM Research Online", "researchonline.lshtm.ac.uk"),
    ("Health Systems Global", "healthsystemsglobal.org"),
]

# grey-lit document-type qualifiers to bias a general web search toward reports
GREY_QUALIFIERS = (
    '("policy brief" OR report OR evaluation OR "working paper" OR '
    '"technical report" OR guidance OR "case study")'
)


def build_queries(concepts, include_examples=False):
    core = " ".join(f'"{c}"' if " " in c else c for c in concepts)
    out = {}
    # 1. OPEN DISCOVERY — surfaces whoever published relevant work, with no
    #    institutional bias. This is the primary route for research-institute /
    #    think-tank grey literature.
    out["discovery"] = [f"{core} {GREY_QUALIFIERS}", f"{core} report filetype:pdf"]
    # 2. PRINCIPLED ANCHORS — always search the multilateral / normative bodies.
    out["anchors"] = [{"source": name, "query": f"{core} site:{domain}"}
                      for name, domain in ANCHORS]
    # 3. OPTIONAL example institutes (non-exhaustive; opt-in). Prefer discovery.
    if include_examples:
        out["example_institutes"] = [
            {"source": name, "query": f"{core} site:{domain}",
             "note": "non-exhaustive example — not an endorsement or ranking"}
            for name, domain in INSTITUTE_EXAMPLES]
    return out


def _norm_title(t):
    return re.sub(r"[^a-z0-9]+", " ", (t or "").lower()).strip()


def _domain_credibility(url):
    """Two honest buckets — don't pretend to rank named think tanks."""
    u = (url or "").lower()
    for name, domain in ANCHORS:
        if domain in u:
            return name, "multilateral / normative body"
    for name, domain in INSTITUTE_EXAMPLES:
        if domain in u:
            return name, "research institute / think tank"
    return None, "other source — appraise authority individually"


def normalize(items):
    """items: list of {title, publisher?, year?, url, doc_type?, snippet?}."""
    out = []
    for i, it in enumerate(items):
        url = it.get("url")
        src_name, source_type = _domain_credibility(url)
        publisher = it.get("publisher") or src_name
        out.append({
            "id": it.get("id") or f"grey-{i+1}",
            "source": "grey",
            "pmid": None, "pmcid": None, "doi": None,
            "title": it.get("title"),
            "authors": publisher,
            "journal": publisher,
            "year": str(it.get("year")) if it.get("year") else None,
            "pub_types": [it.get("doc_type")] if it.get("doc_type") else ["grey literature"],
            "cited_by": None,
            "is_oa": True,             # grey lit is typically freely available
            "oa_url": url,
            "abstract": it.get("snippet"),
            "sources": ["Grey literature"],
            "credibility": {"publisher": publisher, "source_type": source_type,
                            "note": "appraise source authority, currency, and "
                                    "advocacy/COI bias before relying on it"},
            "_norm_title": _norm_title(it.get("title")),
        })
    return out


def main():
    ap = argparse.ArgumentParser(description="Grey-literature scaffolding for HPSR rapid reviews")
    sub = ap.add_subparsers(dest="cmd", required=True)

    q = sub.add_parser("queries")
    q.add_argument("concepts", nargs="+")
    q.add_argument("--examples", action="store_true",
                   help="also emit site-scoped queries for the non-exhaustive example institutes")
    q.add_argument("--out")

    sub.add_parser("sources")

    n = sub.add_parser("normalize")
    n.add_argument("infile")
    n.add_argument("--out")

    args = ap.parse_args()

    if args.cmd == "queries":
        result = build_queries(args.concepts, include_examples=args.examples)
        _emit(result, args.out)
    elif args.cmd == "sources":
        print("PRINCIPLED ANCHORS (multilateral / normative — always searched):")
        for name, domain in ANCHORS:
            print(f"  •  {name:<42} {domain}")
        print("\nRESEARCH INSTITUTES / THINK TANKS — discovered per question via open")
        print("search; the list below is NON-EXHAUSTIVE examples, not an authority")
        print("list, an endorsement, or a ranking (edit freely):")
        for name, domain in INSTITUTE_EXAMPLES:
            print(f"  ·  {name:<42} {domain}")
    elif args.cmd == "normalize":
        with open(args.infile) as fh:
            data = json.load(fh)
        items = data.get("items", data) if isinstance(data, dict) else data
        _emit({"count": len(items), "records": normalize(items)}, args.out)


def _emit(obj, out):
    fh = open(out, "w") if out else sys.stdout
    try:
        json.dump(obj, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    finally:
        if out:
            fh.close()


if __name__ == "__main__":
    main()
