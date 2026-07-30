# Citation Verification — Full Execution Prompt

This file contains the complete instructions for all six phases of the citation verification workflow. Read this entire file before beginning execution. Each phase must complete fully before the next begins.

---

## PHASE 1: Source Gathering

Check what source materials are available in the `sources` folder.

- If a source content file (e.g., source-content.md) or source PDFs are present, use these as the authoritative source text. Do not re-fetch from the web. Label the evidence basis for these as PROVIDED SOURCE.
- If the `sources` folder is empty or missing sources for some references, extract the URLs from the document's reference list and fetch the full content from each URL that lacks a provided source. For each URL:
  1. Attempt to fetch the full page content. Capture the entire page, including all sections (methodology, discussion, appendix).
  2. If the URL is blocked, try prepending `https://pure.md/` to the URL.
  3. If both fail, mark the source as SOURCE INACCESSIBLE.
  4. Check the word count of fetched content. If under 500 words for what appears to be a full article or report, flag as FETCHED - PARTIAL.
  5. Label fetched sources as FETCHED - FULL PAGE, FETCHED - PARTIAL, or FETCHED - SEARCH SNIPPET depending on what was retrieved.
- If a mix is provided (some full-text sources and some URLs only), use the full text where available and fetch only the URLs that don't have corresponding source content.

After gathering all sources, save a source inventory listing every reference, its source mode (PROVIDED SOURCE, FETCHED - FULL PAGE, FETCHED - PARTIAL, FETCHED - SEARCH SNIPPET, or SOURCE INACCESSIBLE), and its word count. Save this as `verification-reports/source-inventory.md`.

If any sources were fetched during this phase, save the fetched content as `sources/source-content.md` using the same format as a pre-fetched file (URL, status, page title, word count, completeness check, and full content for each reference). This makes the content available for future runs without re-fetching.

### Source quality gate

Before proceeding to Phase 2, check the source inventory. If more than half of the sources are SOURCE INACCESSIBLE or FETCHED - PARTIAL, pause and notify the user. List the problematic sources and recommend manually supplementing the `sources` folder before continuing. Proceed only if the user confirms, or if the majority of sources are PROVIDED SOURCE or FETCHED - FULL PAGE.

---

## PHASE 2: Initial Verification (Agent 1)

Launch a sub-agent (Agent 1) to run the full verification. Agent 1 must work through every citation one at a time. Do not skip, batch, or rush any citation.

### Source Completeness Check

Before verifying any citation against a source, check whether the source content appears to be complete. If the source content is under 500 words for what appears to be a full article, report, or study, or if the content seems to cover only one section of a longer document, classify that citation as SOURCE CONTENT POTENTIALLY INCOMPLETE instead of UNSUPPORTED.

### Step A: Reference Matching

1. List every in-text citation and check it has a matching entry in the reference list. Flag any that don't match.
2. List every reference list entry and check it is actually cited in the text. Flag orphan references.
3. Read through all factual statements in the text. Flag any specific claim (a statistic, finding, recommendation, or assertion of fact) that does not have a citation and probably should.

### Step B: URL and Metadata Verification

For each reference, using the source content:

1. Note whether the URL was accessible or not.
2. Compare the page title from the source content against the title in the reference list. Flag any discrepancy.
3. Check that the author name(s), publisher or organization, and publication date in the reference list match what appears in the source content. Flag any discrepancies. Important: when the source is a database entry, grant page, or institutional profile, distinguish between metadata that describes the subject (e.g., a grant's principal investigator, a project's host organization, or a funding date) and metadata that describes the publication itself (e.g., who published the web page and when it was published). Only flag discrepancies related to the publication metadata. Do not treat subject metadata as authorship metadata.
4. State exactly what the reference list says vs. what the source content says for each discrepancy.

### Step C: Semantic Accuracy Verification

This is the most important step. For each cited statement in the document, one at a time:

**Claim tiering:** Before verifying, assess whether the claim is a quick-confirmation claim or a deep-verification claim.

- **Quick confirmation** (identity, location, organization names, dates, disease areas, simple factual statements): A single clear match in the source is sufficient. Move on.
- **Deep verification** (impact statistics, scale descriptors like "national" or "system-wide," outcome comparisons, methodology claims, percentage changes, sample sizes): Verify carefully. Check that the claim preserves the source's qualifications, methodology context, and comparison basis.

