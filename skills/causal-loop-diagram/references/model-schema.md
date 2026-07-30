# Model file schema

The model is a single JSON object. `scripts/build_cld.py` reads it and generates every
deliverable. A complete, valid example ships at `assets/example-neonatal-model.json`.

## Top-level fields

| Field | Required | Meaning |
|---|---|---|
| `issue` | yes | The question/issue driving the CLD. Becomes the title. |
| `reference_level` | recommended | The level the user can act at: national policy / district / facility / community / NGO / … |
| `perspective` | recommended | *Whose* mental models the map encodes (a ministry's picture differs from a CHW's or a mother's). A framing choice the user owns; shown on diagram and report. |
| `boundary` | recommended | What is in and out of scope, and whose voices are included or excluded. |
| `mode` | recommended | `"elicited"` or `"research-grounded"`. Shown on the diagram/report. |
| `owner` | recommended | Named person responsible for the claims, before external use. Appears in the report's disclosure block. |
| `stakes` | recommended | The audience / consequence level (e.g. "internal thinking aid" vs "feeds a ministerial brief"). Drives the "Govern according to stakes" line of the defensibility assessment. |
| `provenance` | recommended (research-grounded) | Search-and-inputs log — see below. Rendered as the report's "Sources and search log", the HTML side panel, and standalone `_sources_log.md`. |
| `outcome_of_interest` | recommended | The `id` of the variable that is the outcome. Highlighted in the diagram. |

## `provenance` object

Records what was consulted and searched so the framing and evidence base can be
inspected. Fill it as you research (research-grounded mode); leave it out in elicited
mode and the log will say so.

```json
"provenance": {
  "generated": "2026-07-23",
  "inputs": [
    {"type": "document", "ref": "Title / citation", "included": "which parts were used", "notes": "optional"}
  ],
  "searches": [
    {"tool": "WebSearch", "query": "the exact query you ran", "results_used": ["url1", "url2"]}
  ],
  "excluded": ["what you deliberately did not do / left out, and why"],
  "corpus_notes": "one line on the corpus and its limits (e.g. bounded, not neutral)"
}
```

- `inputs` — uploaded documents, datasets, or URLs that fed the model. `type` is free
  text (`document`, `url`, `dataset`, `interview`, …).
- `searches` — one entry per query actually run, with the tool and the results you
  used. This is the searchable trail.
- `excluded` — the honest "not done" list (no systematic search, LMIC/grey sources
  under-represented, stakeholders not elicited, …). Populating it answers visibility
  bias head-on.
| `variables` | yes | Array of variable objects (see below). |
| `edges` | yes | Array of signed directed links (see below). |

## Variable object

| Field | Required | Meaning |
|---|---|---|
| `id` | yes | Short unique slug, e.g. `user_fees`. Referenced by edges. Must be unique. |
| `label` | yes | Human-readable name shown on the node, e.g. `user fees`. Keep it a neutral noun. |
| `definition` | recommended | One line defining what the variable captures. |
| `note` | optional | Extra note, e.g. "intermediate variable" or "perceived, not actual". |

## Edge object

| Field | Required | Meaning |
|---|---|---|
| `from` | yes | Source variable `id` (the influencer). |
| `to` | yes | Target variable `id` (the influenced). |
| `polarity` | yes | `"+"` (same direction) or `"-"` (opposite direction). |
| `rationale` | recommended | One line: why this link exists / the mechanism. Shown on click. |
| `delay` | optional | `true` if the link carries a significant delay. Rendered dashed. |
| `status` | recommended | Evidence status of this causal claim: `"evidence"`, `"assumed"`, or `"contested"`. Contested links render dotted with a "?" and are listed in the report. Keeps disagreement visible (defensibility). |
| `source` | optional | Citation for research-grounded mode. Shown on click. |

## Rules the script enforces

- Variable `id`s must be unique.
- Every edge `from`/`to` must reference a declared variable `id`.
- `polarity` must be exactly `"+"` or `"-"`.
- `status`, if set, must be `"evidence"`, `"assumed"`, or `"contested"`.
- `outcome_of_interest`, if set, must be a declared `id`.

If any of these fail, the script raises a clear error naming the offending item.

## What the script computes (not authored by you)

- **Drivers vs outcomes** — from arrow in/out counts per variable.
- **Feedback loops** — all simple directed cycles (deduplicated by rotation, bounded
  for safety), each classified **reinforcing** (even number of `−` links) or
  **balancing** (odd number), and tagged `R1, R2, …` / `B1, B2, …`.

## Authoring tips

- Build the variable list first (Step 2), then the edges (Steps 3/5/6). Give each edge
  a polarity as you add it so Step 6 is already done.
- Model a mutual influence as **two** edges (`A→B` and `B→A`) only when both directions
  genuinely operate; otherwise keep the stronger one (IRD rule).
- Keep it lean — ~10–14 variables usually tells the clearest story. You can always
  regenerate after adding an intermediate variable.
- Re-run the script after each change; reading the loop tally back is the fastest way
  to catch a mis-signed link (an unexpected vicious/virtuous flip usually means a
  wrong polarity).
