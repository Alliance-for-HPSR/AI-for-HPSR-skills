#!/usr/bin/env python3
"""
annotate.py — serialize annotation entries into the bibliography artefacts.

The *judgement* — reading each source and writing its annotation against
references/annotation-template.md — is done by Claude. This script turns those
entries into (a) a tidy CSV (one row per source, the auditable table) and
(b) a formatted markdown bibliography grouped by theme, ready to render.

Entry (one per source):
  {"citation","link","source_type","design","setting","summary","framework",
   "hpsr_insight","relevance","caveats","read_level","provenance","theme","year",
   "first_author"}

`provenance` records which source and round found the entry (e.g. "Europe PMC
search", "snowball/backward", "grey lit: WHO IRIS", "GIM/LILACS") — the entry-level
half of the audit trail whose other half is the search log.

Usage
-----
  python annotate.py entries.json --out-csv annotated-bib.csv --out-md annotated-bib.md
  python annotate.py entries.json --check      # completeness report only
"""
import argparse
import csv
import io
import json
import sys
from collections import OrderedDict, Counter

FIELDS = ["theme", "first_author", "year", "citation", "link", "source_type",
          "design", "setting", "summary", "framework", "hpsr_insight",
          "relevance", "caveats", "read_level", "provenance"]

REQUIRED = ["citation", "link", "summary", "read_level", "provenance"]


def _load(path):
    with open(path) as fh:
        data = json.load(fh)
    return data.get("entries", data.get("records", data)) if isinstance(data, dict) else data


def best_link(e):
    if e.get("link"):
        return e["link"]
    if e.get("doi"):
        return f"https://doi.org/{e['doi']}"
    if e.get("pmcid"):
        return f"https://www.ncbi.nlm.nih.gov/pmc/articles/{e['pmcid']}/"
    if e.get("pmid"):
        return f"https://pubmed.ncbi.nlm.nih.gov/{e['pmid']}/"
    if e.get("oa_url"):
        return e["oa_url"]
    return "no persistent link available"


def check(entries):
    """Completeness + honesty checks before anything ships."""
    problems = []
    for i, e in enumerate(entries, 1):
        cite = (e.get("citation") or f"entry {i}")[:60]
        for f in REQUIRED:
            if not str(e.get(f, "")).strip():
                problems.append(f"[{cite}] missing required field: {f}")
        if best_link(e) == "no persistent link available":
            problems.append(f"[{cite}] no resolvable link")
        if not str(e.get("hpsr_insight", "")).strip():
            problems.append(f"[{cite}] no HPSR insight — does it belong?")
        rl = str(e.get("read_level", "")).strip()
        if rl and rl not in ("full_text", "abstract_only", "metadata_only"):
            problems.append(f"[{cite}] read_level '{rl}' not one of "
                            "full_text/abstract_only/metadata_only")
    return problems


def to_csv(entries):
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=FIELDS, extrasaction="ignore")
    w.writeheader()
    for e in entries:
        row = {k: e.get(k, "") for k in FIELDS}
        row["link"] = best_link(e)
        for k, v in row.items():
            if v is None or str(v).strip() == "":
                row[k] = "not reported"
        w.writerow(row)
    return buf.getvalue()


def group(entries):
    """Group by theme, entries sorted by author then year within each."""
    themes = OrderedDict()
    for e in entries:
        themes.setdefault(e.get("theme") or "Uncategorized", []).append(e)
    for k in themes:
        themes[k].sort(key=lambda e: ((e.get("first_author") or "~").lower(),
                                      str(e.get("year") or "")))
    return themes


_READ_LABEL = {"full_text": "read in full",
               "abstract_only": "abstract only",
               "metadata_only": "metadata only"}


def to_md(entries, title="Annotated bibliography"):
    out = [f"# {title}", ""]
    themes = group(entries)
    counts = Counter(e.get("read_level") for e in entries)
    out.append(f"*{len(entries)} sources across {len(themes)} themes — "
               + ", ".join(f"{_READ_LABEL.get(k, k)}: {v}" for k, v in counts.items()) + ".*")
    out.append("")
    for theme, items in themes.items():
        out.append(f"## {theme}")
        out.append("")
        for e in items:
            out.append(f"**{e.get('citation','(no citation)')}**  ")
            out.append(f"[{best_link(e)}]({best_link(e)})  ")
            meta = " · ".join(x for x in [e.get("source_type"), e.get("design"),
                                          e.get("setting")] if x)
            rl = _READ_LABEL.get(e.get("read_level"), e.get("read_level") or "")
            out.append(f"*{meta}{' · ' if meta and rl else ''}{rl}*")
            out.append("")
            if e.get("summary"):
                out.append(e["summary"])
                out.append("")
            if e.get("framework"):
                out.append(f"**Framework/method.** {e['framework']}")
                out.append("")
            if e.get("hpsr_insight"):
                out.append(f"**HPSR relevance.** {e['hpsr_insight']}")
                out.append("")
            if e.get("relevance"):
                out.append(f"**Why included.** {e['relevance']}")
                out.append("")
            if e.get("caveats"):
                out.append(f"**Caveats.** {e['caveats']}")
                out.append("")
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description="Serialize annotated-bibliography entries")
    ap.add_argument("infile")
    ap.add_argument("--title", default="Annotated bibliography")
    ap.add_argument("--out-csv")
    ap.add_argument("--out-md")
    ap.add_argument("--check", action="store_true", help="run completeness checks only")
    args = ap.parse_args()

    entries = _load(args.infile)
    problems = check(entries)
    if problems:
        sys.stderr.write("[annotate] completeness issues:\n  " + "\n  ".join(problems) + "\n")
    else:
        sys.stderr.write(f"[annotate] {len(entries)} entries — all complete\n")
    if args.check:
        return

    if args.out_csv:
        with open(args.out_csv, "w", newline="") as fh:
            fh.write(to_csv(entries))
        sys.stderr.write(f"[annotate] wrote {args.out_csv}\n")
    if args.out_md:
        with open(args.out_md, "w") as fh:
            fh.write(to_md(entries, title=args.title) + "\n")
        sys.stderr.write(f"[annotate] wrote {args.out_md}\n")
    if not args.out_csv and not args.out_md:
        print(to_md(entries, title=args.title))


if __name__ == "__main__":
    main()
