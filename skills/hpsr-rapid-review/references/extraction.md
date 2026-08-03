# Structured extraction

After reading, extract from each included study into a structured table — one row
per study — with every value **source-backed**. This is the artefact a reader
audits ("what was pulled from each article") and the raw material for a
*quantified* synthesis. It is exported to CSV by `scripts/extract.py`. Built to
the AI-for-HPSR manual's Box 3.6.E.

## The effect-size mandate

If the question is "how big / at what levels", the synthesis must report
**quantitative effect sizes — not "it varies".** "Varies" is the start of the
answer, not the answer. Extract the actual numbers and their spread:
- **price elasticity of demand** (% change in quantity per 1% price change);
- **% change** in consumption/purchases/sales for a stated price or tax change;
- **pass-through** (share of the tax reaching shelf price);
- **downstream effect** (prevalence, health outcome) with its statistic (OR, RR)
  and confidence interval.

Report the range across studies and *why* it varies (setting, design, tax size,
population), rather than collapsing it to a qualitative "reduces consumption".

## Fields (columns in the CSV)

`id, first_author, year, source_type, design, population, setting, intervention,
comparator, outcome, effect_size, direction, read_level, link, confidence,
source_location, notes`

`intervention` / `comparator` / `population` / `outcome` are the PICO spine — for
a realist or qualitative question, read them loosely (intervention = the policy,
programme or exposure; outcome = the finding). `effect_size` is the load-bearing
field for "how big" questions; for non-effect questions it holds the key result.

Every included record carries a **resolvable `link`** (DOI → PMC → PubMed →
source URL, in that order) alongside its **`read_level`**. The link *is* the audit
trail — a row a reviewer can't open is a row they can't verify. `extract.py`
populates it automatically from the record's identifiers; no included record ships
without a link (or an explicit "no persistent link available" for the rare website
record that lacks one).

## Read the full text wherever it's reachable

**Read level is a function of reachability, not of source.** If an included record
has a resolvable OA / PDF link (Europe PMC OA, OpenAlex, Epistemonikos, Google
Scholar, OA grey lit), the default is to **open the link and read the full text
before extracting** — via `epmc.py batch` for machine-readable JATS, and **via
Claude-in-Chrome for everything else** (the same way GIM/bot-shielded full text is
already read). Reading the abstract of a reachable full-text paper leaves evidence
on the table — effect sizes, enablers/barriers, and design detail live in the
results and discussion, not the abstract. Abstract-only is reserved for records
that are genuinely **paywalled or unreachable**, and flagged as such in
`read_level`.

Rules (from Box 3.6.E):
- **Source every value.** Put the quote or location in `source_location`; the
  read level travels in `read_level` (full text vs abstract-only).
- **Do not infer beyond the source.** If a field isn't reported, write
  "not reported" — don't guess.
- **Context-sensitive fields need care.** Setting, tax instrument, population and
  transferability are interpretive; extract them conservatively and flag
  ambiguity in `notes`.
- **Effect_size is the load-bearing field** for "how big" questions — never leave
  it as a bare direction when a number exists in the source.

## Validation
Human-check a sample of the extraction spanning high-confidence, low-confidence
and ambiguous rows (Box 3.6.E quality check), and note in the disclosure that
extraction was AI-populated with human verification.

## Output
`python scripts/extract.py extraction.json --out extraction.csv` — the per-article
data table. `--format md` renders the same as the report's evidence/effect table.
