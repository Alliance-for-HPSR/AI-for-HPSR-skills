# hpsr-skill-discipline — building and auditing skills against the report

**Version 1** · Released alongside the *AI for HPSR* report.

Start here if you intend to build your own skill, or to check one you already have.

## What it does

Carries the disciplines of the *AI for HPSR* report into any skill being built, and audits existing skills against them. It runs in two modes: build mode layers the requirements into a skill as it is written, and audit mode scores an existing skill against a ten-check rubric, shows what is missing with evidence, and proposes concrete edits. The checks cover a documented process and audit trail, verifiers proportionate to stakes, an explicit drift check, preserved disagreement, human-owned framing and legitimacy-bearing work, AI-use disclosure, an appropriateness gate that allows the skill to decline, and a defensibility close.

It is the one skill in this library whose subject is the report rather than a research task. It is how the report keeps being true of things built after it.

## What it can and cannot establish

An audit tells you whether a skill has the machinery the report asks for. It does not tell you whether the skill works.

A skill can carry every gate, log and disclosure field the rubric asks for and still encode a bad method, retrieve from a poor source set, or produce confidently wrong output. The rubric checks for the presence and placement of safeguards, not for the validity of what happens between them. Passing the audit means a skill is inspectable and its failures are likely to be visible, which is a lower bar than being correct and a necessary condition for it.

The audit is also a reading, not a measurement. `scripts/audit_skill.py` matches evidence for each check and returns present, partial or absent per dimension, but that output is triage: it flags what to look at, it does not decide. A skill can satisfy a check textually and defeat it in practice, most commonly by placing a gate where it is convenient rather than where judgement is constitutive of the method.

Proportionality is a judgement the rubric cannot make for you. A skill that drafts an internal summary and one that prepares material for a policy decision should not carry the same verification burden, and applying the full rubric to low-stakes work produces ceremony rather than defensibility.

## Where a human must intervene

Every scored dimension. The rubric produces a verdict and the evidence behind it; whether that verdict is right, and whether the proposed edit is the correct response, is the builder's call. In build mode, the placement of gates is the decision that matters most and the one the skill cannot make well on its own, because it depends on which steps in your method carry the judgement.

The appropriateness gate is also human territory. A skill that should not exist — because the method it would automate is constituted by human reflexivity, or because the work is legitimacy-bearing — is a finding the audit can raise and only a person can act on.

## Requirements

Runs in any system that can read a skill folder. The audit script needs script execution to run; without it, the rubric can still be applied by reading, which is slower and no less valid. Reference material in `references/hpsr-disciplines.md` carries the report's own language with section pointers, so the audit quotes the source rather than paraphrasing it.

## Known failure modes

Compliance theatre, where a skill acquires the vocabulary of gates and logs without the structure that enforces them. Over-application to low-stakes tasks, which trains people to ignore the discipline. And treating an audit pass as an endorsement of the skill's outputs, which it is not and cannot be.

## Status

Available.
