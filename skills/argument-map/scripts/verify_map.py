#!/usr/bin/env python3
"""Deterministic verification for an argument map (Level 1 of the ladder).

Usage:
    python verify_map.py data.json [--links] [--render map.html] [--out report.json]

Always: structural metrics, balance indicators, and the computed facts the
structure_summary must not contradict. Optional:
  --links   HTTP-check every cited URL (network required; shared cloud IPs
            can produce false "unreachable" — the report says which)
  --render  headless-render the built HTML at desktop and phone viewports via
            scripts/snapshot.js and fail on page errors (needs node+playwright)

Exit code 0 = ran clean; 1 = hard failures (dead links, render errors).
Interpretation of balance indicators is the model's job — a lopsided metric
can be the debate's real shape, but it must be looked at, not skipped.
"""
import argparse
import json
import subprocess
import sys
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path

UA = "argument-map-skill verification (policy research)"


def metrics(data):
    nodes, edges = data["nodes"], data.get("edges", [])
    by_id = {n["id"]: n for n in nodes}
    m = {}
    m["nodes_per_stance"] = dict(Counter(n["stance"] for n in nodes))
    m["edges_per_type"] = dict(Counter(e["type"] for e in edges))

    countered = Counter(e["target"] for e in edges if e["type"] == "counters")
    m["most_countered_nodes"] = [
        {"id": nid, "title": by_id[nid]["title"], "incoming_counters": c}
        for nid, c in countered.most_common(3)]

    bridge_links = Counter(e["source"] for e in edges if e["type"] == "bridges")
    m["bridge_landing_counts"] = [
        {"id": nid, "title": by_id[nid]["title"], "bridges_to": c}
        for nid, c in bridge_links.most_common()]

    # Manufactured-bridge smell test: a real bridge must reach BOTH camps.
    # One that only bridges to its own side is manufactured common ground.
    suspect = []
    for n in nodes:
        if n["stance"] != "bridge":
            continue
        reached = {by_id[e["target"]]["stance"] for e in edges
                   if e["type"] == "bridges" and e["source"] == n["id"]
                   and e["target"] in by_id}
        if not ({"pro"} <= reached and {"con"} <= reached):
            suspect.append({"id": n["id"], "title": n["title"],
                            "reaches": sorted(reached) or ["nothing"]})
    m["bridges_not_touching_both_camps"] = suspect  # empty = all bridges structurally real

    m["evidence_by_stance"] = {
        s: dict(Counter(n.get("evidence", "unset") for n in nodes if n["stance"] == s))
        for s in ("pro", "con", "bridge")}

    # False-symmetry watch: equal-size nodes can imply the sides are evidentially
    # equivalent when they aren't. Flag when the two camps' evidence profiles or
    # counts are lopsided, so the builder names it rather than letting the map imply parity.
    empirical = {"strong", "moderate", "emerging", "contested"}
    def hard_share(stance):
        ns = [n for n in nodes if n["stance"] == stance]
        strong = sum(1 for n in ns if n.get("evidence") in ("strong", "moderate"))
        return (strong, len(ns))
    pro_h, pro_n = hard_share("pro")
    con_h, con_n = hard_share("con")
    notes = []
    if pro_n and con_n and abs(pro_n - con_n) / max(pro_n, con_n) >= 0.34:
        notes.append(f"node counts differ ({pro_n} pro vs {con_n} con)")
    pv = sum(1 for n in nodes if n["stance"] == "pro" and n.get("evidence") == "values")
    cv = sum(1 for n in nodes if n["stance"] == "con" and n.get("evidence") == "values")
    if pro_n and con_n and abs((pro_h/pro_n) - (con_h/con_n)) >= 0.34:
        notes.append(f"strong/moderate-evidence share differs (pro {pro_h}/{pro_n}, con {con_h}/{con_n})")
    if abs(pv - cv) >= 2:
        notes.append(f"values-based claims concentrated on one side (pro {pv}, con {cv})")
    m["asymmetry_watch"] = {
        "lopsided": bool(notes),
        "signals": notes,
        "requires_balance_note": bool(notes) and not data.get("balance_note"),
    }

    src_by_stance = defaultdict(set)
    all_srcs = set()
    single_source = []
    for n in nodes:
        srcs = {s.get("url") or s.get("label") for s in n.get("sources", [])}
        src_by_stance[n["stance"]] |= srcs
        all_srcs |= srcs
        if len(srcs) <= 1:
            single_source.append(n["id"])
    m["unique_sources"] = len(all_srcs)
    m["sources_shared_across_camps"] = len(src_by_stance["pro"] & src_by_stance["con"])
    m["single_source_nodes"] = single_source

    # Does each camp's most-connected argument get engaged by the other side?
    for camp, other in (("pro", "con"), ("con", "pro")):
        deg = Counter()
        for e in edges:
            for end in ("source", "target"):
                if by_id.get(e[end], {}).get("stance") == camp:
                    deg[e[end]] += 1
        if deg:
            top = deg.most_common(1)[0][0]
            engaged = any(
                e["type"] == "counters" and e["target"] == top
                and by_id.get(e["source"], {}).get("stance") == other
                for e in edges)
            m[f"{camp}_top_node_engaged_by_{other}"] = {
                "node": by_id[top]["title"], "engaged": engaged}
    return m


