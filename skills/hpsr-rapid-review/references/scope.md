# Scope kickoff (Stage 0)

Before searching, agree the scope with the user — one short set of questions.
These are not bureaucracy: in a rapid review the **declared shortcuts are what
make it legitimate**, so deciding them up front (rather than reconstructing them
at the end) is the method. Record the answers to `scope.json` and echo them in
the report's *methods / shortcuts* section verbatim.

Present these as a compact set (tappable options where the interface supports
it). Defaults in **bold** — a user can accept all defaults in one step.

## Recommending sources by topic

Don't present the source menu flat — **read the question and propose a source
set**, with a one-line reason, that the user confirms or adjusts at Gate 1.
Europe PMC is always on; layer the others on by topic signal:

- **AI / ML / LLM / algorithm / digital health / computational / data-science**
  → add **arXiv** (the methods live in preprints) + OpenAlex.
- **LMIC / global-south / regional / country-specific / non-English / equity**
  → add **GIM** (regional/LMIC indexes MEDLINE misses).
- **Policy / implementation / financing / governance / reform / stewardship /
  programme** → add **grey literature** (multilateral anchors: WHO, World Bank,
  OECD, UN) **+ offer Google Scholar (opt-in, browser)** — grey-heavy and
  entity-scoped questions are where database-only search misses the most, but
  Scholar is off by default and user-owned (terms tension; see scope Q2).
- **Any question leaning on existing syntheses** → add **Epistemonikos** (the
  systematic-review database) — usually the fastest route to review-level evidence.
- **Health economics / political economy / social science / management** →
  emphasise **OpenAlex** (broad disciplinary reach); offer Google Scholar (opt-in).
- **Clinical / biomedical effect / intervention** → Europe PMC core is usually
  enough; OpenAlex optional.

