#!/usr/bin/env python3
"""
prisma.py — PRISMA-style record accounting + flow diagram.

Turns the merge output and a screening log into (a) the PRISMA numbers and
(b) an SVG flow diagram, so the review shows exactly what was found, deduped,
screened, excluded (with reasons), and included — the audit trail a reader needs
to trust the result.

Inputs
------
merged.json      : output of merge.py (has coverage.records_per_source_before_
                   dedupe and total_unique_after_dedupe).
screening_log.json : list (or {"records":[...]}) of screening decisions:
                   {"id": ..., "stage": "title_abstract"|"full_text",
                    "decision": "include"|"exclude", "reason": "..."}
                   Records with no full_text entry but included at title/abstract
                   are treated as included studies.

Usage
-----
  python prisma.py merged.json screening_log.json --out-svg prisma.svg --out-json prisma.json
"""
import argparse
import json
import sys
from collections import Counter


def _load(path):
    with open(path) as fh:
        data = json.load(fh)
    return data.get("records", data) if isinstance(data, dict) else data


def accounting(merged, log):
    cov = merged.get("coverage", {}) if isinstance(merged, dict) else {}
    per_source = cov.get("records_per_source_before_dedupe", {})
    identified = sum(per_source.values())
    screened = cov.get("total_unique_after_dedupe", identified)
    dupes = identified - screened

    ta = [e for e in log if e.get("stage", "title_abstract") == "title_abstract"]
    ft = [e for e in log if e.get("stage") == "full_text"]
    ta_excl = [e for e in ta if e.get("decision") == "exclude"]
    ft_excl = [e for e in ft if e.get("decision") == "exclude"]

    ta_excl_reasons = Counter(e.get("reason", "unspecified") for e in ta_excl)
    ft_excl_reasons = Counter(e.get("reason", "unspecified") for e in ft_excl)

    ft_assessed = len(ft) if ft else None
    included = len([e for e in ft if e.get("decision") == "include"]) if ft else \
        len([e for e in ta if e.get("decision") == "include"])

    return {
        "identified_by_source": per_source,
        "identified_total": identified,
        "duplicates_removed": dupes,
        "records_screened": screened,
        "records_excluded_title_abstract": len(ta_excl),
        "title_abstract_exclusion_reasons": dict(ta_excl_reasons),
        "reports_assessed_full_text": ft_assessed,
        "reports_excluded_full_text": len(ft_excl),
        "full_text_exclusion_reasons": dict(ft_excl_reasons),
        "studies_included": included,
    }


def _box(x, y, w, h, lines, fill="var(--surface,#f4f4f5)", stroke="var(--border,#3f3f46)"):
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" '
           f'fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>']
    n = len(lines)
    ly = y + h / 2 - (n - 1) * 8
    for ln in lines:
        out.append(f'<text x="{x + w/2}" y="{ly}" text-anchor="middle" '
                   f'font-family="system-ui,sans-serif" font-size="12.5" '
                   f'fill="var(--text,#18181b)">{ln}</text>')
        ly += 16
    return "".join(out)


def _arrow(x1, y1, x2, y2):
    return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" '
            f'stroke="var(--border,#3f3f46)" stroke-width="1.5" marker-end="url(#ah)"/>')


def _esc(s):
    return (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def _box_h(lines, bh=62):
    return max(bh, 24 + 16 * len(lines))


def _reasons(d, header, limit=6, width=34):
    """Header line + up to `limit` truncated 'reason: n' lines."""
    out = [header]
    for k, v in list(d.items())[:limit]:
        k = _esc(k)
        if len(k) > width:
            k = k[:width - 1] + "…"
        out.append(f"• {k}: {v}")
    extra = len(d) - limit
    if extra > 0:
        out.append(f"• (+{extra} more reasons)")
    return out


def svg(acc):
    W, mainX, mainW, sideX, sideW = 720, 60, 320, 430, 250
    y, gap, bh = 30, 46, 62
    defs = ('<defs><marker id="ah" markerWidth="9" markerHeight="9" refX="7" refY="3" '
            'orient="auto"><path d="M0,0 L7,3 L0,6 Z" fill="var(--border,#3f3f46)"/></marker></defs>')

    src = "; ".join(f"{_esc(k)} n={v}" for k, v in acc["identified_by_source"].items())
    # rows: (main_lines, side_lines_or_None, main_fill_or_None)
    rows = [
        ([f"Records identified (n={acc['identified_total']})", src],
         ["Duplicates removed", f"(n={acc['duplicates_removed']})"], None),
        ([f"Records screened (n={acc['records_screened']})"],
         _reasons(acc["title_abstract_exclusion_reasons"],
                  f"Excluded at title/abstract (n={acc['records_excluded_title_abstract']})"), None),
    ]
    if acc.get("reports_assessed_full_text"):
        rows.append((
            [f"Full text assessed (n={acc['reports_assessed_full_text']})"],
            _reasons(acc["full_text_exclusion_reasons"],
                     f"Excluded at full text (n={acc['reports_excluded_full_text']})"), None))
    rows.append(([f"Studies included (n={acc['studies_included']})"], None,
                 "var(--accent-soft,#dbeafe)"))

    body = [defs]
    cy = y
    for i, (main_lines, side_lines, fill) in enumerate(rows):
        mainH = _box_h(main_lines, bh)
        sideH = _box_h(side_lines, bh) if side_lines else 0
        row_h = max(mainH, sideH)              # row is as tall as its tallest box
        next_cy = cy + row_h + gap
        fill_kw = {"fill": fill} if fill else {}
        body.append(_box(mainX, cy, mainW, mainH, main_lines, **fill_kw))
        if side_lines:
            body.append(_box(sideX, cy, sideW, sideH, side_lines))
            body.append(_arrow(mainX + mainW, cy + mainH / 2, sideX, cy + mainH / 2))
        if i < len(rows) - 1:                  # down-arrow to the next main box
            body.append(_arrow(mainX + mainW / 2, cy + mainH, mainX + mainW / 2, next_cy))
        cy = next_cy
    total_h = int(cy - gap + 20)               # canvas sized to fit — no clipping
    return (f'<svg viewBox="0 0 {W} {total_h}" xmlns="http://www.w3.org/2000/svg">'
            + "".join(body) + "</svg>")


def main():
    ap = argparse.ArgumentParser(description="PRISMA record accounting + diagram")
    ap.add_argument("merged")
    ap.add_argument("screening_log")
    ap.add_argument("--out-svg")
    ap.add_argument("--out-json")
    args = ap.parse_args()

    with open(args.merged) as fh:
        merged = json.load(fh)
    log = _load(args.screening_log)
    acc = accounting(merged, log)

    if args.out_json:
        with open(args.out_json, "w") as fh:
            json.dump(acc, fh, indent=2)
    else:
        print(json.dumps(acc, indent=2))
    if args.out_svg:
        with open(args.out_svg, "w") as fh:
            fh.write(svg(acc))
        sys.stderr.write(f"[prisma] wrote {args.out_svg}\n")


if __name__ == "__main__":
    main()
