# Research Harness

How this repository's agent setup works: project records, skills, and Zotero. The project itself is described in [README.md](README.md).

Give the agent the background and the research task for the current round. `AGENTS.md` has the agent update the matching project records in the same turn, so the next session can resume from the repository.

## Repository structure

```text
README.md                      Project overview
HARNESS.md                     This guide
AGENTS.md                      Agent handoff and delivery rules
CLAUDE.md                      Imports the same rules
.agents/skills/                On-demand research and writing skills
.claude/skills/                Links to the same skills
research/
  WORKFLOW.md                  Research outputs and where to record them
  CONTEXT.md                   Plan, current progress, next steps, and key decisions
  LANDSCAPE.md                 Literature and technical evidence
  designs/<topic>.md           Substantive research and technical designs
  experiments/<experiment>.md  Plans, criteria, and interpretation
src/                           Project code and reusable components
experiments/<experiment>/      Experiment entry points, scripts, and configurations
results/<experiment>/<run>/    Logs, metrics, and outputs for one run
data/                          Input data and examples kept in the project
tests/                         Project tests
paper/                         Manuscripts and bibliography files
```

For a request to compare three options and propose a validation plan, the agent records the evidence, trade-offs, proposed experiments, and current progress. Running the experiment adds results and run details to the same record. [Research workflow](research/WORKFLOW.md)

