---
name: paper-writing
description: Plan, draft, restructure, or review a research paper or one of its sections (abstract, introduction, related work, method, experiments, discussion, conclusion) so that it reads clearly and persuasively. Use for embodied AI, robotics, and digital twin papers, and for choosing or calibrating to a target venue.
---

# Paper writing

A good paper tells one story: a problem worth solving, the insight that makes it solvable, and evidence that the insight works. These are defaults distilled from experienced authors and 2026 award papers in robotics and vision, not rules. Conventions shift quickly; when a choice matters, check what strong papers from the last year do. Depart from them when the paper's own story is better served, and keep the author's established voice and decisions.

## Before drafting

When reviewing an existing draft, extract the story and the claim–evidence map from it instead of building them, then go to Reviewing a draft.

- Read what exists first: the current manuscript and its template, `research/CONTEXT.md`, and the designs, experiment records, and results the paper reports. Work in the manuscript's existing files and format.
- State the story in three sentences: the problem and why it matters, the key insight or idea (not the list of components), and the result that shows it works. If this is hard, the paper is not ready to be written; say so and help sharpen it.
- Build a claim–evidence map: each contribution, the experiment, measurement, proof, or citation that supports it, and where it appears. A claim without evidence is narrowed or dropped. Numbers, citations, and results come only from the project's records, `results/`, the manuscript, or sources checked this session (Zotero for citations), never from memory.
- Identify the paper type, since it decides the middle of the paper: a method paper (insight → method → experiments that test it), a system or hardware paper (capability → design → what the system enables), a concept or position paper for engineering venues (requirements → analysis → proposed model → validation or case study), or a study or benchmark (question → protocol → findings).
- Optional, when a target venue is known or being chosen: calibrate to it before drafting, or before revising a finished draft. See [venue calibration](references/venue-calibration.md).

## Shape of the paper

The paper is an hourglass. The introduction converges from a broad goal to one specific gap and the paper's answer. Problem statement, method, and experiments stay narrow and concrete. The discussion and conclusion open back out to what the result means, where it stops holding, and what it makes possible. The abstract is the same hourglass in miniature.

Each section has a different job and a different voice. Read [section guide](references/sections.md) for what each section must do, what to foreground, and how it typically goes wrong.

## Drafting

- Write in the order that keeps the story honest: problem statement and method, experiments, then related work, introduction, abstract, and title last. Revisit the introduction once results are known.
- Outline one sentence per paragraph first and check that the sentences alone tell the story. Then write paragraphs.
- Write for a capable reader outside the immediate subfield. Define terms once, keep one name per concept, and keep the contribution's name and phrasing identical throughout.
- For sentence and paragraph craft, read [prose](references/prose.md) when drafting or polishing.
- Figures carry the story for skimming readers: plan Fig. 1 and the method overview together with the introduction. Use the `paper-diagram` skill for diagrams and `paper-plot` for data figures.

## Reviewing a draft

Read it first as a reviewer with limited time: abstract, Fig. 1, introduction, figure captions, conclusion. Can they state the problem, insight, and result? Then check the claim–evidence map, section jobs, and prose. Report the issues that most affect understanding or acceptance first, with concrete rewrites. Rewrite whole paragraphs when the structure is wrong; polish words only when it is right. Change only what the request covers and preserve technical content, numbers, citations, and the author's terminology.
