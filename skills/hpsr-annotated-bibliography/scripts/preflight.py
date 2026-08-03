#!/usr/bin/env python3
"""
preflight.py — the deliverables cannot be built until the run's artefacts exist
and pass. Run this immediately before build_docx.js / build_xlsx.py.

The ann-bib skill has the check machinery (`annotate.py --check`, `verify.py`,
the search log, the audit log). This makes them *preconditions* rather than
instructions, so the model cannot ship a bibliography whose completeness check was
never run, whose verification was declared "outstanding", or whose snowball round
silently didn't happen. Lighter than the rapid-review preflight — no PRISMA
accounting and no confidence ratings to reconcile here — but the same architecture:
artefacts gate the build.

Usage
-----
  python preflight.py entries.json --run-dir .
Exit code is non-zero if BLOCKED.
"""
import argparse
import json
import os
import sys

import annotate  # reuse the completeness check


def _load(path):
    if not path or not os.path.exists(path):
        return None
    with open(path) as fh:
        txt = fh.read().strip()
    if not txt:
        return None
    try:
        return json.loads(txt)
    except json.JSONDecodeError:
        return [json.loads(l) for l in txt.splitlines() if l.strip()]


def _first(run_dir, names):
    for n in names:
        p = os.path.join(run_dir, n)
        if os.path.exists(p):
            return p
    return None


def main():
    ap = argparse.ArgumentParser(description="Ann-bib build preflight gate")
    ap.add_argument("entries")
    ap.add_argument("--run-dir", default=".")
    ap.add_argument("--verification"); ap.add_argument("--snowball")
    ap.add_argument("--audit-log"); ap.add_argument("--search-log")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    rd = a.run_dir
    blockers, warnings = [], []

    # 1. completeness — every entry has link, summary, read_level, provenance, HPSR insight
    entries = annotate._load(a.entries)
    problems = annotate.check(entries)
    if problems:
        blockers.append(f"{len(problems)} completeness problem(s) from annotate --check "
                        "(links / summaries / provenance / read levels / HPSR insight). "
                        "First: " + problems[0])

    # 2. verification actually ran (not "outstanding")
    verification = _load(a.verification or _first(rd, ["verification.json", "to_verify.json"]))
    if verification is None:
        blockers.append("verification sample missing — run verify.py and fill the "
                        "`verified` fields; 'outstanding' is not a verification.")
    else:
        items = verification.get("to_verify") if isinstance(verification, dict) else verification
        checked = [x for x in (items or []) if x.get("verified") is not None]
        if not checked:
            blockers.append(f"verification sample exists ({len(items or [])} items) but none "
                            "are marked verified — declared, not done.")
        elif len(checked) < len(items):
            warnings.append(f"verification partial: {len(checked)}/{len(items)} checked.")

    # 3. snowball ran or is declared skipped
    snowball = _load(a.snowball or _first(rd, ["snowball.json"]))
    scope = _load(_first(rd, ["scope.json"]))
    audit_path = a.audit_log or _first(rd, ["AUDIT_LOG.md"])
    audit_txt = open(audit_path).read().lower() if audit_path else ""
    declared = (isinstance(scope, dict) and any("snowball" in str(s).lower()
                for s in scope.get("shortcuts", scope.get("skipped", [])))) \
        or ("snowball" in audit_txt and "skip" in audit_txt)
    if snowball is None and not declared:
        blockers.append("snowballing neither ran (no snowball.json) nor is declared "
                        "skipped in scope.json / AUDIT_LOG.md — it may not silently "
                        "not-happen.")

    # 4. audit log exists (the trail is a required output)
    if not audit_path:
        blockers.append("AUDIT_LOG.md missing — the run's audit trail is a required "
                        "artefact, kept as the run proceeds (references/audit-log.md).")

    # 5. search log exists
    if not (a.search_log or _first(rd, ["search_log.jsonl", "search_log.json"])):
        warnings.append("no search_log found — the appendix/log should ship with the "
                        "bibliography.")

    status = "BLOCK" if blockers else "PASS"
    if a.json:
        print(json.dumps({"status": status, "blockers": blockers, "warnings": warnings}, indent=2))
    else:
        print(f"PREFLIGHT: {status}")
        for x in blockers:
            print(f"  ✗ BLOCK  {x}")
        for x in warnings:
            print(f"  ! warn   {x}")
        print("  → build the deliverables." if status == "PASS"
              else "  → produce the missing artefact by running its tool; do NOT build.")
    sys.exit(1 if blockers else 0)


if __name__ == "__main__":
    main()
