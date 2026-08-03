---
name: hpsr-annotated-bibliography
description: Build a curated, annotated bibliography on a health policy and systems research (HPSR) topic — searching the literature across multiple channels (Europe PMC, OpenAlex, Global Index Medicus, grey literature, preprints, citation snowballing), reading the sources, and writing a consistent annotation for each against a standard template (summary, framework/method, HPSR relevance, why included), delivered as a Word document plus a CSV. Use this whenever the user wants an annotated bibliography, a curated reading list with annotations, a "what's out there on X" literature scan, background reading for a chapter or proposal, or a source list where each entry needs a written note — even if they don't say "annotated bibliography". Not for a full evidence review answering an effect question with PRISMA accounting and confidence ratings — use hpsr-rapid-review for that.
---

# HPSR annotated bibliography

Produce a **curated, annotated bibliography**: a set of sources on a topic, each
with a consistent written annotation, grouped by theme. It shares its retrieval
layer with the `hpsr-rapid-review` skill but is a different product — there is
**no PRISMA accounting, no screening protocol, no confidence ratings, and no
methods report.** The deliverable is the bibliography itself.

## What this is (and is not)

An annotated bibliography answers *"what is out there on this, and what is each
piece good for?"* — it maps and characterises a literature. A rapid review answers
*"what does the evidence say, and how confident should I be?"* — it synthesises and
rates. If the user's question is an effect question ("does X work, how big"), or
they need defensible confidence statements, use `hpsr-rapid-review` instead. If
they want background reading, a chapter's source base, a proposal's literature
map, or a curated reading list — this skill.

The approach follows the way the AI-for-HPSR manual's own annotated bibliography
was built: AI extracts metadata, summaries, methodological frameworks and
HPSR-distinctive insights against a **standardized template** across **multiple
structured rounds**, with the team checking and curating each entry, and
**AI-assisted snowballing** used to reach grey literature and adjacent work that
database searches alone would miss.

## Workflow

### 0. Scope — human gate (framing), and start the audit log
Agree in a few questions, then go. **This is a human gate: the user sets the
frame, you don't set it silently.** Two quick intake checks first:
- **Is this an appropriate use?** For a bibliography of published literature the
  answer is almost always yes. Decline (and write a one-line non-use note) only in
  the rare case where the "sources" are people's unpublished words, sensitive
  community knowledge, or material whose consent doesn't cover machine processing —
  that is a different task, not this skill.
- **Start `AUDIT_LOG.md` now** and append to it *as you work*, not at the end.
  Open it with the agreed frame, the date, the model name/version, and who asked
  for the bibliography. Log each round's searches, the gate decisions, what the
  critic found, and anything you declined. It is a required output, not a nicety:
  the record is what lets someone check the work later (`references/audit-log.md`).

Agree:
- **Topic and purpose** — what the bibliography is *for* (chapter source base,
  proposal background, reading list, landscape scan). Purpose sets the boundary.
- **Themes** — the groupings entries will sit under. Propose a starter set from
  the topic; refine after the first search when the real clusters appear.
- **Size** — roughly how many sources (typical: 20–60). This is a *curation*
  target, not a retrieval cap.
- **Sources** — Europe PMC always; recommend others by topic (see
  `references/sources.md`): AI/technical → arXiv; LMIC/regional → GIM;
  policy/implementation → grey literature; syntheses → Epistemonikos; grey-heavy
  or entity-scoped → offer Google Scholar (opt-in, user-owned).
- **Languages** — no restriction by default (`references/language.md`).
- **Inclusion boundary** — what's in scope and what isn't, in a sentence or two.

The scope decisions *are* the framing, and framing authority stays with the user
(`references/defensibility.md`): the topic boundary, themes, languages and what
earns a place are the user's calls to make and defend, not the model's.

