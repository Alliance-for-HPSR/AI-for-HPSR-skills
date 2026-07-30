# The standardized annotation template

Every entry is written against the **same template**, in the same order, at
roughly the same length. That consistency is what makes an annotated bibliography
usable — a reader can scan the same field across forty entries and compare them.
A pile of free-form paragraphs of varying shape is a reading list, not an
annotated bibliography.

This follows the template used to build the AI-for-HPSR manual's own annotated
bibliography: AI extracts **metadata, summary, methodological framework and
HPSR-distinctive insight** from each source against a standard structure, and the
editorial team checks and curates each entry.

## Fields

| Field | What goes in it | Length |
|---|---|---|
| `citation` | Full reference (Vancouver-ish), author-year-title-venue | 1 line |
| `link` | **Resolvable URL** — DOI → PMC → PubMed → source URL | 1 line |
| `source_type` | journal article / systematic review / preprint / grey report / thesis / book chapter | 1 phrase |
| `design` | The study design or document type (e.g. mixed-methods case study, umbrella review, policy analysis, modelling study) | 1 phrase |
| `setting` | Country/region and system level; "multi-country" or "global" where apt; "n/a" for conceptual work | 1 phrase |
| `summary` | **What the source says** — its object, approach and main findings, in your own words | 2–4 sentences |
| `framework` | **The methodological or conceptual framework it uses or offers** — named framework, theory, method, or analytic device a reader could borrow | 1–2 sentences |
| `hpsr_insight` | **What is distinctive for HPSR** — the "so what": what this adds about health policy/systems that a generic reading would miss | 1–2 sentences |
| `relevance` | **Why it is in this bibliography** — which theme/section/question it supports | 1 sentence |
| `caveats` | Limitations, scope conditions, conflicts, or contested claims worth flagging | 0–2 sentences |
| `read_level` | `full_text` / `abstract_only` / `metadata_only` — what the annotation is actually based on | 1 word |
| `provenance` | Which source and round found it — e.g. "Europe PMC search", "snowball/backward", "grey lit: WHO IRIS", "GIM/LILACS", "Scholar p2" | 1 phrase |
| `theme` | The grouping heading this entry sits under | 1 phrase |

## Rules

- **Provenance and read level are the audit trail.** Together with the search log
  they let a reader see where each entry came from and what its annotation rests
  on — the "preserve the evidence" commitment in `defensibility.md`.
- **Never annotate beyond the read level.** An `abstract_only` entry cannot claim
  what the discussion section argues. The read level ships with the entry so the
  reader can calibrate — this is the single most important honesty rule here.
- **Summary is descriptive, not evaluative**; `caveats` is where judgement goes.
  Keep them separate so a reader can disagree with your judgement while still
  trusting the summary.
- **`framework` and `hpsr_insight` are what make this an HPSR bibliography** and
  not a list of abstracts. If you cannot say what a source offers methodologically
  or what it adds for health policy and systems, that is a signal it may not
  belong.
- **Every entry carries a resolvable link.** An entry a reader cannot open is an
  entry they cannot check.
- **Own words.** Do not paste the abstract, and do not paraphrase so closely that
  it is the abstract with the words shuffled. Quote only where the source's exact
  phrasing matters, briefly and in quotation marks.
- **"Not reported" is a legitimate value.** Do not infer a setting or a framework
  that the source does not give.
