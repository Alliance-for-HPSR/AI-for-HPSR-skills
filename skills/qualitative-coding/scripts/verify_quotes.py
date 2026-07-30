#!/usr/bin/env python3
"""Verify quotes against source data, and triage coding anchors for drift.

Two distinct jobs, because they catch different failures.

FABRICATION CHECK (default) — is the quote a verbatim string from the source?
    python verify_quotes.py DATA --text-col COL --quotes QUOTES.json [--id-col COL]

    QUOTES.json: list of {"quote": "...", "response_id": "..."} (id optional
    but strongly recommended). Reports per quote:
      exact      - substring of the claimed response
      normalized - matches after whitespace/quote-char/case normalization
      MISSING    - not found; fix or drop it
    Exits 0 only if nothing is MISSING.

    Add --extract-from FILE [FILE ...] to pull quotes out of markdown pass or
    synthesis files instead of supplying JSON. Handles quotes containing
    nested quotation marks, which naive regex extraction silently drops.

DRIFT TRIAGE (--drift-flags) — does the code claim more than the response says?
    python verify_quotes.py DATA --text-col COL --coded CODED.json --drift-flags

    CODED.json: list of {"response_id", "codes": [...], "anchors": [...],
    "confidence", "flags"}. Emits a queue of units for a HUMAN to read at
    Gate 3. It flags nothing as wrong on its own — substring matching cannot
    detect drift. It only decides what is worth a person's attention.
"""
import argparse
import json
import re
import sys
from collections import Counter


def load(path):
    import pandas as pd
    if path.lower().endswith((".xlsx", ".xlsm")):
        return pd.read_excel(path)
    sep = "\t" if path.lower().endswith(".tsv") else ","
    return pd.read_csv(path, sep=sep, dtype=str, keep_default_na=False)


def norm(s, strip_quotes=False):
    s = str(s)
    s = s.replace("\u2019", "'").replace("\u2018", "'")
    s = s.replace("\u201c", '"').replace("\u201d", '"')
    s = s.replace("\u2013", "-").replace("\u2014", "-")
    if strip_quotes:
        s = s.replace('"', "").replace("'", "")
    s = re.sub(r"\s+", " ", s).strip().lower()
    return s


def check_in(quote, text):
    if quote in text:
        return "exact"
    # Two rungs: plain normalization, then normalization that also drops
    # quotation marks entirely. The second rung tolerates a quote whose
    # INTERNAL quote characters were mangled or dropped upstream (a genuine
    # verbatim quote that would otherwise read as MISSING) \u2014 reported under a
    # distinct label so a human can eyeball those.
    for strip_quotes, label in ((False, "normalized"), (True, "normalized-quotechars")):
        nq, nt = norm(quote, strip_quotes), norm(text, strip_quotes)
        frags = [f.strip() for f in re.split(r"\.\.\.|\u2026|\[\.\.\.?\]|\[\u2026\]", nq) if f.strip()]
        pos, ok = 0, bool(frags)
        for f in frags:
            i = nt.find(f, pos)
            if i < 0:
                ok = False
                break
            pos = i + len(f)
        if ok:
            return label
    return None


# --- quote extraction from markdown -----------------------------------------
# Naive r'"([^"]+)"' breaks on quotes containing internal quotation marks and
# silently drops them, so a quote that would have FAILED verification never
# gets checked. Anchor on the response ID marker instead and take the longest
# balanced-looking span up to the line end.
ID_QUOTE = re.compile(
    r'\[(?P<id>[A-Za-z0-9_\-]{1,24})\]\s*[:\-]?\s*(?P<open>["\u201c])(?P<q>.+?)(?P<close>["\u201d])\s*(?=$|\n|\s*[\[\(\u2014-])',
    re.MULTILINE,
)
QUOTE_ID = re.compile(
    r'(?P<open>["\u201c])(?P<q>.+?)(?P<close>["\u201d])\s*\[(?P<id>[A-Za-z0-9_\-]{1,24})\]',
    re.MULTILINE,
)


def extract_quotes(paths):
    out, seen = [], set()
    for p in paths:
        text = open(p, encoding="utf-8").read()
        for rx in (ID_QUOTE, QUOTE_ID):
            for m in rx.finditer(text):
                q = m.group("q").strip()
                if len(q) < 8:
                    continue
                key = (m.group("id"), norm(q))
                if key in seen:
                    continue
                seen.add(key)
                out.append({"quote": q, "response_id": m.group("id"), "source_file": p})
    return out


# --- drift triage ------------------------------------------------------------
SHORT_ANCHOR_WORDS = 6


