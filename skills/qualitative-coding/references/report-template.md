# Report template

Adapt lengths to the project, but keep every section — especially §6, which
is the report's guarantee against manufactured consensus. Apply the user's
house-style skills (e.g. WHO house style, brand skills) if present.

# [Title: what was analyzed, for what question]

## 1. Summary
Half a page: the question, the data, the 3–5 headline findings — including,
where present, one line on the strongest minority/contested finding. Written
last.

## 2. Data and curation
What was collected, by whom, when; response count; what was included and
excluded (with reasons and counts); languages and how they were handled;
known representation gaps (whose voice is likely missing). Drawn from the
Phase 0 curation memo.

## 3. Methods
Plain-language description of the pipeline: N AI coding passes under varied
analytic lenses (list them, with broad/narrow and task type); synthesis;
human review at Gate 2 and what the reviewer changed; structured coding of the
full dataset; the double-coded subsample; verification steps taken.
**Disclose AI use explicitly** and state where human judgement entered.
Reference the audit log as available on request.

Four statements are required here, not optional, and none of them belongs in
a footnote:

- **Independence.** Either "N passes ran as independent coders that could not
  see each other's work", or — in single-coder mode — "one coder worked
  through N analytic stances sequentially; earlier passes remained in context,
  so convergence is partly anchoring and no stability ratings are reported".
- **What agreement means.** The subsample agreement figure is a *reliability*
  check. It does not establish that the coding is correct: coders drawing on
  the same model can agree by sharing blind spots. Say this in one sentence.
- **Human units reviewed.** State the number of coded units a person read at
  Gate 3, what changed as a result, and what did not. **If the gate was
  skipped, write `0` and say so.** This number, not the pipeline's internal
  consistency, is the external validation evidence.
- **Critique.** Which critique gates ran (A on the draft codebook, B on this
  draft report), who reviewed — name the critic, or write `SINGLE-SESSION` and
  add "critique was run in single-session mode by the same agent that produced
  the work; it does not provide independent review" — the verdict, and the
  finding counts: *N findings, n fixed, n accepted-not-fixed, n rejected*.
  Point to `07_critique/` for the reports and the disposition ledgers. If no
  critique ran, say that rather than omitting the line.

Also state what verification does and does not catch: every quote and anchor
was machine-checked as a verbatim string from the source, which rules out
fabricated quotations but not a code that claims more than the response
supports.

## 4. The coding structure
The approved codebook at theme level: each theme with definition, status
(`stable` / `partial` / `lens-visible` / `singular-kept` / `contested`),
stability (k of broad lenses — omit in single-coder mode), and prevalence
(script-computed count and % of coded responses). Full codebook in annex or
the xlsx.

Where a category scored zero, show the zero rather than dropping the row. An
actor nobody named, or a code nobody carried, is a finding.

## 5. Findings by theme
For each major theme: 1–3 paragraphs of narrative; script-computed
prevalence; 2–4 verbatim quotes with response IDs (verified); variation
within the theme. Order by analytic importance, not raw frequency.

## 6. Disagreement, minority views and roads not taken  ← mandatory
- Minority and deviant positions in the data: what a small number of
  respondents said that cuts against the dominant patterns, with quotes.
- Contested framings: where coding passes disagreed, what the user decided
  at review, and what the alternative reading would have emphasized.
- Singular and lens-visible codes kept (or dropped, with reasons). State
  rarity plainly — "one respondent", not "some respondents".
- Codes where the double-coded subsample disagreed, and how the disagreement
  was resolved: by the reviewer at Gate 3, or not at all.
- Where an item's wording presupposed its answer, the responses that refused
  it — these are findings, not missing data.

## 7. Limitations
Standing items, plus project-specific ones:
- AI-assisted coding is non-deterministic; a re-run would yield a similar but
  not identical structure. The stability reading and audit trail bound this
  uncertainty; they do not remove it.
- Agreement between passes is a reliability check, not a validity check.
- All passes ran on one model unless stated otherwise; varying the lens does
  not vary the priors or the failure modes.
- Quote verification catches fabrication, not drift: a code can overstate a
  correctly quoted response.
- Free-text respondents are self-selected; prevalence describes the coded
  responses, not the population.
- Response length is confounded with position in most datasets — longer
  answers attract more codes. Check any "most respondents think X" claim
  against this.
- Responses in languages other than the primary language of the corpus carry
  elevated misclassification and smoothing risk. State how many there were.
- Anything the curation memo flagged (language handling, exclusions,
  representation gaps).
- **Every critique finding routed to `limitation`**, in the critic's terms
  rather than softened into a generic caveat. These are findings the reviewer
  raised, the pipeline could not fix in this run, and the report is choosing to
  carry — which is a first-class outcome, not an admission. Findings still open
  at the last re-critique round belong here too, marked as unresolved.

## 8. Defensibility questions  ← mandatory closing block
Answer all seven in two or three lines each. This is the section a coauthor,
reviewer or decision-maker will actually use, and it is what makes the claim
inspectable rather than merely presented.

- **Purpose.** What research or decision purpose does this analysis serve, and
  was AI assistance necessary or materially useful?
- **Authority.** Who authorized the use, especially where the data is
  sensitive or the knowledge is community-held?
- **Framing.** Who defined the question, the categories, the corpus and the
  exclusions?
- **Evidence.** Can the important claims be traced to specific responses?
- **Interpretation.** Which judgements were made by people with the relevant
  contextual and methodological expertise, and which were not?
- **Oversight.** Were verification, the critique gates and the human gates
  proportionate to the stakes? How many units did a human read, and what did
  the critique find that verification did not?
- **Accountability.** Who is prepared to explain, correct and stand behind
  this?

## 9. Annexes
Full codebook; disagreement and adjudication table; **the critique reports and
their disposition ledgers** (both gates, verbatim — including the findings that
were rejected and why, since a critique reproduced only where it agreed with
the authors is not evidence of review); audit-trail summary (gates, decisions,
lens roster, exclusions, model and dates); pointer to the coded xlsx.

## Style rules

- Every quote: verbatim, in quotation marks, with response ID; verified by
  `scripts/verify_quotes.py`. Fix nothing, not even typos — use [sic] only
  if genuinely needed for comprehension.
- Every number: computed by script from the coded dataset. If a number
  cannot be recomputed on request, it does not go in the report.
- Prevalence language discipline: "common/rare" only where §4's counts back
  it. Never imply consensus where §6 shows contest.
- Write findings as what respondents said, not what is true of the world.
- Never describe a code as reliable, validated or robust unless something
  external to the model established it. Internal consistency is not validation.
- Never describe the analysis as reviewed, critiqued or checked unless a
  reviewer separate from the agent that produced it read the work. A
  single-session critique is worth running and worth reporting — as a
  single-session critique.