def check_links(data):
    urls = {}
    for n in data["nodes"]:
        for s in n.get("sources", []):
            if s.get("url"):
                urls.setdefault(s["url"], []).append(n["id"])
    results = []
    for url, cited_by in urls.items():
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=20) as r:
                results.append({"url": url, "status": r.status, "cited_by": cited_by})
        except urllib.error.HTTPError as e:
            results.append({"url": url, "status": e.code, "cited_by": cited_by})
        except Exception as e:
            results.append({"url": url, "status": "unreachable", "error": str(e)[:120],
                            "cited_by": cited_by})
    return results


def render_check(html_path):
    out = []
    script = Path(__file__).parent / "snapshot.js"
    for name, w, h in (("desktop", 1600, 1000), ("phone", 390, 780)):
        png = f"/tmp/_verify_{name}.png"
        try:
            r = subprocess.run(["node", str(script), html_path, png, str(w), str(h)],
                               capture_output=True, text=True, timeout=120)
            errs = "PAGE ERRORS" in (r.stderr or "")
            out.append({"viewport": name, "ok": r.returncode == 0 and not errs,
                        "detail": (r.stderr or "").strip()[:300]})
        except Exception as e:
            out.append({"viewport": name, "ok": False, "detail": str(e)[:200]})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("data")
    ap.add_argument("--links", action="store_true")
    ap.add_argument("--render", metavar="MAP_HTML")
    ap.add_argument("--out")
    args = ap.parse_args()
    data = json.loads(Path(args.data).read_text(encoding="utf-8"))

    report = {"metrics": metrics(data)}
    hard_fail = False

    if args.links:
        report["links"] = check_links(data)
        dead = [l for l in report["links"] if isinstance(l["status"], int) and l["status"] >= 400]
        unreachable = [l for l in report["links"] if l["status"] == "unreachable"]
        if dead:
            hard_fail = True
        report["link_summary"] = {
            "checked": len(report["links"]), "dead": len(dead),
            "unreachable_from_here": len(unreachable),
            "note": "unreachable ≠ dead on shared cloud IPs; recheck dead links from a normal connection before removing"}

    if args.render:
        report["render"] = render_check(args.render)
        if any(not r["ok"] for r in report["render"]):
            hard_fail = True

    print(json.dumps(report, indent=1, ensure_ascii=False))
    print("\n--- Cross-check your structure_summary against the computed facts above "
          "(most-countered node, bridge landings, evidence balance). A summary claim "
          "the metrics contradict must be fixed before delivery.", file=sys.stderr)
    aw = report["metrics"].get("asymmetry_watch") or {}
    if aw.get("lopsided"):
        need = " — and no balance_note is set to name it" if aw.get("requires_balance_note") else ""
        print(f"--- FALSE-SYMMETRY WATCH: the two camps are lopsided ({'; '.join(aw['signals'])}){need}. "
              "Equal node sizes will imply a parity the evidence doesn't support. Add a `balance_note` "
              "stating the asymmetry, and make the structure_summary name it. ---", file=sys.stderr)
    susp = report["metrics"].get("bridges_not_touching_both_camps") or []
    if susp:
        print(f"--- {len(susp)} bridge node(s) do NOT reach both camps "
              f"({', '.join(s['id'] for s in susp)}): either they are not really "
              "bridging (fix the edges or the stance) or the map is manufacturing "
              "common ground. Resolve before delivery. ---", file=sys.stderr)
    if args.out:
        Path(args.out).write_text(json.dumps(report, indent=1, ensure_ascii=False), encoding="utf-8")
    sys.exit(1 if hard_fail else 0)


if __name__ == "__main__":
    main()