Update existing topic and experiment records first. Each fact is recorded once and linked elsewhere; records hold the current state and Git holds the history. Keep the overall plan, status, and key decisions in `research/CONTEXT.md`. A planned experiment starts with its research record. Create code, experiment, and results directories when the deliverable calls for them. [File creation rules](research/WORKFLOW.md#file-creation-rules)

## Research skills

| Skill | When to use it |
| --- | --- |
| [`paper-search`](.agents/skills/paper-search/SKILL.md) | Find representative and recent work and explore adjacent methods and reading leads. |
| [`research-gap-finder`](.agents/skills/research-gap-finder/SKILL.md) | Identify evidence-based, testable questions from an existing topic or body of work. |
| [`scoop-check`](.agents/skills/scoop-check/SKILL.md) | Check a specific contribution against the closest prior work. |
| [`technology-selection`](.agents/skills/technology-selection/SKILL.md) | Compare current implementation or deployment options against project conditions. |
| [`paper-writing`](.agents/skills/paper-writing/SKILL.md) | Plan, draft, or review a paper or section, and optionally calibrate to a target venue. |
| [`paper-diagram`](.agents/skills/paper-diagram/SKILL.md) | Draw teaser, method-overview, and system figures as editable vector sources. |
| [`paper-plot`](.agents/skills/paper-plot/SKILL.md) | Turn experimental results into publication-quality plots with reproducible scripts. |

Use `paper-search` to gather evidence for `research-gap-finder`, or start gap analysis from material already available. Use `technology-selection` for a concrete adoption decision. Select skills based on the request. External verification requires network access. If that is unavailable, the agent states the limitation, does not list sources from memory, and proceeds using project sources and measurements. Cite checked sources and label unchecked sources as unverified. Codex and Antigravity discover the skills in `.agents/skills/`. Claude Code uses the relative symlinks in `.claude/skills/`. If symlinks are unavailable, open the `SKILL.md` files in the table directly.

The research skills draw on the following examples and use the agent's available search tools. [Research Scholar search and gap analysis](https://github.com/Yash-Kavaiya/research-scholar-agent-skills) · [Microsoft Scoop Check](https://github.com/microsoft/ResearchStudio/blob/main/ResearchStudio-Idea/skills/scoop_check/SKILL.md)

The writing and diagram skills draw on [Ten simple rules for structuring papers](https://doi.org/10.1371/journal.pcbi.1005619), [Ten simple rules for better figures](https://doi.org/10.1371/journal.pcbi.1003833), Michael Black's [writing](https://perceiving-systems.blog/en/news/writing-a-good-scientific-paper) and [novelty](https://perceiving-systems.blog/en/news/novelty-in-science) posts, [Jia-Bin Huang's tips](https://github.com/jbhuang0604/awesome-tips), robotics writing guides from [Brown H2R](https://h2r.cs.brown.edu/category/writing/), [Dmitry Berenson](https://docs.google.com/document/d/1_q-gOj2v06kOq1NHeZXWr2gBwEephvOcpCewSYSmMwc/pub) and [R-LEAF](https://rleaf.mathnum.inrae.fr/resources/paper/), the [academic-diagram skill](https://github.com/plbbl/academic-diagram-skill), and 2026 award papers from CoRL, RSS, ICRA, and CVPR, listed in each skill's exemplars.

## Zotero

Use Zotero by default to find saved literature and keep PDFs, metadata, annotations, and citations. Record the project's collection in `research/CONTEXT.md`. The same item can belong to multiple collections. Use public search to check recent work and implementations. Record project-specific comparisons, gaps, novelty assessments, and stable source links in `research/LANDSCAPE.md`.

The agent creates the project collection when it is first needed. After a research round, it asks whether to add or remove specific items and keeps unanswered proposals in `CONTEXT.md` until you accept or decline them. Enable automatic additions in `CONTEXT.md` to skip confirmation for additions. Removals from the collection always require confirmation and leave the library item intact. The agent does not delete Zotero items. [Zotero collection rules](research/WORKFLOW.md#zotero-collection)

### Setup

Managing project collections requires Zotero write access. Use `zotero-cli` for project writes. It is provided by the community-maintained `zotero-mcp` project. [zotero-mcp](https://github.com/54yyyu/zotero-mcp)

| | Codex | Claude Code |
| --- | --- | --- |
| Built-in integration | The Zotero plugin supports searching, BibTeX exports, manuscript citations, and imports into the currently selected collection. | None configured by this project. |
| Project collection changes and item notes | `zotero-cli` skill in `~/.codex/skills/zotero-cli/` | `zotero-cli` skill in `~/.claude/skills/zotero-cli/` |
| Tool choice | Use the plugin or `zotero-cli` for search and citations. Use `zotero-cli` for project writes. | Use `zotero-cli`. |

Both agents use the same Zotero Desktop library through the local API at `127.0.0.1:23119`. Install the shared skill in the user directory. An agent with shell access can do the command-line steps. The Zotero settings and authorization dialogs require the user.

1. In Zotero 7 or later, open **Settings → Advanced** and enable **Allow other applications on this computer to communicate with Zotero**.
2. Install the CLI with `uv tool install zotero-mcp-server`.
3. For Claude Code, run `zotero-mcp install-skill --target claude-user`. For Codex, run `zotero-mcp install-skill --target agents --root <temporary-directory>` and copy the generated `.agents/skills/zotero-cli/` into `~/.codex/skills/`. Use the temporary directory because the installer edits the target project's `AGENTS.md`.
4. Configure write access. On Zotero 10 or later, run `zotero-mcp authorize-local`, choose **Always Allow** in Zotero, and verify with `zotero-mcp authorize-local --status`. **Allow** grants a one-time key. On earlier versions, create a key in the zotero.org account settings and set `ZOTERO_API_KEY` and `ZOTERO_LIBRARY_ID` directly in your environment.

When shell access is available, prefer the CLI skill. To use MCP with Claude Code, run `claude mcp add zotero -e ZOTERO_LOCAL=true -- zotero-mcp`. With Codex, add `[mcp_servers.zotero]` to `~/.codex/config.toml` and set `command = "zotero-mcp"`, `args = ["serve"]`, and `env = { ZOTERO_LOCAL = "true" }`.

For LaTeX, export selected Zotero items to `references.bib` next to the manuscript. To refresh the export automatically, enable **Keep updated** for the project collection. Research can also use DOIs, public links, and the project's existing citations. [Better BibTeX automatic export](https://retorque.re/zotero-better-bibtex/exporting/auto/)
