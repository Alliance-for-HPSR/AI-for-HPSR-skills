#!/usr/bin/env python3
"""
preflight.py — the report cannot be built until the run's artefacts exist and
reconcile. Run this immediately before assembling the report.

The skill has the machinery (prisma.py, searchlog.py, verify.py, extract.py,
snowball.py). This makes the artefacts those tools produce *preconditions*, so the
model cannot substitute prose for a computed number, claim a stage "complete" while
its log says otherwise, or ship a report missing its extraction table. If preflight
BLOCKS, do not build the report — produce the missing artefact by running the tool.

What it enforces
----------------
- **PRISMA numbers are computed, not typed.** `prisma.json` must exist (from
  prisma.py) and its accounting must reconcile (identified − duplicates = screened;
  screened − excluded = assessed; assessed − excluded = included). Catches the
  "four sums are wrong" failure directly.
- **"Complete" must be earned.** If any search-log row is `pending` (or missing its
  hit count), `search_complete` is false and the report may not use the word
  "complete" for the search.
- **Verification actually ran.** A verify.py sample with its `verified` fields
  filled must exist — not "outstanding".
- **The extraction table exists** (extract.py CSV with rows) — not a reference list
  standing in for it.
- **Snowballing ran or is declared skipped** in scope.json's shortcuts — it may not
  silently not-happen.

Usage
-----
  python preflight.py --run-dir .            # look for standard filenames
  python preflight.py --prisma prisma.json --search-log search_log.jsonl \\
      --extraction extraction.csv --verification verification.json \\
      --snowball snowball.json --scope scope.json
Exit code is non-zero if BLOCKED.
"""
import argparse
import csv
import json
import os
import sys


def _load_json(path):
    if not path or not os.path.exists(path):
        return None
    with open(path) as fh:
        txt = fh.read().strip()
    if not txt:
        return None
    # tolerate JSONL
    try:
        return json.loads(txt)
    except json.JSONDecodeError:
        return [json.loads(l) for l in txt.splitlines() if l.strip()]


def _first_existing(run_dir, names):
    for n in names:
        p = os.path.join(run_dir, n)
        if os.path.exists(p):
            return p
    return None


def check_prisma(prisma):
    """Return (blockers, warnings, search_note). Reconcile the accounting."""
    b, w = [], []
    if prisma is None:
        b.append("prisma.json missing — PRISMA numbers must be computed by "
                 "prisma.py from the screening log, never typed. No report without it.")
        return b, w
    g = prisma.get
    def n(k):
        v = g(k)
        return v if isinstance(v, (int, float)) else None
    idt, dup, scr = n("identified_total"), n("duplicates_removed"), n("records_screened")
    ta_x = n("records_excluded_title_abstract")
    ft_a, ft_x = n("reports_assessed_full_text"), n("reports_excluded_full_text")
    inc = n("studies_included")

    if None in (idt, dup, scr):
        b.append("prisma.json is missing identified/duplicates/screened counts.")
    elif idt - dup != scr:
        b.append(f"PRISMA does not reconcile: identified ({idt}) − duplicates ({dup}) "
                 f"= {idt - dup}, but records_screened = {scr}.")
    if scr is not None and ta_x is not None and ft_a is not None:
        if scr - ta_x != ft_a:
            b.append(f"PRISMA does not reconcile: screened ({scr}) − excluded at "
                     f"title/abstract ({ta_x}) = {scr - ta_x}, but full-text "
                     f"assessed = {ft_a}.")
    if ft_a is not None and ft_x is not None and inc is not None:
        if ft_a - ft_x != inc:
            b.append(f"PRISMA does not reconcile: full-text assessed ({ft_a}) − "
                     f"excluded ({ft_x}) = {ft_a - ft_x}, but studies_included = {inc}.")
    return b, w


def check_search_log(search_log):
    """Any pending/incomplete row blocks the word 'complete'."""
    b, w = [], []
    search_complete = True
    if not search_log:
        b.append("search_log missing — no search appendix, and no way to tell "
                 "whether the search is complete. Log searches with searchlog.py / --log.")
        return b, w, False
    rows = search_log if isinstance(search_log, list) else [search_log]
    pending = []
    for r in rows:
        status = str(r.get("status", "")).lower()
        hits = r.get("total_hits", r.get("hits"))
        if status in ("pending", "todo", "incomplete") or hits in (None, "", "pending"):
            pending.append(r.get("source") or r.get("query_effective") or r.get("query") or "?")
    if pending:
        search_complete = False
        w.append(f"search-log has {len(pending)} pending/incomplete row(s): "
                 f"{', '.join(str(p)[:40] for p in pending[:6])}. "
                 "The report may NOT describe the search as 'complete'.")
    return b, w, search_complete