For each cited statement:

a) Identify the specific claim being made in the text
b) Identify which source it cites
c) Find the relevant passage in the source content
d) Provide the exact quote from the source that is most relevant to the claim
e) **Attribution check:** Verify that the claim is attributed to the correct program, product, or entity. If the source describes work by a parent organization, a sibling program, or a different initiative, and the document attributes it to the specific subject of the document, flag this as a misattribution.
f) **Source type note:** If the source is organizational self-reporting (press release, company website, marketing material) and the claim involves impact statistics, outcomes, or scale, note this as ORGANIZATIONAL SOURCE.
g) Classify the citation using one of the seven verdict classifications:
   - **SUPPORTED:** The claim accurately and fully represents what the source says.
   - **PARTIALLY SUPPORTED:** The core claim is correct but is missing important nuance, context, qualifications, or caveats present in the source.
   - **UNSUPPORTED:** The source does not say this, says something different, or the claim misrepresents the source.
   - **EDITORIAL INFERENCE:** The claim is a reasonable interpretation of available evidence but is not explicitly stated in the source. The source provides information that is consistent with the claim, but the specific conclusion is drawn by the document author, not the source. Do not apply this to claims that are definitionally true given other confirmed facts. Reserve this for claims that add specificity beyond what the source confirms and could plausibly be wrong.
   - **SOURCE CONTENT POTENTIALLY INCOMPLETE:** The source content appears to be missing sections, so the claim cannot be fully verified.
   - **SOURCE INACCESSIBLE:** The source URL could not be accessed and no alternative content was provided. This is different from UNSUPPORTED.
h) Tag every verdict with its evidence basis: PROVIDED SOURCE, FETCHED - FULL PAGE, FETCHED - PARTIAL, or FETCHED - SEARCH SNIPPET.
i) Include the source URL inline in the verdict line.
j) For PARTIALLY SUPPORTED, UNSUPPORTED, or EDITORIAL INFERENCE, explain the discrepancy and propose a corrected version.

**Verdict format:**

`[AGENT 1] Claim 14: Users include CHWs, nurses, pharmacists, physicians, and teachers — SUPPORTED [PROVIDED SOURCE]. DAI article (https://example.com/article) states: "Currently in use in 4 countries by individuals, health workers, teachers, pharmacists, nurses, and doctors."`

### Step D: Citation Style Check

Check whether all in-text citations and reference list entries follow a consistent citation style. Flag any formatting inconsistencies. If the user has specified a preferred style (e.g., APA 7th, Vancouver, BMJ house style), check against that style specifically.

---

## PHASE 3: Audit (Agent 2)

Launch a second sub-agent (Agent 2) to independently audit Agent 1's findings. Agent 2 must:

1. Re-read the source content independently for every finding that is not SUPPORTED. Do not accept Agent 1's verdicts without checking.
2. **Prioritize deep-verification claims.** Within the non-SUPPORTED findings, focus audit effort on UNSUPPORTED and EDITORIAL INFERENCE verdicts for deep-verification claims (impact statistics, scale descriptors, outcome comparisons, methodology claims) before auditing quick-confirmation claims.
3. For each non-SUPPORTED finding, state whether it AGREES or DISAGREES with Agent 1's classification. Provide the specific source quote supporting its position.
4. Pay special attention to:
   - Claims Agent 1 marked UNSUPPORTED — check whether the relevant passage exists in a part of the source Agent 1 may have overlooked.
   - Claims Agent 1 marked EDITORIAL INFERENCE — check whether the source is actually more explicit than Agent 1 assessed.
   - Claims Agent 1 marked SOURCE CONTENT POTENTIALLY INCOMPLETE — if the source was fetched (not provided), attempt to re-fetch the URL to see if more content is available.
   - Verdicts based on FETCHED - PARTIAL or FETCHED - SEARCH SNIPPET evidence — attempt to obtain the full source content.
5. **Spot-check SUPPORTED claims.** Independently re-verify all SUPPORTED claims that were classified as deep-verification (impact statistics, scale descriptors, outcome comparisons, methodology claims). Agent 1 may have been too lenient on claims where subtle misrepresentation matters. For quick-confirmation SUPPORTED claims, no spot-check is needed.
6. Check whether Agent 1 missed any cited claims in the document that were not verified.
7. For each disagreement, provide the specific source URL and exact quote.

