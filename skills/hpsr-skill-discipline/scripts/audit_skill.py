#!/usr/bin/env python3
"""Audit a skill against the AI-for-HPSR discipline rubric (triage, not a certificate).

    python audit_skill.py PATH        # PATH is a skill folder or a .skill zip

For each of the thirteen checks it reports present / partial / absent with the
evidence lines it matched. It sees words and structure, not whether a check
actually bites — every partial/absent and a sample of present need a human's
eyes. In the spirit of the report's own verification: this tells you where to
look; it does not decide.

Exit code is 0 unless a MANDATORY check (1-4 and 11; 8 for agentic skills;
12 for skills that handle non-public material) is absent, in which case it is
1, so the script can gate a build.
"""
import argparse
import io
import json
import os
import re
import sys
import zipfile


def load_text(path):
    """Return concatenated text of SKILL.md + references, and the file/script list."""
    md_text, names = [], []
    if path.lower().endswith((".skill", ".zip")):
        with zipfile.ZipFile(path) as z:
            for n in z.namelist():
                names.append(n)
                if n.lower().endswith((".md", ".txt")):
                    md_text.append(z.read(n).decode("utf-8", "replace"))
    elif os.path.isdir(path):
        for root, _, files in os.walk(path):
            for f in files:
                rel = os.path.relpath(os.path.join(root, f), path)
                names.append(rel)
                if f.lower().endswith((".md", ".txt")):
                    with open(os.path.join(root, f), encoding="utf-8", errors="replace") as fh:
                        md_text.append(fh.read())
    else:  # a single SKILL.md
        names.append(os.path.basename(path))
        with open(path, encoding="utf-8", errors="replace") as fh:
            md_text.append(fh.read())
    return "\n".join(md_text), names


def has_script(names, *patterns):
    for n in names:
        base = n.lower()
        if "/scripts/" in "/" + base.replace(os.sep, "/") or base.endswith(".py"):
            if any(p in base for p in patterns):
                return n
    return None


def find(text, pattern):
    m = re.search(pattern, text, re.I)
    return m.group(0)[:100] if m else None


