#!/usr/bin/env python3
"""
build_xlsx.py — render annotation entries as an Excel workbook.

Three sheets:
  Bibliography — one row per source, all template fields, clickable links,
                 frozen header, autofilter. The working artefact.
  Summary      — counts by read level, theme, source type and provenance,
                 computed with formulas so the sheet stays live if rows are
                 edited or added.
  Search log   — every executed search (from searchlog.py's JSONL), so the
                 workbook carries its own audit trail.

Usage
-----
  python build_xlsx.py entries.json out.xlsx [--log search_log.jsonl] [--title "..."]

Then recalculate (mandatory — openpyxl writes formulas without cached values):
  python /mnt/skills/public/xlsx/scripts/recalc.py out.xlsx
"""
import argparse
import json
import sys

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

FONT = "Arial"

COLUMNS = [
    ("theme", "Theme", 22), ("first_author", "First author", 14),
    ("year", "Year", 7), ("citation", "Citation", 52), ("link", "Link", 34),
    ("source_type", "Source type", 17), ("design", "Design", 24),
    ("setting", "Setting", 20), ("read_level", "Read level", 13),
    ("provenance", "Provenance", 20), ("summary", "Summary", 62),
    ("framework", "Framework/method", 46), ("hpsr_insight", "HPSR relevance", 46),
    ("relevance", "Why included", 38), ("caveats", "Caveats", 34),
]

HEAD_FILL = PatternFill("solid", fgColor="1F3864")
HEAD_FONT = Font(name=FONT, bold=True, color="FFFFFF", size=10)
BODY_FONT = Font(name=FONT, size=10)
LINK_FONT = Font(name=FONT, size=10, color="0563C1", underline="single")
THIN = Side(style="thin", color="D9D9D9")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)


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
    return ""


def sheet_bibliography(wb, entries):
    ws = wb.active
    ws.title = "Bibliography"
    for c, (_, header, width) in enumerate(COLUMNS, 1):
        cell = ws.cell(row=1, column=c, value=header)
        cell.fill, cell.font, cell.border = HEAD_FILL, HEAD_FONT, BORDER
        cell.alignment = Alignment(vertical="center", wrap_text=True)
        ws.column_dimensions[get_column_letter(c)].width = width
    ws.row_dimensions[1].height = 28

    entries = sorted(entries, key=lambda e: ((e.get("theme") or "~"),
                                             (e.get("first_author") or "~").lower()))
    for r, e in enumerate(entries, 2):
        for c, (key, _, _) in enumerate(COLUMNS, 1):
            val = e.get(key)
            if key == "link":
                val = best_link(e)
            if val is None or str(val).strip() == "":
                val = "not reported"
            cell = ws.cell(row=r, column=c, value=val)
            cell.font, cell.border = BODY_FONT, BORDER
            cell.alignment = Alignment(vertical="top", wrap_text=True)
            if key == "link" and str(val).startswith("http"):
                cell.hyperlink = val
                cell.font = LINK_FONT
        ws.row_dimensions[r].height = 84

    last = len(entries) + 1
    ws.auto_filter.ref = f"A1:{get_column_letter(len(COLUMNS))}{last}"
    ws.freeze_panes = "A2"
    return last