Snowballing from the included set (references + citing works) runs by default
regardless of topic. Questions often hit several signals (e.g. "AI for HPSR in
LMICs" → arXiv + GIM + OpenAlex). Propose the union, name why each is in, and let
the user trim. State what you're *not* searching and why, so the coverage choice
is transparent.

## The questions

1. **Question & type.** Confirm the plain-language question. Is it an
   **effect / "how big"** question (→ quantitative effect-size extraction is
   mandatory) or a **how / why / for-whom** (realist) question?

2. **Coverage sources** (multi-select):
   - **Europe PMC** — always on (biomedical core + OA full text).
   - **OpenAlex** — on/off. On = wider non-MEDLINE coverage. **Runs keyless by
     default** — OpenAlex allows ~100 searches/day without a key, more than a
     rapid review needs, so no setup. Only if you hit the daily limit (or run
     large/frequent reviews) does it help to set a free key as an environment
     variable (`OPENALEX_API_KEY`) in your own shell — the script prints how, and
     you never paste the key into chat.
   - **arXiv** — on/off. On = AI / ML / computational-methods **preprints**
     (`scripts/arxiv.py`, open API) — LLMs for evidence synthesis, ML in health
     systems, etc., which biomedical databases miss. Everything is a preprint
     (not peer-reviewed): flagged as such and weighted like grey lit on
     credibility. Recommend it when the question has an AI/technical angle.
   - **Epistemonikos** — on/off. On = the multilingual **database of systematic
     reviews** and structured syntheses built for health decisions — often the
     fastest route to review-level evidence. Recommended for most questions.
     Token-gated (register a free token, set `EPISTEMONIKOS_API_TOKEN` in your
     shell, never in chat) with a Claude-in-Chrome browser fallback
     (`scripts/epistemonikos.py`, `references/epistemonikos.md`).
   - **Google Scholar** — **off by default; opt-in.** The highest-recall browser
     channel in benchmarking, but it has no API and its terms prohibit automated
     querying, so it's a deliberate, user-owned choice: needs the user's own
     browser and explicit go-ahead, kept low-volume and human-paced. **If Google
     shows a CAPTCHA, the user solves it — the skill never does** (the same model
     Publish or Perish uses). See README "Access, terms of service, and ethics"
     (`scripts/scholar.py`).
   - **Global Index Medicus (GIM)** — on/off. On = LMIC / regional literature
     (African Index Medicus, LILACS, IMEMR, IMSEAR, WPRIM) that MEDLINE misses —
     the strongest single fix for HPSR's coverage gap. **Requires Claude-in-Chrome
     running in Cowork**: there's no API, so the search is driven in the browser
     and the records are **downloaded to the working folder**, then ingested
     (`gim.py ingest`). If that's not available, the user can run the GIM search
     themselves and upload the exported file at the GIM gate. Off by default; only
     offer it when the Chrome/Cowork path or a user upload is feasible. See
     `references/gim.md`.
   - **Grey literature** — on/off. On = targeted institutional/policy sources
     (multilateral anchors always searched; research institutes discovered per
     question, not from a fixed roster); good for policy/implementation questions.

3. **Screening mode.** Default is **multi-pass differentiated** (two independent
   passes + arbiter) — cheap for an AI, and it recovers the ~8–20% of eligible
   studies a single pass misses, so single-pass is no longer worth it just to save
   time. Drop to **single pass + verification sample** only if there's a real
   resource reason, and declare it as a shortcut. A human as true second reviewer
   strengthens either. See `screening-protocol.md`.

**Entity-scoped reviews — condition the frame.** If the question fixes a
*named set of entities* (specific agencies, programmes, countries, products), record
the list in `scope.json` and carry a standing rule into synthesis: **distributional
claims about the wider world are artefacts of that list, not findings.** If seven
agencies were chosen and most are in one region, "most X are in that region" is a
statement about the sampling frame. Qualify such claims structurally ("among the
agencies in scope…") and block them from carrying a confidence rating
(`references/cerqual.md`). A caveat the protocol or benchmark already contains — like
"this skew is an artefact of purposive sampling" — must survive into the findings,
not be silently dropped.

4. **Scope limits (declared shortcuts).** Date range — **default is no
   restriction** (a date cap is a human reading-volume economy; for an AI it just
   drops foundational older work). Restrict only when recency is substantively the
   question (e.g. current policy landscape), and declare it. **Languages — default
   is no restriction** (English-only is an opt-in; see `references/language.md`).
   **Retrieval depth** — let the total-hit count guide depth rather than a fixed
   number: pull most/all when a query returns a few hundred; when it returns
   thousands, tighten the query rather than pulling noise. State them all; they go
   in the report.

5. **Full-text depth.** Read **all open-access included studies** in full where
   feasible (an AI reading full text is cheap — don't impose a human-sized cap).
   Prioritise only when the eligible set is large, and then stop on **convergence**
   — once the landmark syntheses, the range of effect sizes, and the deviant cases
   are captured, more reading rarely moves the synthesis — not at a fixed number.
   Non-OA studies are read on abstract regardless.

6. **Human validation.** Will a human verify a sample of screening/extraction
   (**yes, recommended**)? This changes what the AI-use disclosure can claim.

7. **Output.** **Word `.docx`** (default), HTML, or both. The standard artefacts
   are always produced: report, PRISMA diagram, reference list, per-article
   extraction CSV, and the search log.

8. **Gates.** Pause for sign-off at **framing (Gate 1)** and **the evidence map
   (Gate 2)**, or run an unattended first pass? Default is to pause at both.

## Be transparent up front about

State these plainly at kickoff, not just in the final limitations:
- This is a **rapid review** — deliberately streamlined, not an exhaustive
  systematic review; the shortcuts above are the trade-offs.
- **Coverage has edges.** Even with all sources on, grey material indexed
  nowhere and non-selected languages are missed; GIM/OpenAlex access depends on
  a key or the browser.
- It is an **AI-run first pass** that a human validates — screening, extraction
  and confidence ratings are the model's starting judgement, inspectable at the
  gates, not an autonomous verdict.
- **Effect sizes**, if the question is "how big", will be extracted as numbers
  with their range and uncertainty — or, where the evidence can't support a
  number (e.g. modelled-only), that will be said plainly.

## Record
Write the choices to `scope.json` and open the review with a one-paragraph
"scope agreed" summary. The report's methods section is generated from it, so
what was decided and what was excluded are both visible.
