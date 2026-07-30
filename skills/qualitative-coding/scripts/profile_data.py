#!/usr/bin/env python3
"""Profile a free-text dataset before coding (Phase 0 intake).

Usage:
    python profile_data.py DATA_FILE --text-col COLNAME [--id-col COLNAME]

Accepts .csv, .tsv, .xlsx. Prints a JSON profile: counts, empty/junk rate,
length distribution, duplicate count, and a crude language hint. Exits
nonzero if the text column is missing.
"""
import argparse
import json
import re
import sys
import unicodedata


def load(path):
    import pandas as pd
    if path.lower().endswith((".xlsx", ".xlsm")):
        return pd.read_excel(path)
    sep = "\t" if path.lower().endswith(".tsv") else ","
    return pd.read_csv(path, sep=sep, dtype=str, keep_default_na=False)


JUNK_RE = re.compile(r"^[\W_]*$|^(n/?a|none|nil|nothing|no|-|\.|idk|na)$", re.I)

# very rough script-block detector for a language *hint* only
def script_hint(text):
    counts = {}
    for ch in text:
        if ch.isalpha():
            name = unicodedata.name(ch, "")
            block = name.split(" ")[0] if name else "OTHER"
            counts[block] = counts.get(block, 0) + 1
    return max(counts, key=counts.get) if counts else "NONE"


# Items whose wording presupposes an answer. Null and refusing responses to
# these are FINDINGS, not missing data — a report that lists only what was
# named will overstate how much of the thing exists.
LEADING_RE = re.compile(
    r"\b(what|which|describe|list|name|give|share|tell us about)\b[^?]{0,80}?"
    r"\b(positive|good|successful|effective|innovative|promising|helpful|"
    r"beneficial|improvement|benefit|strength|best practice|success)\b"
    r"|\bhave you (seen|observed|noticed|experienced|benefited)\b"
    r"|\bhow (has|have|did) [^?]{0,60}\b(help|improve|benefit|strengthen)",
    re.I)


def leading_check(label):
    """Return a warning if a question/column label presupposes its answer."""
    if label and LEADING_RE.search(str(label)):
        return (f"'{label}' presupposes its answer. Null and refusing responses "
                "to it are findings, not missing data. Make sure the codebook "
                "has somewhere for them to go, and say so at Gate 1.")
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("data_file")
    ap.add_argument("--text-col", required=True)
    ap.add_argument("--id-col", default=None)
    ap.add_argument("--primary-language", default=None,
                    help="ISO code or name of the corpus's expected language; "
                         "units detected as other carry elevated risk")
    ap.add_argument("--question-label", default=None,
                    help="the question text as respondents saw it, for the "
                         "leading-question check (defaults to the column name)")
    args = ap.parse_args()

    df = load(args.data_file)
    if args.text_col not in df.columns:
        print(json.dumps({"error": f"column '{args.text_col}' not found",
                          "columns": list(df.columns)}))
        sys.exit(1)

    texts = df[args.text_col].astype(str).fillna("")
    stripped = texts.str.strip()
    n = len(df)
    empty = int((stripped == "").sum() + stripped.str.lower().isin(["nan", "none"]).sum())
    junk = int(stripped.apply(lambda t: bool(JUNK_RE.match(t))).sum()) - 0
    lengths = stripped.str.split().str.len()
    nonempty = stripped[stripped != ""]
    hints = nonempty.head(500).apply(script_hint).value_counts().to_dict()

    # --- duplicate submissions: match on normalized text so near-duplicates
    # (case / whitespace / punctuation variants) surface too, not only exact
    # copies. Group on the normalized key but show the original text.
    dup_key = (nonempty.str.lower()
                       .str.replace(r"[\W_]+", " ", regex=True)
                       .str.strip())
    dup_mask = dup_key.duplicated(keep=False)
    dup_groups = []
    if dup_mask.any():
        idx = df[args.id_col].astype(str) if (args.id_col and args.id_col in df.columns) \
            else df.index.astype(str)
        for _, grp in nonempty[dup_mask].groupby(dup_key[dup_mask]):
            dup_groups.append({"ids": [idx[i] for i in grp.index],
                               "n": len(grp), "text": grp.iloc[0][:160]})
    dup_groups.sort(key=lambda g: -g["n"])

    # --- non-primary-language units: elevated misclassification risk
    lang_risk = None
    if args.primary_language:
        try:
            from langdetect import detect, DetectorFactory
            DetectorFactory.seed = 0
            want = args.primary_language.lower()[:2]
            other = []
            idx = df[args.id_col].astype(str) if (args.id_col and args.id_col in df.columns) \
                else df.index.astype(str)
            for i, t in zip(idx[nonempty.index], nonempty):
                if len(str(t).split()) < 5:
                    continue          # too short to detect reliably
                try:
                    lg = detect(str(t))
                except Exception:
                    continue
                if lg[:2] != want:
                    other.append({"id": i, "detected": lg})
            lang_risk = {
                "primary_language": args.primary_language,
                "units_detected_other": len(other),
                "units": other[:50],
                "warning": ("Model performance degrades across languages, "
                            "dialects and domain vocabularies. These units carry "
                            "elevated misclassification and smoothing risk. Code "
                            "them in the original where competent, carry the flag "
                            "into the coded dataset and the report, and never "
                            "quote only a translation."),
            }
        except ImportError:
            lang_risk = {"error": "langdetect not installed; "
                                  "pip install langdetect, or inspect manually"}

    profile = {
        "rows": n,
        "columns": list(df.columns),
        "empty_or_nanlike": empty,
        "junk_like (na/none/punct-only)": junk,
        "usable_estimate": n - max(empty, junk),
        "duplicate_nonempty_texts": int(dup_key.duplicated().sum()),
        "duplicate_groups": dup_groups[:20],
        "word_length": {
            "min": int(lengths.min()) if n else 0,
            "median": float(lengths.median()) if n else 0,
            "p90": float(lengths.quantile(0.9)) if n else 0,
            "max": int(lengths.max()) if n else 0,
        },
        "script_hint_top_blocks": hints,
        "has_id_col": bool(args.id_col and args.id_col in df.columns),
        "language_risk": lang_risk,
        "leading_question_warning": leading_check(args.question_label or args.text_col),
    }
    profile["gate_1_decisions_needed"] = [w for w in [
        profile["leading_question_warning"],
        (f"{lang_risk['units_detected_other']} units are not in "
         f"{args.primary_language}; decide how they are coded and quoted."
         if lang_risk and lang_risk.get("units_detected_other") else None),
        (f"{len(dup_groups)} duplicate submission group(s) found; decide whether "
         "to treat them as one respondent or several."
         if dup_groups else None),
    ] if w]
    print(json.dumps(profile, indent=2, default=str))


if __name__ == "__main__":
    main()