def sheet_summary(wb, entries, last_row, title):
    ws = wb.create_sheet("Summary")
    ws.column_dimensions["A"].width = 34
    ws.column_dimensions["B"].width = 12
    ws["A1"] = title
    ws["A1"].font = Font(name=FONT, bold=True, size=13)
    ws["A2"] = f"{len(entries)} entries"
    ws["A2"].font = Font(name=FONT, italic=True, size=10, color="595959")

    def col_for(key):
        for i, (k, _, _) in enumerate(COLUMNS, 1):
            if k == key:
                return get_column_letter(i)
        return "A"

    row = 4

    def block(heading, key, values):
        nonlocal row
        ws.cell(row=row, column=1, value=heading).font = Font(name=FONT, bold=True, size=11)
        row += 1
        letter = col_for(key)
        rng = f"Bibliography!${letter}$2:${letter}${last_row}"
        for v in values:
            ws.cell(row=row, column=1, value=v).font = BODY_FONT
            # live formula, not a hardcoded count
            c = ws.cell(row=row, column=2, value=f'=COUNTIF({rng},A{row})')
            c.font = BODY_FONT
            row += 1
        ws.cell(row=row, column=1, value="Total").font = Font(name=FONT, bold=True, size=10)
        t = ws.cell(row=row, column=2,
                    value=f'=COUNTA(Bibliography!$D$2:$D${last_row})')
        t.font = Font(name=FONT, bold=True, size=10)
        row += 2

    def distinct(key):
        seen = []
        for e in entries:
            v = e.get(key) or "not reported"
            if v not in seen:
                seen.append(v)
        return sorted(seen)

    block("By read level", "read_level", distinct("read_level"))
    block("By theme", "theme", distinct("theme"))
    block("By source type", "source_type", distinct("source_type"))
    block("By provenance", "provenance", distinct("provenance"))

    ws.cell(row=row, column=1,
            value="Entries are AI-drafted from the retrieved sources and are a starting "
                  "point for the team to check and curate. Read level states what each "
                  "annotation rests on; annotations never claim more than that supports.")
    ws.cell(row=row, column=1).font = Font(name=FONT, italic=True, size=9, color="595959")
    ws.cell(row=row, column=1).alignment = Alignment(wrap_text=True, vertical="top")
    ws.merge_cells(start_row=row, start_column=1, end_row=row + 2, end_column=6)


def sheet_search_log(wb, log_path):
    if not log_path:
        return
    try:
        rows = [json.loads(l) for l in open(log_path) if l.strip()]
    except OSError:
        sys.stderr.write(f"[xlsx] no search log at {log_path}; skipping that sheet\n")
        return
    ws = wb.create_sheet("Search log")
    headers = ["Date run", "Source", "Query (effective)", "Filters / sort", "Total hits", "Retrieved"]
    widths = [20, 20, 74, 26, 12, 12]
    for c, (h, w) in enumerate(zip(headers, widths), 1):
        cell = ws.cell(row=1, column=c, value=h)
        cell.fill, cell.font, cell.border = HEAD_FILL, HEAD_FONT, BORDER
        cell.alignment = Alignment(vertical="center", wrap_text=True)
        ws.column_dimensions[get_column_letter(c)].width = w
    for r, rec in enumerate(rows, 2):
        fs = rec.get("sort") or ""
        if rec.get("filters"):
            fs = (fs + "; " if fs else "") + ", ".join(rec["filters"])
        vals = [rec.get("date_run", "")[:19], rec.get("source", ""),
                rec.get("query_effective") or rec.get("query_input") or "",
                fs, rec.get("total_hits", ""), rec.get("retrieved_cap", "")]
        for c, v in enumerate(vals, 1):
            cell = ws.cell(row=r, column=c, value=v)
            cell.font, cell.border = BODY_FONT, BORDER
            cell.alignment = Alignment(vertical="top", wrap_text=True)
    ws.freeze_panes = "A2"


def main():
    ap = argparse.ArgumentParser(description="Build the annotated-bibliography workbook")
    ap.add_argument("entries")
    ap.add_argument("outfile")
    ap.add_argument("--log", help="search_log.jsonl from searchlog.py / --log")
    ap.add_argument("--title", default="Annotated bibliography")
    args = ap.parse_args()

    entries = _load(args.entries)
    wb = Workbook()
    last = sheet_bibliography(wb, entries)
    sheet_summary(wb, entries, last, args.title)
    sheet_search_log(wb, args.log)
    wb.save(args.outfile)
    sys.stderr.write(f"[xlsx] wrote {args.outfile} ({len(entries)} entries)\n"
                     f"[xlsx] now run: python /mnt/skills/public/xlsx/scripts/recalc.py {args.outfile}\n")


if __name__ == "__main__":
    main()
