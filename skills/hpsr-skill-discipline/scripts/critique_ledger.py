#!/usr/bin/env python3
"""Disposition ledger for an adversarial critique — build it, then enforce it.

    python critique_ledger.py --init  CRITIQUE.md  [-o ledger.md]
    python critique_ledger.py --check ledger.md
    python critique_ledger.py --packet ledger.md      # the human gate packet

A critique whose findings can be silently dropped is not a gate. This script
makes the disposition structural: every finding gets one of five routes and a
recorded outcome, and --check exits 1 if any is missing or if a `judgement`
finding has no human decision recorded. Wire --check into the skill's release
step.

Routes
  mechanical  the correction is determined by the finding -> agent fixed it
  retrieval   the gap is evidence -> critic-triggered search, logged
  judgement   choosing between defensible options -> HUMAN decides, not the agent
  limitation  real, not fixable in this run -> stated in the output
  rejected    the critic misread -> reason required, still goes to the human

--init's extraction of findings from a critique file is heuristic. It is a
starting point for a human to correct, not a count to trust: confirm the
number of rows against the critique before working from the ledger.
"""
import argparse
import os
import re
import sys

ROUTES = ("mechanical", "retrieval", "judgement", "limitation", "rejected")
HEADER = ["id", "severity", "finding", "route", "disposition", "evidence"]

TEMPLATE = """<!-- Critique disposition ledger. One row per finding, exactly one route each.
Routes: mechanical | retrieval | judgement | limitation | rejected
When the route is unclear, escalate: calling a judgement call "mechanical" is
the dangerous error; the reverse costs a reviewer a minute.

`judgement` rows require a human decision in the disposition column, written as
    human(<who>): <decision>
`rejected` rows require a reason and still appear in the human packet.
Run --check before release; it exits 1 on any gap. -->

# Critique disposition ledger

- critique file: {src}
- reviewer: <hpsr-critic | spawned read-only critic | SINGLE-SESSION (degraded)>
- verdict: <pass | revise | human decision required>
- re-critique rounds run: <0 | 1 | 2>

| id | severity | finding | route | disposition | evidence |
|----|----------|---------|-------|-------------|----------|
{rows}

## Terminal state

<released | released with stated limitations | held for human decision | should not move>

human decisions recorded: <n>   (write 0 if the gate was skipped, and say so in the output)
"""

FINDING_PATS = [
    re.compile(r"^#{2,4}\s*(?:finding\s*)?(?:F)?(\d+)[.:)\s]+(.{3,140})$", re.I),
    re.compile(r"^\s*[-*]\s+\*\*(?:finding\s*)?(\d+)[.:)]?\*\*[:\s]+(.{3,140})$", re.I),
    re.compile(r"^\s*(\d{1,2})[.)]\s+\*\*(.{3,140}?)\*\*", re.I),
]
SEV = re.compile(r"\b(critical|high|major|medium|moderate|low|minor)\b", re.I)


def extract_findings(text):
    out = []
    for line in text.splitlines():
        for pat in FINDING_PATS:
            m = pat.match(line.rstrip())
            if m:
                title = re.sub(r"\s+", " ", m.group(2)).strip(" *:—-")
                sev = SEV.search(line)
                out.append((m.group(1), sev.group(1).lower() if sev else "", title[:120]))
                break
    # de-duplicate on id, keep first
    seen, uniq = set(), []
    for fid, sev, title in out:
        if fid in seen:
            continue
        seen.add(fid)
        uniq.append((fid, sev, title))
    return uniq


def parse_rows(text):
    rows = []
    for line in text.splitlines():
        s = line.strip()
        if not s.startswith("|") or s.startswith("|--") or set(s) <= set("|- :"):
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if len(cells) < 5:
            continue
        if cells[0].lower() in ("id", "#"):
            continue
        row = dict(zip(HEADER, cells + [""] * (len(HEADER) - len(cells))))
        if row["id"].startswith("<") or not row["id"]:
            continue
        rows.append(row)
    return rows