### 1. Search (round 1: database)
Build the query and search the selected sources, logging every executed search:
```
python scripts/epmc.py search "<query>" --max 200 --out epmc.json --log search_log.jsonl
python scripts/openalex.py search "<query>" --max 200 --out oa.json --log search_log.jsonl
python scripts/merge.py epmc.json oa.json --out merged.json
```
Use relevance sort; run a date-unrestricted pass for landmark works. Retrieval
depth follows the hit count — pull deep when a query returns hundreds; tighten the
query when it returns thousands.

### 2. Select (curate, don't screen)
Pick the sources that earn a place, against the scope boundary and themes. This is
**curation, not screening** — no dual-pass protocol, no exclusion-reason
accounting, no PRISMA. Aim for a set that is *representative and useful*: the
landmark works, the methodologically distinctive ones, the ones that cover
different settings (especially LMIC), and the ones that disagree with each other.
Prefer breadth of perspective over piling up similar studies.

### 3. Snowball (round 2: citation + grey)
From the selected set, follow the citation graph and go after grey literature —
this is where an annotated bibliography earns its keep, because it reaches work
that keyword search misses:
```
python scripts/snowball.py selected.json --direction both --out snowball.json
```
Then the grey-literature layer (`references/grey-literature.md`), GIM for
LMIC/regional coverage (`references/gim.md`), and — if the user opted in —
Google Scholar. Merge the new candidates, curate again. Repeat until new rounds
stop surfacing anything you'd include.

### 4. Read
**Read level is a function of reachability, not source.** Read the full text of
every source you can reach:
- Europe PMC / OA with a PMCID: `python scripts/epmc.py batch --in selected.json
  --out enriched.json` (machine-readable JATS).
- Any record with a resolvable OA/PDF link (OpenAlex, Epistemonikos, Scholar, GIM,
  OA grey): **open it with Claude-in-Chrome and read it** before annotating.
- Abstract-only is for genuinely paywalled or unreachable sources — and the entry
  says so. Never annotate beyond the read level.

### 5. Annotate (round 3: structured passes)
Write each entry against `references/annotation-template.md` — the standard
fields, same order, same length. Do it in **structured passes over the whole set**,
not source-by-source freehand, so entries stay comparable:
- **Pass A — metadata + summary:** citation, link, source type, design, setting,
  and what the source says.
- **Pass B — framework + HPSR insight:** the methodological or conceptual
  framework it offers, and what it adds for health policy and systems. These two
  fields are what make it an HPSR bibliography rather than a list of abstracts.
- **Pass C — curation:** assign themes, check the set for balance and gaps, write
  `relevance` and `caveats`, and drop entries that don't earn their place.

Then serialize:
```
python scripts/annotate.py entries.json --out-csv bibliography.csv --out-md bibliography.md
```
`annotate.py --check` reports missing fields, missing links, missing provenance,
invalid read levels, and entries with no HPSR insight (a signal they may not
belong). Fix what it flags before shipping.

Every entry carries **`read_level`** (what the annotation rests on) and
**`provenance`** (which source and round found it). With the search log, that is
the audit trail — a reader can see what was searched, where each entry came from,
and whether its annotation rests on the full text or only an abstract.

### 6. Verify — two levels, then a human gate
Two *different* kinds of check, because a skill checking its own work shares its
own blind spots.

**6a. Self-checks (mechanical).** `references/curation.md`:
- **Spot-check a sample** of entries against their sources —
  `python scripts/verify.py sample entries.json --field read_level` — confirming
  each summary is accurate and doesn't exceed its read level.
- **Every link resolves**, and no entry is retracted (`is_retracted`).
- `annotate.py --check` passes (fields, links, provenance, read levels, HPSR
  insight).

**6b. Independent critic pass (adversarial).** Before the final build, run an
**adversarial methodological review** against `references/critic.md` — a distinct
level of verification, done from the *outputs and sources only*, not from the
reasoning that produced them (independence is the point). The critic looks for
what the self-checks structurally can't: curation skew and indefensible
exclusions, annotations that overreach their read level or drift from the source,
framework/insight claims that don't hold, false balance or smoothed-over
disagreement, and theme structure that flatters a conclusion. It writes findings
to `critique.md` — filed **verbatim**, never softened.