def check_verification(verification):
    b, w = [], []
    if verification is None:
        b.append("verification sample missing — run verify.py and fill the "
                 "`verified` fields. 'Outstanding' is not a verification.")
        return b, w
    items = verification.get("to_verify") if isinstance(verification, dict) else verification
    if not items:
        b.append("verification artefact has no items — verify.py was not run.")
        return b, w
    checked = [x for x in items if x.get("verified") is not None]
    if not checked:
        b.append(f"verification sample exists ({len(items)} items) but none are "
                 "marked verified — the check was declared, not done.")
    elif len(checked) < len(items):
        w.append(f"verification partial: {len(checked)}/{len(items)} items checked.")
    return b, w


def check_extraction(path):
    b, w = [], []
    if not path or not os.path.exists(path):
        b.append("extraction table missing — extract.py must produce the per-study "
                 "CSV. A reference list is not an extraction table.")
        return b, w
    with open(path, newline="") as fh:
        rows = list(csv.DictReader(fh))
    if not rows:
        b.append("extraction CSV has no rows.")
        return b, w
    cols = set(rows[0].keys())
    for required in ("effect_size", "read_level", "link"):
        if required not in cols:
            w.append(f"extraction CSV missing the '{required}' column.")
    return b, w


def check_snowball(snowball, scope):
    b, w = [], []
    if snowball is not None:
        return b, w
    skipped = []
    if isinstance(scope, dict):
        skipped = [str(s).lower() for s in scope.get("shortcuts", scope.get("skipped", []))]
    if any("snowball" in s for s in skipped):
        w.append("snowballing declared skipped in scope shortcuts — allowed, but say "
                 "so in 'shortcuts taken'.")
    else:
        b.append("snowballing neither ran (no snowball.json) nor is declared as a "
                 "skipped shortcut in scope.json — it may not silently not-happen.")
    return b, w


def main():
    ap = argparse.ArgumentParser(description="Report-build preflight gate")
    ap.add_argument("--run-dir", default=".")
    ap.add_argument("--prisma"); ap.add_argument("--search-log")
    ap.add_argument("--verification"); ap.add_argument("--extraction")
    ap.add_argument("--snowball"); ap.add_argument("--scope")
    ap.add_argument("--json", action="store_true", help="emit machine-readable result")
    a = ap.parse_args()
    rd = a.run_dir

    prisma = _load_json(a.prisma or _first_existing(rd, ["prisma.json"]))
    search_log = _load_json(a.search_log or _first_existing(rd, ["search_log.jsonl", "search_log.json"]))
    verification = _load_json(a.verification or _first_existing(rd, ["verification.json", "to_verify.json"]))
    scope = _load_json(a.scope or _first_existing(rd, ["scope.json"]))
    snowball = _load_json(a.snowball or _first_existing(rd, ["snowball.json"]))
    extraction = a.extraction or _first_existing(rd, ["extraction.csv"])

    blockers, warnings = [], []
    pb, pw = check_prisma(prisma); blockers += pb; warnings += pw
    sb, sw, search_complete = check_search_log(search_log); blockers += sb; warnings += sw
    vb, vw = check_verification(verification); blockers += vb; warnings += vw
    eb, ew = check_extraction(extraction); blockers += eb; warnings += ew
    nb, nw = check_snowball(snowball, scope); blockers += nb; warnings += nw

    status = "BLOCK" if blockers else "PASS"
    result = {"status": status, "search_complete": search_complete,
              "blockers": blockers, "warnings": warnings}
    if a.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"PREFLIGHT: {status}"
              + ("" if search_complete else "  (search NOT complete — 'complete' is unavailable)"))
        for x in blockers:
            print(f"  ✗ BLOCK  {x}")
        for x in warnings:
            print(f"  ! warn   {x}")
        if status == "PASS":
            print("  → artefacts present and reconcile; the report may be built.")
        else:
            print("  → produce the missing/failed artefact with its tool; do NOT build the report.")
    sys.exit(1 if blockers else 0)


if __name__ == "__main__":
    main()
