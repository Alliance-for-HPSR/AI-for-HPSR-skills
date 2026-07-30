#!/usr/bin/env python3
"""Tier-1 deterministic verification for an AIIM matrix.

Usage: python3 verify_data.py data.json [research-log.csv] [--skip-links]

Checks (computed, not vibes):
  schema      — required fields, score ranges, valid confidence values, <=8 types
  balance     — axis spread (timid-clustering detector), opponents present,
                influential set size, press-only share, evidence-grade
                distribution per quadrant (a camp evidenced only by press is
                either the debate's real shape or the matrix's bias — surface it)
  links       — every cited URL fetched with a browser UA and status-coded
  log         — research log exists, contains searches and discarded rows,
                and every cited URL appears in it (the accountability crosscheck)
  consistency — computable claims: plotted/parked/influential counts, every
                plotted actor evidenced (or explicitly user-provided), parked
                actors carry a reason

Writes verification-report.json next to data.json and prints a PASS/WARN/FAIL
summary. Exit code 1 if any FAIL.
"""
import csv
import json
import statistics
import subprocess
import sys
from pathlib import Path

UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0 Safari/537.36")
BOT_BLOCK_OK = (403, 406, 429)   # acceptable only for verbatim-copied URLs
STYPES = {"official", "institutional", "academic", "press", "social", "user-provided"}

results = []


def check(level, code, msg):
    results.append({"level": level, "check": code, "message": msg})


