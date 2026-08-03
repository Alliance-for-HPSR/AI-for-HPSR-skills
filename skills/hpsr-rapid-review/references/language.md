# Language and multilingual search

## Default: no language restriction

**English-only is an opt-in, never the default.** Defaulting to English excludes
the large non-English HPSR evidence base — Francophone Africa, Latin America
(Spanish/Portuguese via LILACS/GIM), the Eastern Mediterranean (Arabic), and more
— and bakes in the coverage and equity bias this skill exists to reduce. Search
without a language filter by default, and **declare which languages were covered**
either way.

## Searching English terms does not give you the non-English literature

An English-term query only catches non-English records that happen to carry an
English title/abstract. To actually reach non-English work you must **search with
native-language terms** — translate the key concepts and run parallel queries per
language. Two honest facts govern how well this works:

1. **Term translation is where a search silently breaks.** A mistranslated term or
   wrong synonym drops relevant work or adds noise. Prefer **controlled
   multilingual vocabularies** over free translation:
   - **DeCS** (Health Sciences Descriptors, PAHO/BIREME) — trilingual EN/ES/PT,
     health-specific, the multilingual counterpart to MeSH; the right tool for
     Spanish/Portuguese. It is GIM's "Subject descriptor lookup"; use it when
     searching GIM.
   - **MeSH** (`mesh_lookup.py`) anchors the English concept and maps to DeCS.
   - Beyond EN/ES/PT (French, Arabic, Chinese, Russian…): translate the concepts
     carefully, prefer native controlled-vocabulary terms where they exist, and
     **flag the terms as machine-generated** unless a native speaker has checked
     them.
2. **Coverage differs by source.** GIM is inherently multilingual (LILACS ES/PT,
   AIM, IMEMR AR, IMSEAR, WPRIM); Europe PMC and OpenAlex index multilingual
   records and return native-language articles *when queried with native terms*;
   arXiv is essentially English.

## Procedure

1. **Pick languages** from the question and settings in scope (default: no
   restriction; at minimum English plus the languages of the settings under study
   — a Sahel question → EN + FR; a Latin-America question → EN + ES + PT).
2. **Assemble term sets per language** for each concept: MeSH/DeCS descriptors
   where they exist (EN/ES/PT via DeCS), otherwise a careful translation flagged
   as machine-generated.
3. **Run parallel searches per language** in each source (`epmc.py` / `openalex.py`
   accept any query string; GIM via the browser using DeCS). Log each search with
   its language (the search log records it).
4. **Screen and extract** non-English records with the model, but **flag
   non-English studies as machine-read/translated.** Cross-language contextual
   drift is real — the false-coherence risk is worse in translation — so recommend
   a native-speaker check of the key non-English studies before relying on them.
5. **Report** the languages searched, the terms used per language, and the
   machine-translation caveat.

## Declare in the report
- Which languages were and weren't searched, and why.
- Where search terms were controlled-vocabulary (DeCS/MeSH) vs machine-translated
  vs native-checked.
- That non-English studies were machine-read; key ones should be human-verified
  in-language.
- That translated queries are less reproducible than a single-language search.
