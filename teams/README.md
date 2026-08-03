# hpsr-research-team plugin

An AI-assisted HPSR research team, packaged for Claude Cowork and Claude
Code. Built in 2026 following the
AI-for-HPSR report's defensibility disciplines: human-owned framing, audit
trails, verification before hand-off, preserved disagreement, and
defensibility closes on every deliverable.

## What's inside

- **`skills/hpsr-team/`** — the PI protocol. Triggers when you bring a
  research question; coordinates the agents, enforces the three human gates
  (framing, codebook approval, final sign-off), and requires the audit log.
- **`agents/`** — 14 specialists: librarian, country analyst, qualitative
  and quantitative researchers, systems scientist, policy analyst,
  fact-checker, critic, ethics screener, synthesis writer, dataviz expert,
  comms specialist. Verification roles are read-only by design; the
  synthesis writer has no web access by design.
- **`mcp/hpsr-literature.cjs`** — self-contained literature MCP server
  (no npm install needed; requires Node 18+): Europe PMC search + full
  text, PubMed search + abstracts, OpenAlex search + citation snowballing,
  WHO IRIS search + item metadata/PDF links.

## Install

- **Cowork:** share/open the `.plugin` file and accept the install prompt.
- **Claude Code:** unzip into a plugin directory and install per your
  marketplace/plugin setup, or copy `agents/` into a project's
  `.claude/agents/` and register `mcp/hpsr-literature.cjs` in `.mcp.json`
  for a plugin-less setup.

Optional environment variables for the MCP server: `NCBI_API_KEY` (higher
PubMed rate limits), `OPENALEX_MAILTO` (OpenAlex polite pool).

## Optional companions

Agents use these when installed, and degrade gracefully when not:
`causal-loop-diagram`, `aiim-matrix`, `argument-map`, `qualitative-coding`,
`hpsr-rapid-review`, `dataviz`, `pptx`, `docx` skills, plus your
organization's own house-style/brand skills (name them in briefs — the
team is organization-neutral); Canva and Descript connectors (comms specialist);
Epistemonikos and Google Scholar are driven through the browser (no API).

## Accountability

Deliverables end with the seven-question defensibility close; accountability
always names a person, never an agent.