def check(path):
    text = open(path, encoding="utf-8", errors="replace").read()
    rows = parse_rows(text)
    problems, human_decisions = [], 0

    if not rows:
        problems.append("no finding rows found — an empty ledger is not a passed gate")

    for r in rows:
        rid, route, disp = r["id"], r["route"].lower(), r["disposition"]
        if route not in ROUTES:
            problems.append(f"[{rid}] route '{r['route']}' is not one of {', '.join(ROUTES)}")
            continue
        if not disp or disp.startswith("<"):
            problems.append(f"[{rid}] route '{route}' but no disposition recorded")
            continue
        if route == "judgement":
            if re.match(r"human\s*\(", disp, re.I):
                human_decisions += 1
            else:
                problems.append(
                    f"[{rid}] judgement route needs a human decision written as "
                    f"'human(<who>): <decision>' — the agent does not decide this one")
        if route == "rejected" and len(disp.split()) < 5:
            problems.append(f"[{rid}] rejected route needs a written reason, not '{disp}'")
        if route == "retrieval" and not re.search(r"search|query|source|added|/|\.md|\.csv", disp, re.I):
            problems.append(f"[{rid}] retrieval route should point to the critic-triggered "
                            f"search or the source added")
        if route == "limitation" and not re.search(r"§|section|stated|p\.|/|\.md", disp, re.I):
            problems.append(f"[{rid}] limitation route should point to where the limitation "
                            f"is stated in the output")

    # an unfilled '<hpsr-critic | ... >' placeholder is not a named reviewer
    reviewer = None
    m = re.search(r"reviewer:[ \t]*([^\n]*)", text, re.I)
    if m and m.group(1).strip() and not m.group(1).strip().startswith("<"):
        reviewer = m.group(1).strip()
    if not reviewer:
        problems.append("reviewer not named (which critic ran, or SINGLE-SESSION if degraded)")

    # a terminal state that is still the angle-bracket placeholder does not count
    terminal = None
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("<") or s.startswith("#") or s.startswith("|"):
            continue
        if re.fullmatch(r"(released|released with stated limitations|"
                        r"held for human decision|should not move)\.?", s, re.I):
            terminal = s
            break
    if not terminal:
        problems.append("no terminal state recorded (released / released with stated "
                        "limitations / held for human decision / should not move)")

    if reviewer and re.search(r"single-session", reviewer, re.I):
        print("  note: degraded (single-session) critique — the output must say so: "
              "it does not provide independent review.")

    counts = {}
    for r in rows:
        counts[r["route"].lower()] = counts.get(r["route"].lower(), 0) + 1
    print(f"\nCritique ledger — {path}")
    print(f"{len(rows)} findings | " + ", ".join(f"{k}={v}" for k, v in sorted(counts.items())))
    print(f"human decisions recorded: {human_decisions}")
    if problems:
        print("\n  INCOMPLETE — this critique has not been dispositioned:")
        for p in problems:
            print(f"    - {p}")
        print("\n  A finding that can be silently dropped is not a gate.")
        return 1
    print("\n  All findings routed and dispositioned. This does not mean the "
          "dispositions are right — it means none were dropped.")
    return 0


def packet(path):
    rows = parse_rows(open(path, encoding="utf-8", errors="replace").read())
    order = {"critical": 0, "high": 1, "major": 1, "medium": 2, "moderate": 2, "low": 3, "minor": 3, "": 4}
    esc = [r for r in rows if r["route"].lower() in ("judgement", "rejected")]
    esc.sort(key=lambda r: order.get(r["severity"].lower(), 4))
    print("# Critique — human decision packet\n")
    print(f"{len(esc)} of {len(rows)} findings need you. Argue *against* the proposed "
          "disposition rather than confirming it; a disposition that survives an "
          "attempt to break it is worth more than one that was nodded through.\n")
    if not esc:
        print("_No findings were routed to judgement or rejected. If the critique raised "
              "anything consequential, check the triage before trusting that._")
        return 0
    for r in esc:
        print(f"## {r['id']} ({r['severity'] or 'unrated'}) — {r['route']}")
        print(f"- **Finding:** {r['finding']}")
        print(f"- **Critic's evidence:** {r['evidence'] or '(none recorded — ask why)'}")
        print(f"- **Proposed disposition:** {r['disposition']}")
        print("- **Your decision:** \n")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--init", metavar="CRITIQUE", help="build a ledger from a critique file")
    g.add_argument("--check", metavar="LEDGER", help="verify every finding is routed+dispositioned")
    g.add_argument("--packet", metavar="LEDGER", help="print the human gate packet")
    ap.add_argument("-o", "--out", help="output path for --init (default: alongside the critique)")
    args = ap.parse_args()

    if args.check:
        sys.exit(check(args.check))
    if args.packet:
        sys.exit(packet(args.packet))

    text = open(args.init, encoding="utf-8", errors="replace").read()
    found = extract_findings(text)
    if not found:
        found = [("1", "", "<finding — extraction found none; enter them by hand>")]
        note = "  ! no findings auto-extracted; fill the ledger by hand from the critique"
    else:
        note = f"  extracted {len(found)} candidate findings — confirm this against the critique"
    rows = "\n".join(f"| {fid} | {sev or '<severity>'} | {title} | <route> | <disposition> | <quote/path> |"
                     for fid, sev, title in found)
    out = args.out or os.path.join(os.path.dirname(os.path.abspath(args.init)),
                                   "critique-ledger.md")
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(TEMPLATE.format(src=os.path.basename(args.init), rows=rows))
    print(f"  wrote {out}")
    print(note)
    print("  extraction is heuristic — it is a starting point for a human, not a count to trust.")


if __name__ == "__main__":
    main()