def drift_queue(coded, texts):
    """Return units worth a human's attention, with the reason for each."""
    code_carriers = Counter()
    for r in coded:
        for c in r.get("codes", []) or []:
            code_carriers[c] += 1
    # On a small dataset almost every code has one carrier and almost every
    # response is short, so these two rules flag everything and triage nothing.
    # Below the threshold, just say so and let the human read the lot.
    big_enough = len(coded) >= 30

    queue = []
    for r in coded:
        rid = str(r.get("response_id"))
        src = str(texts.get(rid, ""))
        codes = r.get("codes", []) or []
        anchors = r.get("anchors", []) or []
        reasons = []

        if codes and len(codes) != len(anchors):
            reasons.append("anchor count does not match code count")
        for a in anchors:
            if len(str(a).split()) < SHORT_ANCHOR_WORDS:
                reasons.append(f"anchor under {SHORT_ANCHOR_WORDS} words: '{a}'")
        if src and anchors:
            for a in anchors:
                if norm(a) == norm(src):
                    reasons.append("anchor is the whole response: the code is a gloss, not a quotation")
                    break
        if big_enough and src and len(src.split()) < 12 and codes:
            reasons.append("very short response carrying a code")
        if str(r.get("confidence", "")).lower() == "low":
            reasons.append("coder confidence low")
        if big_enough:
            for c in codes:
                if code_carriers[c] == 1:
                    reasons.append(f"code '{c}' carried by this response alone")
        flags = str(r.get("flags", "") or "")
        if "ambiguous" in flags:
            reasons.append("flagged ambiguous by the coder")

        if reasons:
            queue.append({
                "response_id": rid,
                "codes": codes,
                "anchors": anchors,
                "response": src,
                "reasons": sorted(set(reasons)),
            })
    queue.sort(key=lambda x: -len(x["reasons"]))
    return queue


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("data_file")
    ap.add_argument("--text-col", required=True)
    ap.add_argument("--id-col", default=None)
    ap.add_argument("--quotes", default=None, help="JSON list of {quote, response_id}")
    ap.add_argument("--extract-from", nargs="+", default=None,
                    help="markdown files to pull [ID] \"quote\" pairs from")
    ap.add_argument("--coded", default=None, help="coded dataset JSON (for --drift-flags)")
    ap.add_argument("--drift-flags", action="store_true",
                    help="emit the drift-risk queue for human review at Gate 3")
    ap.add_argument("--out", default=None, help="write JSON report here as well as stdout")
    args = ap.parse_args()

    df = load(args.data_file)
    ids = df[args.id_col].astype(str) if args.id_col else df.index.astype(str)
    texts = {i: str(t) for i, t in zip(ids, df[args.text_col])}

    if args.drift_flags:
        if not args.coded:
            ap.error("--drift-flags requires --coded")
        coded = json.load(open(args.coded, encoding="utf-8"))
        q = drift_queue(coded, texts)
        report = {
            "mode": "drift_triage",
            "units_total": len(coded),
            "units_flagged": len(q),
            "small_dataset": len(coded) < 30,
            "queue": q,
            "note": ("This is triage, not detection. Substring matching cannot "
                     "detect a code that claims more than the response says. "
                     "These units need a person to read them at Gate 3."
                     + (" Fewer than 30 coded units: two heuristics are "
                        "suppressed because they would flag everything. On a "
                        "dataset this size, read all of it."
                        if len(coded) < 30 else "")),
        }
    else:
        quotes = extract_quotes(args.extract_from) if args.extract_from else \
            json.load(open(args.quotes, encoding="utf-8"))
        results, missing = [], 0
        for q in quotes:
            quote, rid = q["quote"], (str(q["response_id"]) if q.get("response_id") else None)
            if rid and rid in texts:
                status = check_in(quote, texts[rid])
            else:
                status = next((s for t in texts.values() if (s := check_in(quote, t))), None)
            if status is None:
                missing += 1
            results.append({**q, "status": status or "MISSING"})
        report = {
            "mode": "fabrication_check",
            "checked": len(results),
            "exact": sum(1 for r in results if r["status"] == "exact"),
            "normalized": sum(1 for r in results if r["status"] == "normalized"),
            "missing": missing,
            "results": results,
            "note": ("Verbatim is not faithful. This confirms the string exists "
                     "in the source; it does not confirm the code built on it "
                     "is right. Run --drift-flags for that."),
        }

    js = json.dumps(report, indent=2, ensure_ascii=False)
    print(js)
    if args.out:
        open(args.out, "w", encoding="utf-8").write(js)
    sys.exit(1 if report.get("missing") else 0)


if __name__ == "__main__":
    main()
