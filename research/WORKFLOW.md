# Research workflow

Start with verification, design, experimentation, interpretation, or writing as the task requires. Use the existing record for each topic or experiment.

## Recording rules

- Each fact has one home in the table below. Other files link to it and do not repeat its content or numbers.
- Records hold the current state. Replace outdated text instead of appending to it, and delete what no longer applies. Git keeps the history, so change history does not go into the records.
- Keep entries short. One or two sentences per decision, status item, or next step are usually enough. Record what a later session needs to continue, not how the current turn went.
- Key decisions belong to the user. Before recording one, state it to the user and record it only after they explicitly agree. Suggestions the user has not taken up, from the agent or from an outside review, are left out of the records.
- Results of a review, whether of a manuscript, code, or a design, are not kept as a document. Each adopted item becomes a change to the reviewed work, and an item the user accepted but that is not yet done becomes a next step. Declined and unanswered items are dropped.

## File creation rules

- Check for an existing directory or file with the same purpose. Use established entry points and the paths below. Create the files and parent directories needed for the current deliverable. Add other top-level directories or research document types when requested.
- Use the system temporary directory for debugging files.
- When a project starts or its objective changes, record the user's background, constraints, and current question in `research/CONTEXT.md`.

| Output | Location and content |
| --- | --- |
| Goal, plan, status, blockers, next steps, and key decisions | `research/CONTEXT.md`. A key decision records what the user decided and why, in one or two sentences, once the user has agreed to record it. Revise or remove a decision when it is overturned. |
| Literature review, technology selection, research gap, or novelty finding | In `research/LANDSCAPE.md`, use one section per question. Record the question, search date and scope, current conclusion, conditions, decisive sources, and evidence gaps. Keep detailed reading notes in Zotero after collection. |
| Actionable research plan, method choice, or technical design | In `research/designs/<topic>.md`, record the problem, constraints, candidates, recommendation and reasoning, implementation boundaries, and a way to verify or falsify the choice. Indicate the document's proposal or adoption status. |
| Experiment plan or results | In `research/experiments/<experiment>.md`, record the question, controls, variables, sample, criteria, and status. Update the same record with the results, limitations, and verification details. |
| Project code or a behavior change that needs verification | Use the existing source tree or `src/` in a new project. Put build configuration in the location expected by the tool. Use the existing test location or `tests/` in a new project. |
| Experiment scripts and configuration | Use `experiments/<experiment>/` for the actual entry point and configuration. Put reusable components in the project source tree. |
| Experiment output worth keeping | Use `results/<experiment>/<run>/` or the established output location. Create it when the experiment runs. Keep raw outputs, metrics, and logs needed for verification and link them in the experiment record. Keep weights, large datasets, and full outputs outside Git and record their location. Link external tracking runs when used. |
| Input data or test examples | Use the established data location or `data/` in a new project. Record the source and version of external data in the experiment record. |
| Manuscript, figure, or bibliography | Use the established manuscript and output paths, or `paper/` for a new manuscript. Make figures and claims traceable to experiments or literature. |

When progress changes the next step, update the plan, status, and next steps in `research/CONTEXT.md` and link the relevant records. If new evidence overturns a conclusion in `LANDSCAPE.md`, revise the section; if the change alters a project decision, revise that key decision too.

## Experiment records

Use the same `<experiment>` name for the experiment record, scripts, and results. Keep that name for reruns and give each run its own `<run>` in the output location.

Track experiments as **Planned**, **Running**, **Completed**, or **Blocked**. Leave unmeasured result fields open while planning.

- The record starts with the status and the current result. Earlier runs are one row each in a run table: run, date, code version, result, what changed, and output location. Interpretation and limitations describe the current run only.
- Before a run, commit the relevant code or record a diff so the recorded version matches the code used.
- For a run that continues beyond the current turn, set the status to **Running**. Record its ID, machine, startup command, logs, output location, and estimated completion time. Link it in `research/CONTEXT.md` and check its status when resuming.
- After a run, record the measured numerator and denominator, conditions, limitations, code version, configuration, seed, raw output location, and reproduction command. When comparing methods, report results across multiple seeds and their variability, or explain the choice to use a single run.

## Zotero collection

Use one Zotero collection per project. Record its name, whether automatic additions are enabled, and pending proposals in `research/CONTEXT.md`. One paper can belong to multiple collections.

- When a collection is first needed and none is recorded, create one named after the project and record it. An empty collection needs no confirmation.
- When research adds or overturns a conclusion, or the user adds a reference, propose additions and removals with a reason for each. Put the proposal in its own paragraph at the end of the summary, end it with a question, and record the items under pending proposals in `CONTEXT.md`.
- Update the collection after confirmation and clear the answered items from the pending list, including declined ones. If automatic additions are enabled, add qualifying items directly and report them. Always wait for confirmation before removing items. While proposals remain pending, raise them again in the summary of the next research task.
- Consider adding verified key sources in `LANDSCAPE.md`, experimental baselines and controls, and work intended for manuscript citation. Check for duplicates by DOI or arXiv ID. Use the published DOI for published articles and the arXiv link for arXiv-only work.
- Consider removing a paper from the project collection when it no longer supports a current conclusion and does not appear in a manuscript or experiment. If a newer version supersedes it, suggest merging duplicates in Zotero.
- Limit writes to creating the project collection, adding or removing items in it, and creating item notes. Library items, notes, and collections are deleted by the user in Zotero.
