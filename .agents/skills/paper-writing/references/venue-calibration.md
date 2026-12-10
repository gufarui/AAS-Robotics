# Venue calibration (optional)

Use when a target venue is known, when choosing between venues, or when a finished draft is being retargeted. Skip it when the user only wants a section drafted. Venues differ in what a contribution looks like, what evidence reviewers expect, and how long and formal the paper is. An industrial automation conference, a robot learning conference, and a robotics journal reward different papers.

## Choosing a venue for a finished or planned paper

Compare two or three candidates on fit of topic and contribution type (method, system, concept, application), evidence the draft actually has (real-robot results, case study, formal validation), page limit against the draft's length, and deadline. Check current calls for papers and recent proceedings; do not rely on memory for deadlines, limits, or scope. Recommend one with the reasons, and note what the draft would need for the others.

## Calibrating to a chosen venue

1. Read the venue's current call for papers and author instructions: page limit, template, paper categories (regular, short, position, work-in-progress), review mode (single- or double-blind), and supplement rules.
2. Find strong papers from the venue's most recent edition (roughly the last year; conventions in this field shift quickly): best paper awards and finalists, orals or highlighted papers, and papers close to the project's topic. Five to ten are enough. Prefer the user's own suggestions and papers already in the project's Zotero collection.
   - Paper lists: the program page, IEEE Xplore's proceedings for that edition, or DBLP. Programs published as spreadsheets or PDFs can usually be exported or downloaded as CSV or text.
   - Awards are often announced late or only in society news. When none can be found, use the previous edition's awards, invited or special-session papers, and topic-close papers, and say so in the note.
   - Full texts of IEEE conference papers are often paywalled. Look for author versions on arXiv, institutional repositories, Zenodo, or the authors' pages. Papers checked only by title and abstract count for topic and framing, and are marked as such.
   - When the venue's own set stays thin, add a strong paper from a closely related venue of the same year.
3. Read them for conventions, not content:
   - Paper type and how the contribution is framed (new capability, method, architecture, case study, standard extension).
   - Section structure and naming, and how long each part is.
   - How motivation is grounded (industrial use case, benchmark gap, robot task).
   - What evidence counts: real hardware, simulation, prototype, case study, user study, formal analysis; number of trials; statistics.
   - Figure types and density, and how formal the language is.
   - Typical length and style of related work and references.
4. Record a short conventions note in `research/LANDSCAPE.md` under a section for the target venue: the venue and year, the papers read with links, the conventions above, figures and plots worth studying with what each teaches, and how the current draft differs. Record the target venue in `research/CONTEXT.md` if it is not there yet.
5. Apply the conventions where they serve the paper, and report the gaps the draft cannot close with writing alone, such as missing validation.
