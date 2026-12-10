# Section guide

What each section is for, where it sits in the hourglass, and how it usually goes wrong. Typical lengths are for an 8-page IEEE two-column robotics paper; scale to the venue. Where the author, the project's records, or the venue have their own conventions (for example on how limitations are stated), those take precedence.

## Title and abstract

- Title: the contribution or the capability, concrete and searchable. Avoid cute titles. Name the method only if the name will be reused.
- Abstract, one paragraph, a miniature hourglass: context (one sentence) → the specific gap and why it matters → the key idea → how it is evaluated → the headline result with its comparison → what it enables. Results never come before the reader has the context. If the abstract does not tell the problem–insight–result story, the paper probably does not either.

## Introduction (converges; about 1 to 1.5 pages)

Reviewers form their opinion here, so it gets the most revision. It must answer, in roughly this order:

1. What is the goal or problem, and why does it matter? Open either from the problem (a concrete task the robot cannot do well, a failure in practice, an application need) or from the field (a broad trend and its missing piece). A concrete example or the Fig. 1 scenario is often the strongest opening. Many recent strong papers sharpen this into one explicit question that the paper then answers.
2. Why is it hard? Name what makes the obvious or brute-force approach fail.
3. Why is it unsolved? Name the specific shortcoming of each family of prior approaches in one clause each, not a list of papers. This is the gap, stated in one place, sharply.
4. What is the key insight? The idea that makes the hard problem tractable, stated in plain words before any technical detail, often with a short memorable name for it. In strong papers this lands in the middle of the introduction, right after the gap.
5. What does the paper do, and how do we know it works? The approach in one paragraph, then the evaluation scope and the headline result with its comparison. Concrete numbers here (success rates against the strongest baseline, speedups, compute or cost savings) are now common and persuasive when the evidence is solid.
6. Contributions: two to four items, as bullets or one compact paragraph. Each must be true, supported in the paper, and something the community would care about. A list of components is not a contribution; what they make possible is.

Fig. 1 (teaser) is the visual abstract, referenced in the first paragraphs. It shows one of: the capability or result, why existing approaches fail, or a simple overview of the idea. Avoid a dense system diagram on page one.

Goes wrong when: it reads as a related-work survey; the gap is vague ("little attention has been paid"); the insight is buried in the method; "we are interested in X" replaces why X matters; contributions overclaim or restate the method's parts; an outline paragraph eats space a page-limited paper needs.

## Related work (positions; about 0.5 to 0.75 page)

- Group work by theme or approach, not by paper. For each group: what it achieves, its limit with respect to this paper's problem, and how this paper differs. One key contrast per group is enough.
- Fair and generous: authors of cited work are likely reviewers. Search older work too, not only the last few years.
- Citations are not nouns: the sentence should read correctly with the citation removed.
- Place after the introduction when readers need context, or before the conclusion when the contrast only makes sense after the method.

## Problem statement or preliminaries (narrow; about 0.5 to 1 page)

- Define the setting, notation, assumptions, inputs and outputs, and the objective or metric, ideally formally. Say what is given and what is to be found.
- Do not describe the method here. Do not include background the later sections never use.
- In requirements-driven engineering papers (common at digital twin and industrial automation venues), this section is a requirements or use-case analysis. Derive the requirements from the scenario and number them so later sections can trace back to them.

## Method or proposed solution (narrow; about 2 to 3 pages)

- Open with a short overview tied to the overview figure, then explain why before how for each component.
- Tell the story of the approach, not of the search for it. Failed attempts appear only when they motivate a design choice.
- Explain important concepts in words for the gist, an equation for precision, and a figure for intuition. Equations must match the implementation.
- Enough detail to reimplement; move routine details to the appendix or supplement.
- Write what the system does with the system as subject ("the policy predicts"), present tense.
- In requirements-driven papers, map each design element back to the requirements it satisfies.

## Experiments or validation (narrow, evidence-driven; about 2 pages)

- Organize by claims or questions, not by setups. Each subsection tests one claim with matched baselines: the question, its setup, the result, and a closing sentence that answers it. Give each result right after its setup. Numbered questions (Q1, Q2, ...) or numbered key findings help when there are many.
- Each question tests a claim from the introduction. Together they deliver every promise the introduction made, and nothing claimed there is left untested.
- Describe tasks, hardware, data, baselines, metrics, and number of trials or seeds so a reader can judge fairness. Report variability and sample size with every number. Report deltas against the strongest baseline, not absolutes alone.
- Baselines: include the simplest reasonable one and the strongest available one, tuned with comparable effort. Ablations change one thing at a time and explain what each component buys.
- Concept, model, or architecture papers also need a comparison: what the naive or current practice (for example, the existing standard, a plain specification, or checking declarations without evidence) yields on the same cases, so the reader sees what the proposal adds.
- Robotics: show the robot doing the task (qualitative frames) and the numbers. Separate simulation and real-robot evidence and say what each shows. Report failure modes and what causes them; they build credibility.
- Cost is a result: when the method is faster, cheaper, or needs less data or compute, measure it (wall-clock, GPU-hours, latency, hardware cost) and plot the trade-off against performance rather than reporting success alone.
- An analysis section after the main results, asking why the method works (what changed internally, which component matters, where it breaks), is what separates strong papers from benchmark reports.
- Do not leave tables to speak for themselves: state what to look at and what it means. One message per table or plot.
- Case-study or prototype validation shows feasibility, not generality; make clear which requirements or claims it demonstrates, so the claims stay within that scope.

## Discussion and limitations (opens out; about 0.5 page, may merge into conclusion; detailed limitations may go to the appendix when the venue allows)

- Interpret, do not repeat: what do the results mean for the problem, why did the method work, where and why did it fail.
- State the scope precisely: which assumptions, tasks, hardware, or scales the evidence covers. Where limitations are stated, make them specific and pair each with what would address it, as one illustrative direction rather than a promise. Follow the author's and venue's conventions on whether and where limitations appear; avoid blanket disclaimers.
- Open out to broader implications carefully: what the result suggests for adjacent problems or the field, with claims scaled to the evidence.

## Conclusion (closes; a short paragraph or two)

- Restate what was done and shown, concretely and in past tense, for readers who skip to the end. It is not a copy of the abstract.
- End on what the work makes possible next. Keep future work short; a long list reads as unfinished work.

## Appendix and supplement

- What the main text promises must be there: implementation details, extra results, failure cases, prompts, hyperparameters. A short video showing the robot is often the first thing reviewers watch.
