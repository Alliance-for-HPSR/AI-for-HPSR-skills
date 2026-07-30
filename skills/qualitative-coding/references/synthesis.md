# Synthesis: from N candidate structures to one draft codebook

The synthesis step is where manufactured consensus happens if you let it.
The job is not to average the passes into something bland; it is to sort
their claims into three piles — stable, contested, singular — and carry all
three piles forward visibly.

## Step 1 — Normalize and cluster codes

Lay out every code from every pass (pass, lens, code name, definition,
example IDs). Cluster codes that refer to the same underlying phenomenon
even when named differently ("staff shortages" / "not enough hands" /
"workforce gaps"). Two rules:

- Cluster on **definition and example excerpts**, not on the code name.
  Names are cheap; shared example responses are strong evidence two codes
  are the same thing.
- When two codes overlap partially, do NOT merge them; record the partial
  overlap — that is a framing difference, which is data.

## Step 2 — Score stability (broad lenses only)

Lenses differ in scope by design. `open-semantic` and `deductive-framework`
code the whole dataset; `equity` and `deviant-case-hunter` code only what
their stance can see and leave the rest untouched. Scoring all lenses on one
scale makes mainstream codes look weak (only the broad lenses found them) and
minority codes look weak (only the narrow lenses found them). Both readings
are wrong.

**Classify each lens before scoring:**

- **Broad** — codes the whole dataset: `open-semantic`, `open-latent`,
  `deductive-framework`, `temporal`, `valence-emotion`, `language-discourse`.
- **Narrow** — codes selectively by stance: `equity`, `actor-stakeholder`,
  `process-implementation`, `deviant-case-hunter`, `resource-economic`,
  `instrument-critique`.

**Stability = k of B**, where B is the number of *broad* lenses run. Narrow
lenses never enter the denominator and never lower a score. Record them
separately as provenance.

- k = B or B−1 → **stable core**. Robust to analytic stance.
- 2 ≤ k < B−1 → **partial**. Say which broad lenses found it.
- k = 1 → **singular**. Either lens artifact or unique insight. Read the
  cluster's example responses yourself before deciding; never drop a singular
  code without recording why.
- k = 0, found only by narrow lenses → **lens-visible**. This is a status,
  not a low score. The code is invisible to generic reading precisely because
  it concerns a minority, a power relation, or a dissenting position. Say so
  explicitly; do not let it appear alongside stable codes as though it had
  simply scored badly.

**Weight by task type when you interpret, and say you are doing it.** Model
reliability is higher on structured, deductive tasks than on interpretive
ones. A cluster resting mainly on `deductive-framework` is on firmer ground
than one resting mainly on `open-latent`. Label the lens type in the
divergence map so a reader can discount accordingly. Label, do not
arithmetically weight — the precision would be fake.

**In single-coder mode, do not report k at all.** Passes that ran
sequentially in one context are not replicates. Report provenance (which
lenses produced the cluster) and the three piles (stable / contested /
singular), and say "one coder, several analytic stances" in the methods.

## Step 3 — Name the contested framings

Look for places where passes carved the SAME material differently — e.g.
one pass has "distrust of management" where another splits "distrust of
local supervisors" from "distrust of the ministry". These are not noise to
resolve silently. For each contested framing, write: the material at stake
(example IDs), the alternative carvings, which lenses produced each, and a
recommendation with reasoning. The user chooses at Gate 2.

## Step 4 — Assemble the draft codebook

Structure: themes (top level) → codes → optional sub-codes. Each entry:

- **Name** — short, in-vivo where possible (respondents' own words).
- **Definition** — 1–2 sentences.
- **Include / exclude** — boundary rules, with the nearest-neighbor code
  named ("distinguish from X").
- **Examples** — 2–3 verbatim excerpts with response IDs, verified with
  `scripts/verify_quotes.py` BEFORE the gate.
- **Stability** — k/B and the broad-lens list, plus narrow-lens provenance.
  Omit k entirely in single-coder mode.
- **Status** — `stable` | `partial` | `lens-visible` | `singular-kept` |
  `contested (see framing note F3)`.

Target size: usually 15–35 codes **per question-block**, not per dataset. A
nine-item survey coded as one block will overflow; split it into blocks that
ask categorically different things and give each its own codebook. If the raw
cluster count is still far above target, merge only within-pile (never merge a
singular into a stable to tidy up) and push detail into sub-codes.

Where a question asks **who** (which actors, which groups), code the absence
explicitly — a `no-actor-named` code, and an actor category that scores zero,
are both findings. Do not let an unused category silently disappear.

## Step 5 — Roads not taken

One short section: 2–3 alternative overall architectures that a reasonable
analyst could prefer (e.g. organize by actor instead of by problem; or by
the project framework instead of inductively), each with one sentence on
what it would gain and lose. This gives the user a real choice at Gate 2
instead of a yes/no.

## Presentation at Gate 2

Lead with the divergence map (a compact table: cluster × passes), then the
codebook, then contested framings as explicit decision points (use
AskUserQuestion for each genuinely open one), then roads not taken. Keep the
stable core short in the telling — it needs the least attention. Spend the
user's attention on what is contested, singular, and structural.
