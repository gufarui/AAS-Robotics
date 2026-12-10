---
name: paper-plot
description: Create, refine, or review publication-quality plots of experimental data for a paper: result comparisons, ablations, learning and scaling curves, performance-versus-cost trade-offs, distributions, trajectories, and multi-panel result figures. Use when results need to become a figure, or an existing plot needs to look and read like those in top robotics and ML papers.
---

# Paper plots

A plot in a paper makes one claim visible and lets the reader check it. Honest encoding and a clear message come first; styling serves them.

## 1. Decide the claim and the data

- State in one sentence what the plot should show, and which claim of the paper it supports. One plot, one message; split plots that try to say two things.
- Use only measured data from the project's results or the user's files, read by a script. Never invent, smooth away, or fill in values; label synthetic data for testing as synthetic. Check units, sample counts, seeds, and what each column means before plotting.
- Know what the uncertainty is: standard deviation, standard error, a confidence interval, or min–max over seeds, and over how many trials. Show it, and say in the caption which one it is and the sample size. For success rates over few real-robot trials, show the trial count or a binomial interval rather than a bare percentage.

## 2. Choose the form from the question

Read [plot forms](references/forms.md) for which chart fits which question and the details that make it read well. Study recent strong examples in [exemplars](references/exemplars.md) when the form or styling is open.

## 3. Write a reproducible script

Keep the user's plotting stack; default to Python with Matplotlib. One script per figure that reads raw results, computes what is plotted, and writes the figure, with paths, size, and seed as parameters. Put scripts and outputs where the manuscript keeps figures, and never overwrite an accepted figure unless asked.

- Size the figure to its final width in the venue template (single or double column) and design at that size: fonts about 7 to 9 pt in IEEE two-column papers, matching the paper's font where possible; lines and markers readable when printed.
- Use the same colors, names, and markers for each method or concept as the paper's other figures and diagrams. Give the paper's method one distinctive accent color and keep baselines in quieter colors. Use colorblind-safe palettes and redundant markers or line styles.
- Label directly on lines or bars where possible instead of a distant legend. Axes carry names and units; metric direction (higher or lower is better) is clear.
- Remove what carries no data: heavy grids, boxes, background color, 3D effects. Bars start at zero; log scales are labeled as such.
- Export vector PDF with embedded fonts (in Matplotlib, `pdf.fonttype` 42); rasterize only very dense layers such as large scatter clouds.

## 4. Render, look, fix, look again

Open the exported file at its printed size and check: is the message visible at a glance, is any text clipped or overlapping, do panels align and share axes where they should, are error bars and markers legible, does the accent draw the eye to the right place? Fix and re-export until it reads well. Report what was checked visually and what was not. Deliver the script, the exported figure, and a draft caption whose bold first sentence states the takeaway, followed by how to read it and the conditions (trials, seeds, uncertainty measure).
