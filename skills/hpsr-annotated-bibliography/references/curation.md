# Curation and verification

An annotated bibliography is a **curated** product. Its quality is judged on
whether the set is well-chosen and the annotations are accurate and consistent —
not on recall against a protocol. So the discipline is different from a review's.

## Curation principles

- **Representative, not exhaustive.** Include the landmark works, the
  methodologically distinctive ones, sources from different settings (especially
  LMIC), and sources that *disagree*. Five similar studies earn one or two slots.
- **Every entry earns its place.** If you cannot say what a source offers
  methodologically (`framework`) or what it adds for HPSR (`hpsr_insight`), it
  probably doesn't belong. `annotate.py --check` flags these.
- **Balance is a curation decision, and a visible one.** Check the assembled set
  for skew — all high-income settings, all one discipline, all one decade, all
  one methodological tradition — and go looking for what's missing rather than
  letting the search's biases become the bibliography's.
- **Themes emerge from the sources.** Propose starter themes at scope, then
  regroup once you see the actual clusters. Don't force sources into a
  pre-baked structure.
- **Snowballing and grey literature are where the value is.** Database search
  finds the obvious; citation chasing and institutional/grey sources find the
  work a reader couldn't have found alone.

## Entity-scoped bibliographies — condition the frame

If the topic fixes a *named set of entities* (specific agencies, programmes,
countries), the set's shape reflects that sampling frame, not the world. Say so in
the front matter, and don't let a curation artefact read as a finding: "most of the
literature concerns region Y" is really "most of the agencies we chose are in region
Y". A skew the scope *built in* (e.g. purposively sampling agencies from one region)
must be stated as such, not presented as a property of the field.

## Verification (light but real)

1. **Sample-check annotations against sources.**
   `python scripts/verify.py sample entries.json --field read_level --frac 0.2`
   For each sampled entry, re-open the source and confirm the summary is accurate
   and **does not exceed the read level** (the characteristic failure: an
   abstract-only entry describing what the discussion argues).
2. **Links.** Every entry has a resolvable link, and it resolves.
3. **Retractions.** No included source is retracted (`is_retracted` on Europe PMC
   and OpenAlex records).
4. **Consistency.** Entries are the same shape and length; no entry is three
   paragraphs while its neighbours are three lines.

## Honesty

Entries are AI-drafted from retrieved sources and are a **starting point for the
team to check and curate**, not a finished scholarly judgement. The Word output
says so in its front matter, and each entry carries its read level. Say what was
spot-checked. Don't claim curation the team hasn't done yet.