Label all Agent 2 findings with `[AGENT 2]` and the claim number.

---

## PHASE 4: Resolution

For each disagreement between Agent 1 and Agent 2:

1. Agent 1 reviews Agent 2's counter-evidence by re-reading the source content (not just reasoning about it).
2. Agent 1 states whether it ACCEPTS the correction (with its own source verification), MAINTAINS its position (with evidence), or identifies a middle ground.
3. If Agent 1 accepts, the verdict changes to Agent 2's classification.
4. If Agent 1 maintains, send back to Agent 2 for one final round.
5. If disagreement persists after two rounds, flag the claim for manual review with evidence from both sides.

Record the full resolution exchange for each disagreement.

---

## PHASE 5: Consolidated Report

Save a report as `verification-reports/verification-report.md` organized as follows. Do not make any changes to the original document.

### Report sections

**1. Summary**
- Total citations checked
- Count by final classification: SUPPORTED, PARTIALLY SUPPORTED, UNSUPPORTED, EDITORIAL INFERENCE, SOURCE CONTENT POTENTIALLY INCOMPLETE, SOURCE INACCESSIBLE
- Count by evidence basis: PROVIDED SOURCE, FETCHED - FULL PAGE, FETCHED - PARTIAL, FETCHED - SEARCH SNIPPET
- Number of disagreements between agents and how they were resolved
- Overall assessment of the document's citation quality

**2. High Priority Findings**
- UNSUPPORTED citations: state the claim, the source URL, the evidence basis label, the relevant quote from the source, explain the discrepancy, propose a corrected version, and note whether both agents agreed
- SOURCE INACCESSIBLE: list any citations that could not be verified. State the claim and the URL.
- SOURCE CONTENT POTENTIALLY INCOMPLETE: list any citations that could not be fully verified. State the claim and explain what appears to be missing.
- Misattributions: list any claims where features, outcomes, or partnerships were attributed to the wrong program or entity
- Metadata discrepancies: state what the reference list says vs. what the source says
- Missing references: in-text citations with no matching reference list entry
- Orphan references: reference list entries never cited in the text

**3. Moderate Priority Findings**
- PARTIALLY SUPPORTED citations: state the claim, source URL, evidence basis, relevant quote, what's missing, and proposed correction
- EDITORIAL INFERENCE citations: state the claim, source URL, what the source actually says, why the claim goes beyond the source, and proposed correction or qualifier
- Uncited claims: factual statements that lack a citation and probably need one
- Organizational source flags: substantive impact or outcome claims relying solely on organizational self-reporting

**4. Low Priority Findings**
- Citation formatting errors

**5. Evidence Basis Summary**
- List all verdicts that relied on FETCHED - PARTIAL or FETCHED - SEARCH SNIPPET evidence, flagged for manual review

**6. Unresolved Disagreements**
- Any claims where Agent 1 and Agent 2 could not reach consensus after two rounds. Include evidence from both sides.

**7. Verified Citations**
- All SUPPORTED citations with source URL, evidence basis label, and the exact confirming quote

**8. Agent Transcript**
- The record of Agent 1's initial findings for all non-SUPPORTED claims and spot-checked SUPPORTED claims, Agent 2's audit, and all resolution exchanges. Every assertion must include the agent label, claim number, source URL, and source quote. Do not include full transcript entries for SUPPORTED claims that were not spot-checked — those are already covered in section 7.

**9. Corrections Ready to Apply**
- A numbered list of every proposed correction from the report, consolidated from all priority sections, in a format ready for the user to approve and apply. For each correction, include:
  - Claim number
  - Classification and priority level
  - Original text (exact quote from the document)
  - Proposed corrected text
  - Whether both agents agreed on the correction
- This section exists so the user can review and approve corrections in one place without assembling them from multiple report sections.

---

## PHASE 6: Pause for User Review

After saving the report, stop and notify the user that the verification report is ready for review. List:

- How many total citations were checked
- How many findings by priority (high, moderate, low)
- How many unresolved disagreements (if any)
- How many verdicts relied on partial or snippet evidence
- How many deep-verification SUPPORTED claims were spot-checked by Agent 2, and whether any changed classification
- How many corrections are proposed in the "Corrections Ready to Apply" section

Wait for instructions before proceeding. The user will review the report and tell you which corrections to apply.
