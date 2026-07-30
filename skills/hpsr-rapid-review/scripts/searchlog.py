#!/usr/bin/env python3
"""
searchlog.py — turn the executed-search log into a transparent appendix.

epmc.py and openalex.py append a JSON line per executed search (with `--log`).
Web / grey-literature searches are run by the agent, not a script, so log those
with `add`. Then `format` renders the whole log as a CSV and a markdown table for
the report's search appendix — so the review shows *exactly* what was searched,
when, and how many hits each query returned, rather than a hand-reconstructed
list.

Usage
-----
  # scripts log automatically:
  python epmc.py search "..." --max 30 --out e.json --log search_log.jsonl
  # log a web / grey-lit search the agent ran:
  python searchlog.py add search_log.jsonl --source "Grey literature (web)" \
      --query '"health taxes" site:iris.who.int' --hits 12
  # render the appendix:
  python searchlog.py format search_log.jsonl --csv search_log.csv --md search_log.md
"""
import argparse
import csv
import datetime
import io
import json
import sys

COLS = ["date_run", "source", "query", "filters_sort", "total_hits", "retrieved_cap"]


def _read(path):
    rows = []
    with open(path) as fh:
        for line in fh:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def _normalize(r):
    q = r.get("query_effective") or r.get("query_input") or r.get("query") or ""
    fs = r.get("sort")
    if r.get("filters"):
        fs = (fs + "; " if fs else "") + ", ".join(r["filters"])
    bits = []
    for k in ("oa_only", "from_year", "to_year"):
        if r.get(k):
            bits.append(f"{k}={r[k]}")
    if bits:
        fs = (fs + "; " if fs else "") + ", ".join(bits)
    return {
        "date_run": r.get("date_run", ""),
        "source": r.get("source", ""),
        "query": q,
        "filters_sort": fs or "",
        "total_hits": r.get("total_hits", ""),
        "retrieved_cap": r.get("retrieved_cap", ""),
    }


def to_csv(rows):
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=COLS)
    w.writeheader()
    for r in rows:
        w.writerow(_normalize(r))
    return buf.getvalue()


def to_md(rows):
    out = ["| # | Source | Query | Filters / sort | Total hits | Date |",
           "|---|--------|-------|----------------|-----------|------|"]
    for i, r in enumerate(rows, 1):
        n = _normalize(r)
        out.append(f"| {i} | {n['source']} | `{n['query']}` | {n['filters_sort']} | "
                   f"{n['total_hits']} | {n['date_run'][:10]} |")
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description="Search-log formatter / logger")
    sub = ap.add_subparsers(dest="cmd", required=True)

    a = sub.add_parser("add", help="append a manually-run search (e.g. web/grey-lit)")
    a.add_argument("logfile")
    a.add_argument("--source", required=True)
    a.add_argument("--query", required=True)
    a.add_argument("--hits", type=int)
    a.add_argument("--filters")

    f = sub.add_parser("format", help="render the log as CSV and/or markdown")
    f.add_argument("logfile")
    f.add_argument("--csv")
    f.add_argument("--md")

    args = ap.parse_args()

    if args.cmd == "add":
        rec = {"date_run": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
               "source": args.source, "query_input": args.query,
               "total_hits": args.hits}
        if args.filters:
            rec["filters"] = [args.filters]
        with open(args.logfile, "a") as fh:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
        sys.stderr.write("[searchlog] entry added\n")

    elif args.cmd == "format":
        rows = _read(args.logfile)
        if args.csv:
            with open(args.csv, "w", newline="") as fh:
                fh.write(to_csv(rows))
        if args.md:
            with open(args.md, "w") as fh:
                fh.write(to_md(rows) + "\n")
        if not args.csv and not args.md:
            print(to_md(rows))
        sys.stderr.write(f"[searchlog] {len(rows)} searches\n")


if __name__ == "__main__":
    main()
