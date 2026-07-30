# Agent teams

An agent team is several skills and agents with defined roles and, critically, separated permissions — a checker that cannot edit what it checks, a retriever that cannot draw conclusions, a writer that cannot reach the web. Where a skill makes one behaviour structural, a team makes *checking* structural, by giving the reviewer standing that the author cannot quietly revoke.

That separation is a property of the system running the team, not of the instructions. A team pasted into a model that runs everything in one context loses precisely the thing that makes it worth having: an agent that could edit the work it was asked to criticise is not an independent check, however carefully it is instructed.

## `hpsr-research-team`

**Version 0.6.0 · Available, in active development**

A principal-investigator protocol coordinating fourteen specialist agents, packaged as a plugin.

The protocol triggers when someone brings a research question, sequences the agents, enforces three human gates — framing, codebook approval, final sign-off — and requires an audit log. The agents cover evidence retrieval, country and health-system context, qualitative and quantitative analysis, health economics, systems thinking, policy and stakeholder analysis, fact-checking, adversarial critique, ethics screening, synthesis, data visualization and communications. It ships with an MCP server for literature retrieval across Europe PMC, PubMed, OpenAlex and WHO IRIS.

Two design decisions are worth understanding before running it, because they are the point rather than the packaging.

**Verification roles are read-only.** The fact-checker and the critic can read everything and write nothing. Their findings come back as claims for a person to act on, and cannot silently alter the work they reviewed.

**The synthesis writer has no web access.** It can draw only on what is already in the run folder, so it cannot introduce a source that has not been through retrieval and verification.

### What it cannot do

It does not make a run correct. It makes the run inspectable, and it makes disagreement between agents visible rather than settled in private.

Every agent in it is the same kind of system, so the agents share blind spots. A fact-checker and a drafter that agree may be agreeing because they were built the same way, not because the claim is sound. The human gates exist because that residual risk cannot be engineered away, only handed to a person.

Version 0.6.0 means what it says. It has been used on real work — including an adversarial review of the report that produced it, which found three critical problems in a draft that had already passed several checks — but it is not finished, and the agent definitions will change.

### Requirements

A system that supports plugins, agent definitions and per-agent tool permissions. Without those, the agent instructions can still be read and used as method statements, but the separation of duties is gone, and with it the reason to prefer a team over a single skill.

Node is required for the literature MCP server. The agent files are plain markdown and can be read, adapted or reused independently.
