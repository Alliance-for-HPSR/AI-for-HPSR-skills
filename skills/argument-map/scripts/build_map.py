#!/usr/bin/env python3
"""Validate argument-map data JSON and inject it into the viewer template.

Usage:
    python build_map.py data.json --out map.html [--template viewer.html]

Exits non-zero with readable errors if the data fails validation, so problems
surface before the user opens a broken map.
"""
import argparse
import json
import sys
from pathlib import Path

VALID_STANCES = {"pro", "con", "bridge"}
VALID_EDGE_TYPES = {"supports", "counters", "bridges"}
VALID_EVIDENCE = {"strong", "moderate", "contested", "emerging", "values"}


def validate(data):
    errors, warnings = [], []

    for key in ("title", "question", "nodes"):
        if not data.get(key):
            errors.append(f"Missing required field: '{key}'")
    if errors:
        return errors, warnings

    node_ids = set()
    for i, n in enumerate(data["nodes"]):
        nid = n.get("id")
        if not nid:
            errors.append(f"nodes[{i}] has no 'id'")
            continue
        if nid in node_ids:
            errors.append(f"Duplicate node id: '{nid}'")
        node_ids.add(nid)
        if n.get("stance") not in VALID_STANCES:
            errors.append(f"Node '{nid}': stance must be one of {sorted(VALID_STANCES)}")
        if not n.get("title"):
            errors.append(f"Node '{nid}' has no 'title'")
        if not n.get("summary"):
            warnings.append(f"Node '{nid}' has no 'summary'")
        ev = n.get("evidence")
        if ev and ev not in VALID_EVIDENCE:
            warnings.append(f"Node '{nid}': evidence '{ev}' not in {sorted(VALID_EVIDENCE)}")
        srcs = n.get("sources") or []
        if not srcs:
            warnings.append(f"Node '{nid}' has NO sources — grounded maps should cite at least one per node")
        for j, s in enumerate(srcs):
            if not s.get("label"):
                errors.append(f"Node '{nid}' sources[{j}] has no 'label'")

    for i, e in enumerate(data.get("edges", [])):
        for end in ("source", "target"):
            if e.get(end) not in node_ids:
                errors.append(f"edges[{i}]: '{end}' = '{e.get(end)}' is not a known node id")
        if e.get("type") not in VALID_EDGE_TYPES:
            errors.append(f"edges[{i}]: type must be one of {sorted(VALID_EDGE_TYPES)}")
        if e.get("source") == e.get("target"):
            errors.append(f"edges[{i}]: self-loop on '{e.get('source')}'")

    for p in data.get("personas", []):
        pid = p.get("id", "?")
        if not p.get("name"):
            errors.append(f"Persona '{pid}' has no 'name'")
        for nid, w in (p.get("weights") or {}).items():
            if nid not in node_ids:
                warnings.append(f"Persona '{pid}' weights unknown node '{nid}'")
            elif not isinstance(w, (int, float)) or not (0 <= w <= 1):
                errors.append(f"Persona '{pid}' weight for '{nid}' must be a number in [0,1]")
        missing = node_ids - set((p.get("weights") or {}).keys())
        if missing:
            warnings.append(f"Persona '{pid}' has no weight for {len(missing)} node(s) (they default to 0.45)")

    if not data.get("accountable"):
        warnings.append("No 'accountable' — a map that travels should name the person or "
                        "institution answerable for it (the report's accountability commitment)")
    if not data.get("purpose"):
        warnings.append("No 'purpose' — state the research/policy purpose the map serves")

    if not data.get("structure_summary"):
        warnings.append("No 'structure_summary' — the map (and its Word companion) should carry "
                        "a short narrative of how the argument structure hangs together")

    log = data.get("search_log") or []
    if not log:
        warnings.append("No 'search_log' — grounded maps should record every search run "
                        "(the viewer shows an empty log, which reads as undeclared research)")
    for i, s in enumerate(log):
        if not s.get("query") or not s.get("tool"):
            errors.append(f"search_log[{i}] needs at least 'tool' and 'query'")

    n_nodes = len(data["nodes"])
    stances = {s: sum(1 for n in data["nodes"] if n.get("stance") == s) for s in VALID_STANCES}
    # False-symmetry nudge: lopsided evidence profile without a balance_note that names it
    def _hard(st):
        ns = [n for n in data["nodes"] if n.get("stance") == st]
        return sum(1 for n in ns if n.get("evidence") in ("strong", "moderate")), len(ns)
    ph, pn = _hard("pro"); ch, cn = _hard("con")
    if pn and cn and abs((ph / pn) - (ch / cn)) >= 0.34 and not data.get("balance_note"):
        warnings.append("Camps differ markedly in evidence strength but no 'balance_note' is set — "
                        "equal node sizes will imply a parity the evidence doesn't support; name the asymmetry")
    if n_nodes < 8:
        warnings.append(f"Only {n_nodes} nodes — real debates usually need 15-30 to be credible")
    if stances["bridge"] == 0:
        warnings.append("No bridge nodes — finding bridging arguments is the point of the exercise")
    connected = {e.get("source") for e in data.get("edges", [])} | {e.get("target") for e in data.get("edges", [])}
    orphans = node_ids - connected
    if orphans:
        warnings.append(f"{len(orphans)} node(s) have no edges: {sorted(orphans)[:5]}")

    return errors, warnings


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("data", help="Path to map data JSON")
    ap.add_argument("--out", required=True, help="Output HTML path")
    ap.add_argument("--template", default=str(Path(__file__).parent.parent / "assets" / "viewer.html"))
    ap.add_argument("--csv", help="Also export a sources table (source, url, cited-by nodes) as CSV")
    args = ap.parse_args()

    data = json.loads(Path(args.data).read_text(encoding="utf-8"))
    errors, warnings = validate(data)
    for w in warnings:
        print(f"WARNING: {w}", file=sys.stderr)
    if errors:
        for e in errors:
            print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(1)

    template = Path(args.template).read_text(encoding="utf-8")
    if "__MAP_DATA__" not in template:
        print("ERROR: template has no __MAP_DATA__ placeholder", file=sys.stderr)
        sys.exit(1)
    # </script> inside strings would break the inline JSON block
    payload = json.dumps(data, ensure_ascii=False, indent=1).replace("</", "<\\/")
    Path(args.out).write_text(template.replace("__MAP_DATA__", payload), encoding="utf-8")

    if args.csv:
        import csv
        seen = {}
        for node in data["nodes"]:
            for s in node.get("sources") or []:
                key = s.get("url") or s.get("label")
                seen.setdefault(key, {"label": s.get("label", ""), "url": s.get("url", ""), "nodes": []})
                seen[key]["nodes"].append(node["title"])
        with open(args.csv, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["source", "url", "cited_by"])
            for v in seen.values():
                w.writerow([v["label"], v["url"], "; ".join(v["nodes"])])
        print(f"OK: wrote {args.csv} ({len(seen)} unique sources)")

    n, e_ = len(data["nodes"]), len(data.get("edges", []))
    p = len(data.get("personas", []))
    print(f"OK: wrote {args.out} ({n} nodes, {e_} edges, {p} personas, "
          f"{len(data.get('search_log') or [])} logged searches, {len(warnings)} warning(s))")


if __name__ == "__main__":
    main()