# Each check: (key, label, mandatory, strong_fn, weak_pattern)
# strong_fn(text, names) -> evidence str or None ; weak_pattern -> regex
def build_checks():
    def s_audit(t, n):
        if re.search(r"audit[_ ]?log|append-only|process log|log as you go|as it works|as the run proceeds", t, re.I):
            return find(t, r"[^\n]*(audit[_ ]?log|append-only|process log|log as you go)[^\n]*")
        return None

    def s_verify(t, n):
        scr = has_script(n, "verify", "check", "verif")
        if scr:
            return f"bundled script: {scr}"
        if re.search(r"verif\w+[^\n]{0,60}(against|source|verbatim|proportion)", t, re.I):
            return find(t, r"[^\n]*verif\w+[^\n]*(against|source|verbatim|proportion)[^\n]*")
        return None

    def s_drift(t, n):
        scr = has_script(n, "drift")
        if scr:
            return f"bundled script: {scr}"
        if re.search(r"drift", t, re.I) and re.search(r"claims? more|overstat|meaning|not just fabricat|gloss|triage", t, re.I):
            return find(t, r"[^\n]*drift[^\n]*")
        return None

    def s_defense(t, n):
        if re.search(r"defensib", t, re.I) and (re.search(r"seven", t, re.I) or
                (re.search(r"\bpurpose\b", t, re.I) and re.search(r"\baccountab", t, re.I))):
            return find(t, r"[^\n]*defensib[^\n]*")
        if re.search(r"defensibility-close", t, re.I):
            return "references assets/defensibility-close.md"
        return None

    def s_disagree(t, n):
        if re.search(r"disagree|minority|deviant|contested", t, re.I) and re.search(r"consensus|minority|contested|preserve", t, re.I):
            return find(t, r"[^\n]*(disagree|minority|contested)[^\n]*")
        return None

    def s_framing(t, n):
        if re.search(r"fram(e|ing)", t, re.I) and re.search(r"categor|scope|exclusion|default categor|surfac", t, re.I):
            return find(t, r"[^\n]*fram(e|ing)[^\n]*")
        return None

    def s_legit(t, n):
        if re.search(r"personas? are not people|preparation is not participation|legitimacy-bearing", t, re.I):
            return find(t, r"[^\n]*(personas? are not|preparation is not|legitimacy-bearing)[^\n]*")
        if re.search(r"persona", t, re.I) and re.search(r"not (a )?participant|rehearsal|stress-test", t, re.I):
            return find(t, r"[^\n]*persona[^\n]*")
        return None

    def s_gates(t, n):
        if re.search(r"decision gate|human gate|review gate|approval gate|\bgate \d|Gate \d", t) and \
           re.search(r"stake|proportion|autonomy|bounded tool|process log", t, re.I):
            return find(t, r"[^\n]*(decision gate|review gate|Gate \d|bounded tool)[^\n]*")
        return None

    def s_disclose(t, n):
        if re.search(r"disclos", t, re.I) and re.search(r"AI use|tool|limitation|how AI|data processed", t, re.I):
            return find(t, r"[^\n]*disclos[^\n]*")
        return None

    def s_nonuse(t, n):
        if re.search(r"non-use|decline|not to use|reflexiv", t, re.I) and re.search(r"record|appropriate|decline|refus", t, re.I):
            return find(t, r"[^\n]*(non-use|decline|appropriate use)[^\n]*")
        return None

    def s_critique(t, n):
        # Wants an INDEPENDENT, read-only critique that runs before the output
        # moves. A self-review instruction is deliberately only a weak match:
        # that is the anchoring failure the check exists to break.
        named = re.search(r"hpsr-critic|critique gate|adversarial (review|critic|critique)|"
                          r"critique-step|independent (methodological )?review", t, re.I)
        separate = re.search(r"no write access|read-only (review|critic|agent)|"
                             r"cannot (edit|alter|fix)|separate reviewer|"
                             r"independent reviewer|subagent", t, re.I)
        timing = re.search(r"before (the |any |this )?(substantive )?output[^\n]{0,60}"
                           r"(move|reach|deliver|release)|before it (moves|ships)|"
                           r"before the output moves", t, re.I)
        if named and (separate or timing):
            return find(t, r"[^\n]*(hpsr-critic|critique gate|adversarial (review|critic|critique)|"
                           r"independent (methodological )?review)[^\n]*")
        return None

    def s_data(t, n):
        # Wants a classification against Table 3 (or equivalent) plus a stop rule.
        classed = re.search(r"table 3|data class|class [1-5]\b|community-governed|"
                            r"sensitive or high-risk|personal or identifiable", t, re.I)
        stop = re.search(r"not suitable for entry|stop|refuse|do not (send|upload|process)|"
                         r"no public AI tools|where (your|the) data go", t, re.I)
        if classed and stop:
            return find(t, r"[^\n]*(table 3|data class|class [1-5]\b|community-governed)[^\n]*")
        return None

    def s_coverage(t, n):
        gap = re.search(r"whose knowledge|leaves out|visibility bias|well-indexed|"
                        r"non-english|grey literature|under-represented|undigiti", t, re.I)
        act = re.search(r"search|retriev|report (the )?(language|source)|source mix|coverage", t, re.I)
        if gap and act:
            return find(t, r"[^\n]*(whose knowledge|leaves out|visibility bias|non-english|grey literature)[^\n]*")
        return None

    return [
        ("audit_trail", "1. Documented process / audit trail", True, s_audit, r"document|logging|\blog\b"),
        ("verifiers", "2. Verifiers in place", True, s_verify, r"verif\w+"),
        ("drift", "3. Drift check (meaning, not fabrication)", True, s_drift, r"drift"),
        ("defensibility_close", "4. Defensibility close (seven questions)", True, s_defense, r"defensib"),
        ("disagreement", "5. Preserve disagreement", False, s_disagree, r"disagree|minority|consensus"),
        ("framing", "6. Own the framing (human)", False, s_framing, r"fram(e|ing)"),
        ("legitimacy", "7. Legitimacy-bearing work stays human", False, s_legit, r"persona|participation|stakeholder"),
        ("oversight", "8. Proportional oversight and gates", False, s_gates, r"gate|oversight|checkpoint"),
        ("disclosure", "9. Disclosure", False, s_disclose, r"disclos"),
        ("nonuse", "10. Appropriateness / non-use gate", False, s_nonuse, r"decline|non-use|appropriate"),
        ("critique", "11. Adversarial critique before output moves", True, s_critique,
         r"critic|critique|adversarial|red[- ]team|self-review"),
        ("data_class", "12. Data-class gate (Table 3)", False, s_data,
         r"sensitive|personal data|confidential|privacy|data protection"),
        ("coverage", "13. Whose knowledge is missing", False, s_coverage,
         r"equity|bias|represent"),
    ]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path", help="skill folder, .skill file, or SKILL.md")
    ap.add_argument("--json", action="store_true", help="emit JSON only")
    args = ap.parse_args()

    text, names = load_text(args.path)
    # Signals that the skill takes in non-public (Table 3 class 2-5) material.
    # Kept narrow on purpose: "patient" or "transcript" alone also appear in
    # skills that only name stakeholder groups or public media.
    personal = bool(re.search(r"interview transcript|transcripts? (of|from) interview|"
                              r"patient (data|record)|personal data|identifiable (data|information)|"
                              r"focus[- ]group|field notes|survey responses|"
                              r"open[- ]ended responses|open-ends", text, re.I))
    agentic = bool(re.search(r"subagent|parallel|Workflow tool|agent\(\)|fan-out|unattended|spawn", text, re.I))

    checks = build_checks()
    results = []
    for key, label, mand, strong_fn, weak in checks:
        ev = strong_fn(text, names)
        if ev:
            verdict = "present"
        elif re.search(weak, text, re.I):
            verdict = "partial"
            ev = "concept mentioned but not operational: " + (find(text, weak) or "")
        else:
            verdict = "absent"
            ev = None
        mandatory = mand or (key == "oversight" and agentic) or (key == "data_class" and personal)
        results.append({"check": label, "key": key, "mandatory": mandatory,
                        "verdict": verdict, "evidence": ev})

    score = sum({"present": 1.0, "partial": 0.5, "absent": 0.0}[r["verdict"]] for r in results)
    failed_mand = [r["check"] for r in results if r["mandatory"] and r["verdict"] == "absent"]

    report = {
        "path": args.path,
        "agentic": agentic,
        "handles_non_public_material": personal,
        "score": round(score, 1),
        "max_score": len(results),
        "mandatory_absent": failed_mand,
        "results": results,
        "note": ("Triage only: keyword/structure matching cannot tell a real "
                 "implementation from a mention. Read every partial/absent and "
                 "a sample of present before trusting this."),
    }

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"\nSkill discipline audit — {args.path}")
        print(f"{'agentic' if agentic else 'non-agentic'} skill | score {report['score']}/{report['max_score']}\n")
        icon = {"present": "[+]", "partial": "[~]", "absent": "[ ]"}
        for r in results:
            tag = " (MANDATORY)" if r["mandatory"] else ""
            print(f"  {icon[r['verdict']]} {r['check']}{tag}")
            if r["evidence"]:
                print(f"        {r['evidence'][:120]}")
        if failed_mand:
            print("\n  ⚠ mandatory checks ABSENT: " + "; ".join(failed_mand))
        print("\n  " + report["note"])

    sys.exit(1 if failed_mand else 0)


if __name__ == "__main__":
    main()