**Don't just implement everything it says and ship** — that would let the drafter
launder away the independent check. Route by kind (`references/critic.md`):
*entry-level mechanical findings* (dead link, retraction, read-level overreach,
drifted phrasing, a misnamed framework) — implement, **re-run the self-check on the
changed entries**, and log it; *set-level / framing findings* (curation skew, an
indefensible exclusion, false balance, conclusion-flattering themes) — **do not
auto-fix**; they go to the user at 6c, because acting on them is a curation
judgement the user owns. Run the fix-and-recheck cycle **once**, then send anything
still open to the user. (This mirrors the `hpsr-critic` role in the
hpsr-research-team plugin; if that plugin is installed, delegate to `hpsr-critic`
and file its critique instead.)

**6c. Human gate (pre-delivery).** Surface to the user, before building the
deliverables: the read-level breakdown; the **critic's verbatim findings and what
was done about each** (the entry-level fixes you made and re-checked, and the
set-level findings still open); any skew or gaps you couldn't resolve; and the
entries you dropped and why. Not a laundered "critic ran, all clear." The user
signs off on the set — curation is their call to own
(`references/defensibility.md`). Record the sign-off (or "skipped at user request")
in `AUDIT_LOG.md`.

### 7. Deliver
**Preflight first — artefacts are preconditions, not instructions.** The checks
above only count if they ran; this gate refuses the build otherwise:
```
python scripts/preflight.py entries.json --run-dir .
```
It BLOCKS unless `annotate.py --check` passes (completeness, links, provenance,
read levels, HPSR insight), the `verify.py` sample actually ran (its `verified`
fields filled, not "outstanding"), snowballing ran or is declared skipped, and
`AUDIT_LOG.md` exists. If it blocks, run the missing tool — don't write prose in
its place. Only on PASS:
```
node scripts/build_docx.js entries.json annotated-bibliography.docx "<Title>" "<Subtitle>"
python scripts/build_xlsx.py entries.json annotated-bibliography.xlsx --log search_log.jsonl --title "<Title>"
python /mnt/skills/public/xlsx/scripts/recalc.py annotated-bibliography.xlsx   # mandatory
python scripts/searchlog.py format search_log.jsonl --csv search-log.csv
```
Ship all of these, bundled into one zip and presented with `present_files`:
- **Word bibliography** — the readable deliverable, grouped by theme, opening with
  a built-in "How to read this bibliography" note.
- **Excel workbook** — *Bibliography* (one filterable row per source, all fields,
  clickable links), *Summary* (live formula counts by read level, theme, source
  type and provenance), *Search log* (every executed query). This is the working
  artefact for a team curating entries.
- **CSV**, the **search log**, the **`AUDIT_LOG.md`**, and the critic's
  **`critique.md`** — the trail ships with the deliverables.

**Front matter — the defensibility close + a disclosure line.**
- Answer the **seven questions** briefly (`references/defensibility.md`, wording
  verbatim from `references/defensibility-close.md`): purpose, authority, framing
  (who set the boundary and what's excluded), evidence (links + read levels),
  interpretation, oversight (what was spot-checked *and the critic pass*),
  accountability (who stands behind it). A short paragraph each, not a chapter.
- Add a one-line **AI-use disclosure**: what AI did (searched, drafted the
  annotations), what was verified (self-check sample + independent critic pass),
  what a human did (curated, signed off), and the main limitation (read-level mix;
  curation reflects what the searches surfaced). Disclosure is symmetric — if you
  declined at intake, the non-use note *is* the deliverable.

**No methods report.** The log, provenance and read levels ship; don't write a
methods chapter. That is proportionality — oversight scaled to stakes
(`defensibility.md`) — not an omission. Scale up (check every entry, named
reviewer per theme, explicit sign-off) when the bibliography will underpin a
published product, a funding decision or a policy position.

## Retrieval backends
Shared with `hpsr-rapid-review`; see `references/sources.md` for what each is for
and its access terms (keys, browser-driven sources, and the Google Scholar
opt-in).
