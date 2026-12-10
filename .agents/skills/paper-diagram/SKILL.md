---
name: paper-diagram
description: Design, draw, and refine publication-quality paper figures as editable vector sources: teaser figures (Fig. 1), method and architecture overviews, system and pipeline diagrams, conceptual schematics, and composite figures that combine robot photos or renders with diagram elements. Use when a figure should look like those in top robotics and ML papers. For plots of experimental data, use `paper-plot`.
---

# Paper diagrams

A strong paper figure makes one idea obvious at a glance and still holds up when read closely. Quality comes from content decisions first (what to show, what to leave out) and from disciplined layout second. Decoration does not help.

## 1. Decide what the figure must say

- Read the relevant parts of the manuscript and project records first, using the latest version. Write down in one sentence what the reader should understand after looking at the figure, and who looks at it: a skimming reviewer (teaser) or a reader following the method (overview).
- Choose the figure type that serves that sentence: teaser (the capability or result, why prior approaches fail, or a simple cartoon of the idea), method overview (inputs, key transformation, outputs, and where the paper's idea sits), system or hardware figure (photos with callouts), architecture detail, or a train-versus-inference or before-versus-after comparison.
- Keep every module, arrow, number, and label true to the paper. Do not invent components or results for visual balance. Ask when a structural fact is unclear.
- Simplify: merge generic steps, show repetition with stacks or arrays, and move routine details to the caption or text. For each element ask whether removing it hurts understanding of the core idea.

## 2. Study real references

Before drawing, look at the actual figures of two or three strong papers whose figure structure matches this one: one main reference for the overall composition and optionally one for a specific detail. See [exemplars](references/exemplars.md), and prefer figures the user names or has collected. Open the figure images themselves at readable size, not only titles or captions; the exemplars file says how. Name what you borrow: aspect ratio, visual weight, grouping, spacing, type hierarchy, color roles, arrow style. Borrow design relations, never another paper's content.

## 3. Draw in an editable vector format

Use the user's preferred tool and format; otherwise pick one primary source: draw.io XML, SVG built from shapes and text, TikZ when the manuscript is LaTeX and the figure is geometric, or native PowerPoint shapes. Photos and renders may be raster inside the figure; structure and text stay vector. Image generation may help explore a single visual element but never decides the scientific structure. Read [design principles](references/design.md) for layout, color, type, and arrows.

Fix the target size first: single column or full width in the venue template, and its aspect ratio. Design at that size so text and lines read at print scale.

## 4. Render, look, fix, look again

A first export is a draft. Open the rendered image and check it as a reader would:

1. Whole figure at the target print width next to the main reference: is the main idea the most salient thing, is the visual weight balanced, are there crowded areas or empty holes?
2. Every connector from start to end: correct source and target, consistent arrowheads and gaps, no line through text or unrelated shapes, no ambiguous crossings.
3. Zoom into dense areas: font sizes, line weights, alignment, clipping, math rendering. Measure label sizes at print scale rather than guessing.
4. When the manuscript compiles, look at the figure on its page in the full PDF: where it lands relative to its first mention, its size against the column, and whether it reads next to the surrounding text.

Fix the editable source, re-export, and look again until no issue remains that affects meaning, reading, or layout. A passing script is not a visual check; if the figure cannot be rendered or viewed, say which checks remain undone.

Deliver the editable source, a PDF or SVG for the paper, a PNG preview, and a draft caption whose bold first sentence states the takeaway. Put figure files in the manuscript's figure directory, and replace an accepted figure only when asked. Keep the palette, fonts, and symbol for each concept consistent with the paper's other figures, including data plots.