def quadrant(a):
    v = "high-align" if a["alignment"] >= 50 else "low-align"
    h = "high-interest" if a["interest"] >= 50 else "low-interest"
    return f"{v}/{h}"


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    skip_links = "--skip-links" in sys.argv
    data_path = Path(args[0])
    log_path = Path(args[1]) if len(args) > 1 else data_path.parent / "research-log.csv"
    d = json.load(open(data_path))
    actors = d.get("actors", [])
    plotted = [a for a in actors if not a.get("parked")]
    parked = [a for a in actors if a.get("parked")]

    # ---- schema ----
    for a in actors:
        nm = a.get("name", "<unnamed>")
        for f in ("id", "name", "type", "interest", "alignment"):
            if f not in a:
                check("FAIL", "schema", f"{nm}: missing field '{f}'")
        if not (0 <= a.get("interest", -1) <= 100 and 0 <= a.get("alignment", -1) <= 100):
            check("FAIL", "schema", f"{nm}: scores out of 0-100 range")
        if a.get("confidence") not in ("high", "medium", "low", None):
            check("FAIL", "schema", f"{nm}: invalid confidence '{a.get('confidence')}'")
    if len(d.get("types", [])) > 8:
        check("FAIL", "schema", f"{len(d['types'])} types — palette has 8 slots, fold rarities into Other")
    if not d.get("objective"):
        check("FAIL", "schema", "no policy objective in data")

    # ---- balance ----
    if len(plotted) >= 4:
        for axis in ("alignment", "interest"):
            vals = [a[axis] for a in plotted]
            rng, sd = max(vals) - min(vals), statistics.pstdev(vals)
            if rng < 50 or sd < 15:
                check("WARN", "balance",
                      f"timid {axis} spread (range {rng}, sd {sd:.0f}) — real policy spaces "
                      "have champions, opponents and bystanders")
            else:
                check("PASS", "balance", f"{axis} spread healthy (range {rng}, sd {sd:.0f})")
    opponents = [a for a in plotted if a["alignment"] < 40 and a["interest"] > 60]
    if not opponents:
        check("WARN", "balance", "no opponents (low-align/high-interest) — interest may have "
              "been confused with alignment, or research missed the opposition")
    else:
        check("PASS", "balance", f"{len(opponents)} opponent(s) present")
    inf = [a for a in plotted if a.get("influential")]
    if not 3 <= len(inf) <= 6:
        check("WARN", "balance", f"influential set = {len(inf)} (typically 3-6)")
    else:
        check("PASS", "balance", f"influential set = {len(inf)}")

    # elite-skew check (the report's visibility-bias warning): AIIM over web sources
    # predictably over-represents policy elites. Count the community/implementer side.
    sided = [a for a in actors if a.get("side") in ("elite", "frontline")]
    frontline = [a for a in actors if a.get("side") == "frontline"]
    elite = [a for a in actors if a.get("side") == "elite"]
    if not sided:
        check("WARN", "balance", "no actor has a 'side' tag — can't check elite skew; tag "
              "each actor elite/frontline so community-vs-elite coverage is computable")
    elif not frontline:
        check("WARN", "balance", "elite skew: zero frontline/community actors on the matrix — "
              "affected populations, implementers, subnational and consumer voices are absent; "
              "add them or park them with reasons, and state the skew in the outputs")
    else:
        # compare evidence grade: are frontline actors systematically thinner?
        def has_strong(a):
            return any(e.get("stype") in ("official", "institutional", "academic")
                       for e in a.get("evidence", []))
        fl_strong = sum(has_strong(a) for a in frontline)
        el_strong = sum(has_strong(a) for a in elite)
        note = (f"{len(frontline)} frontline vs {len(elite)} elite actors; "
                f"strong-sourced {fl_strong}/{len(frontline)} frontline vs "
                f"{el_strong}/{len(elite)} elite")
        if len(frontline) < max(1, len(elite) // 4) or (frontline and fl_strong == 0):
            check("WARN", "balance", f"elite skew likely — {note}. Surface which categories "
                  "are thin and why (usually what's documented online, not who matters)")
        else:
            check("PASS", "balance", f"community/elite coverage present — {note}")

    # evidence-grade distribution per quadrant (needs evidence[].stype where known)
    dist, unknown = {}, 0
    for a in plotted:
        evs = a.get("evidence", [])
        stypes = {e.get("stype") for e in evs if e.get("stype") in STYPES}
        if not stypes and evs:
            unknown += 1
        q = quadrant(a)
        dist.setdefault(q, []).append(stypes or {"unknown"})
    for q, sets in dist.items():
        graded = [s for s in sets if s != {"unknown"}]
        if graded and all(s <= {"press", "social"} for s in graded):
            check("WARN", "balance", f"every graded actor in {q} rests on press/social only — "
                  "surface this: it is either the quadrant's real evidence base or the matrix's bias")
    if unknown:
        check("WARN", "balance", f"{unknown} actor(s) have evidence without stype tags — "
              "tag evidence items so grade distribution is computable")
    pressers = [a["name"] for a in plotted
                if a.get("evidence") and all(e.get("stype") in ("press", "social")
                                             for e in a["evidence"] if e.get("stype"))
                and any(e.get("stype") for e in a["evidence"])
                and a.get("confidence") == "high"]
    for nm in pressers:
        check("FAIL", "balance", f"{nm}: press/social-only evidence but confidence=high — "
              "the skill caps press-only positions below high")

    # ---- consistency ----
    for a in plotted:
        if not a.get("positionality"):
            check("FAIL", "consistency", f"{a['name']}: plotted with no positionality")
        evs = a.get("evidence", [])
        if not evs:
            check("FAIL", "consistency", f"{a['name']}: plotted with no evidence at all")
        elif not any(e.get("url") or str(e.get("label", "")).lower().startswith("user-provided")
                     for e in evs):
            check("WARN", "consistency", f"{a['name']}: no URL-backed or user-provided evidence")
    for a in parked:
        if not a.get("positionality"):
            check("WARN", "consistency", f"{a['name']}: parked with no reason recorded")
    check("PASS", "consistency",
          f"counts: {len(plotted)} plotted, {len(parked)} parked, {len(inf)} influential")

    # ---- research log ----
    urls = sorted({e["url"] for a in actors for e in a.get("evidence", []) if e.get("url")})
    if not log_path.exists():
        check("FAIL", "log", f"research log not found at {log_path}")
        log_urls = set()
    else:
        rows = list(csv.DictReader(open(log_path)))
        log_urls = {r.get("url", "").strip() for r in rows}
        n_search = sum(1 for r in rows if r.get("type") == "search")
        n_disc = sum(1 for r in rows if str(r.get("used", "")).lower().startswith("discard"))
        if n_search == 0:
            check("WARN", "log", "no search queries logged — the log should show how sources were found")
        if n_disc == 0:
            check("WARN", "log", "no discarded sources logged — a log with no dead ends usually "
                  "means it was reconstructed after the fact")
        if n_search and n_disc:
            check("PASS", "log", f"{len(rows)} rows: {n_search} searches, {n_disc} discarded")
        missing = [u for u in urls if u not in log_urls]
        if missing:
            check("WARN", "log", f"{len(missing)} cited URL(s) absent from the log (first: {missing[0]})")
        else:
            check("PASS", "log", "every cited URL appears in the research log")

    # ---- links ----
    if skip_links:
        check("WARN", "links", "link check skipped by flag")
    else:
        bad = 0
        for u in urls:
            try:
                r = subprocess.run(
                    ["curl", "-sIL", "-o", "/dev/null", "-w", "%{http_code}",
                     "--max-time", "20", "-A", UA, u],
                    capture_output=True, text=True, timeout=30)
                code = int(r.stdout.strip() or 0)
            except Exception:
                code = 0
            if code and code < 400:
                pass
            elif code in BOT_BLOCK_OK:
                check("WARN", "links", f"{code} (likely bot-block) {u} — acceptable only if "
                      "copied verbatim from a search/fetch this session")
            else:
                bad += 1
                check("FAIL", "links", f"{code or 'unreachable'} {u}")
        check("PASS" if bad == 0 else "FAIL", "links",
              f"{len(urls)} URLs checked, {bad} hard failure(s)")

    # ---- report ----
    summary = {lvl: sum(1 for r in results if r["level"] == lvl)
               for lvl in ("PASS", "WARN", "FAIL")}
    out = data_path.parent / "verification-report.json"
    json.dump({"summary": summary, "checks": results}, open(out, "w"), indent=1)
    for r in results:
        if r["level"] != "PASS":
            print(f"{r['level']:4} [{r['check']}] {r['message']}")
    print(f"\n{summary['PASS']} pass / {summary['WARN']} warn / {summary['FAIL']} fail "
          f"→ {out}")
    sys.exit(1 if summary["FAIL"] else 0)


if __name__ == "__main__":
    main()
