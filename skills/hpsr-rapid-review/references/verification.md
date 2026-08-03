# Verification (QA built into the steps)

These are **self-checks** — the skill inspecting its own work. They are necessary
but not sufficient: a skill checking itself shares its own blind spots. Before the
report is built, the review also gets an **independent adversarial critic pass**
(`references/critic.md`, or the `hpsr-critic` agent if the hpsr-research-team plugin
is installed) and a pre-delivery human gate. Self-check first, critic second, human
sign-off last.

AI outputs are checked, not trusted. Verification is built into four points, and
what was checked is disclosed in the report. Use `scripts/verify.py` to draw the
samples (seeded and confidence-stratified, so they're reproducible and
concentrate on where errors hide).

## 1. Screening
Already covered by `references/screening-protocol.md`: fast mode draws a
verification sample (all low-confidence calls + a random sample of confident
ones) scored with `screen_util.py`; rigorous mode uses two differentiated passes
+ an arbiter + the human as true second reviewer. Record agreement / Cohen's κ.

## 2. Extraction
Extraction is where a wrong number does the most damage, so verify a sample:
```
python scripts/verify.py sample extraction.json --field confidence --frac 0.2 --seed 42 --out to_verify.json
```
For each sampled study, **re-open the source and confirm every extracted value
against it** — especially the `effect_size` (the actual number, CI, and what it
refers to) and the read level. Mark each `verified` true/false with a note. If the
mismatch rate is material (say >1 in 10), widen the check and re-extract the
affected fields. A human verifies where possible; the tool always includes every
low-confidence / ambiguous row in full.

## 3. Final claims (spot-check)
Before the report is finalised, **spot-check the load-bearing claims** in the
synthesis against their cited sources — every key message and every quantified
claim, plus a sample of the rest. Re-read the source and confirm the claim is
(a) supported and (b) not overgeneralised beyond what the study says (the
false-coherence guard). This is the last defence against contextual drift
introduced during drafting. Correct or soften any claim the source doesn't carry.

## 4. Retraction check
Confirm no included study is retracted — Europe PMC and OpenAlex records carry
`is_retracted`. Any retracted study is dropped or explicitly flagged, never cited
as live evidence. Cheap, deterministic, and a real failure mode if skipped.

## 5. PRISMA figure
After generating `prisma.svg`, check it:
- **Numbers reconcile:** identified − duplicates = screened; screened − excluded
  (title/abstract) = assessed; assessed − excluded (full text) = included. The
  `prisma.json` accounting must match the report's text.
- **Renders cleanly:** rasterise it (the docx embed does this anyway) and look —
  `prisma.py` now sizes the canvas to its content and makes each row as tall as
  its tallest box, so exclusion-reason boxes can't overlap or clip regardless of
  how many reasons there are, but still eyeball the render.

## The failure mode has moved
Fabrication is largely solved for this skill — retrieved DOIs are real. The live
risk is now **whether the numbers describing the work describe the work**:
provenance, matching, arithmetic, and universe definitions. That is what
`scripts/preflight.py` enforces (computed PRISMA that reconciles, no unearned
"complete", the extraction table present, verification actually run) — the same
infrastructure weight fabrication-checking used to get, pointed where the risk
actually is now.

## Disclose
State in the AI-use disclosure what was verified and how: extraction sample size,
fraction, and agreement/mismatch rate; that key claims were spot-checked against
sources; screening agreement; and whether a human performed or reviewed the
checks. Unverified is not the same as wrong — but it must be labelled, not hidden.
