---
name: citation-verification
description: >
  Run comprehensive citation verification on documents with inline citations, checking whether
  each cited source actually supports the claims made. Uses sub-agents for cross-verification,
  supports pre-fetched source content or live URL fetching, and produces a structured report
  with proposed corrections. Use this skill whenever the user asks to verify citations, check
  citations, fact-check a document against its sources, verify references, audit sources, or
  check whether sources support claims. Also trigger on "are my citations accurate," "do my
  sources actually say this," "check my references," "verify this report," "run citation
  verification," or "check if these claims are supported." Even if the user just says "check
  this document" in the context of a document with citations, use this skill. Do NOT use for
  general fact-checking without a source document, or for editing without verification.
---

# Citation Verification

Runs a six-phase automated citation verification on a document with inline citations and a reference list. Checks every cited claim against its source, uses two sub-agents for independent verification and audit, and produces a structured report with proposed corrections.

## When to use

This skill handles the full pipeline: source gathering, claim-by-claim verification, independent audit, disagreement resolution, consolidated reporting, and user review pause. It works with any combination of pre-fetched sources, PDFs, and live URL fetching.

## Before you start

Read the full verification prompt at `references/verification-prompt.md` in this skill's directory. That file contains the detailed instructions for all six phases. Load it into context before executing.

## Inputs

The user provides:

1. **A document with inline citations** — the file to verify. Can be .docx, .md, .pdf, or any readable format with numbered or named in-text citations and a reference list.
2. **Source materials** (optional) — any combination of:
   - A `source-content.md` file with pre-fetched source text
   - Downloaded PDFs of cited sources
   - Nothing (skill fetches all sources from URLs in the reference list)

## Folder structure

Set up or confirm this structure in the working directory:

```
citation-verification/
├── input/          → The document to verify
├── sources/        → Source content files, PDFs (can be empty)
└── verification-reports/  → Output reports
```

If the user doesn't have this structure, create it and move their files into place. If the user provides files without a folder structure, organize them automatically.

## Execution overview

The verification runs in six phases. Each phase must complete fully before the next begins. Do not skip or compress phases.

| Phase | What happens | Output |
|-------|-------------|--------|
| 1. Source Gathering | Inventory sources, fetch missing URLs, quality gate | `source-inventory.md` |
| 2. Initial Verification | Agent 1 verifies every citation claim-by-claim | Agent 1 findings |
| 3. Audit | Agent 2 independently audits all non-SUPPORTED findings + spot-checks deep-verification SUPPORTED claims | Agent 2 findings |
| 4. Resolution | Agents resolve disagreements (max 2 rounds) | Resolved verdicts |
| 5. Consolidated Report | Structured report with all findings and corrections | `verification-report.md` |
| 6. Pause | Stop and notify user with summary stats | User review |

### Key design elements

**Source modes:** Every verdict is tagged with its evidence basis — PROVIDED SOURCE, FETCHED - FULL PAGE, FETCHED - PARTIAL, FETCHED - SEARCH SNIPPET, or SOURCE INACCESSIBLE. This tells the user how much to trust each verdict.

**Claim tiering:** Claims are classified as quick-confirmation (names, dates, locations — single match sufficient) or deep-verification (statistics, scale descriptors, outcome comparisons — requires careful checking of qualifications and context). This focuses audit effort where it matters.

**Seven verdict classifications:**
- SUPPORTED — claim accurately represents the source
- PARTIALLY SUPPORTED — core claim correct but missing nuance/caveats from source
- UNSUPPORTED — source doesn't say this or says something different
- EDITORIAL INFERENCE — reasonable interpretation but not explicitly stated in source
- SOURCE CONTENT POTENTIALLY INCOMPLETE — source text appears truncated; can't fully verify
- SOURCE INACCESSIBLE — URL couldn't be reached and no alternative content available

**Sub-agent architecture:** Agent 1 does the initial verification. Agent 2 audits all non-SUPPORTED findings independently and spot-checks deep-verification SUPPORTED claims. Disagreements go through up to two resolution rounds before being flagged for manual review.

**Source quality gate:** After Phase 1, if more than half the sources are inaccessible or partial, pause and notify the user before proceeding. This prevents running a full verification on inadequate source material.

## Running the verification

1. Read `references/verification-prompt.md` from this skill's directory
2. Confirm the folder structure and locate the input document
3. Execute the prompt phases 1–6 sequentially, following every instruction in the reference file
4. After Phase 6, stop and present the summary to the user

## After the verification

When the user has reviewed the report and tells you which corrections to apply:

**Apply corrections:**
- Open the original document
- Apply only the approved corrections (user specifies by number, priority level, or "all")
- Save as `input/[filename]-revised.[ext]`
- Do not change any text that was not flagged

**Generate a manual checklist** (if requested):
- Create a .md file with 4 columns: #, Report Claim, Source(s) with URLs, Relevant Source Text
- Save as `verification-reports/citation-checklist.md`

**Re-verify corrections** (if requested):
- Check corrected statements against their sources
- Classify each as SUPPORTED, PARTIALLY SUPPORTED, or UNSUPPORTED

## Tools used

This skill uses only built-in capabilities:
- Web search and web fetch (for source content retrieval)
- File reading (for input documents, PDFs, source content files)
- Sub-agents (for Agent 1 verification and Agent 2 audit)
- Document creation (for markdown report output)

No external connectors or MCP servers required.

## Adapting for different source types

| Scenario | Setup |
|----------|-------|
| All sources are URLs | Leave `sources/` empty; skill fetches everything in Phase 1 |
| All sources are PDFs | Place PDFs in `sources/`; skill uses them as provided sources |
| Pre-fetched source-content.md | Place in `sources/`; skill uses directly |
| Mix of PDFs, pre-fetched, and URLs | Place what you have in `sources/`; skill uses provided content and fetches only what's missing |

## Important notes

- **Pre-fetched sources are the most reliable path.** You control extraction completeness and can supplement failed URLs before verification.
- **Evidence basis labels matter.** PROVIDED SOURCE and FETCHED - FULL PAGE are high-confidence. FETCHED - PARTIAL and FETCHED - SEARCH SNIPPET are provisional.
- **Unresolved disagreements are your top manual-check priority.** If the agents can't agree after two rounds, a human needs to read the source.
- **EDITORIAL INFERENCE is not necessarily an error.** Some inferences are worth keeping with softened language. The user decides.
- **SOURCE CONTENT POTENTIALLY INCOMPLETE is not the same as UNSUPPORTED.** The former means the source text looks truncated; the latter means the source actively doesn't support the claim. Getting this distinction right prevents false negatives.
