# Plot forms

| Question | Form | Make it read well |
| --- | --- | --- |
| Which method is better, per task or setting? | Grouped bars or dot plot with error bars; a table when exact numbers matter more than the pattern | Order tasks meaningfully; keep method order and colors fixed across panels; mark the paper's method with the accent. |
| What does each component contribute? | Ablation bars or a dot plot relative to the full method | Show the full method as a reference line; sort by effect size. |
| How does performance change with training, data, context, or model size? | Line plot with shaded uncertainty; log axis for scale | Label lines at their ends; mark the regime the paper claims; use the same y-range across comparable panels. |
| Is the method better for its cost? | Scatter or frontier: performance against wall-clock, GPU-hours, latency, or hardware cost | Put the better corner where the eye goes; annotate the paper's point and the speedup or saving. |
| How are outcomes distributed, not only averaged? | Box, violin, or strip plot; histograms per condition | Show individual trials when there are few of them. |
| Does a prediction match reality? | Predicted-versus-measured scatter or time series with the measurement overlaid; reliability plot against the diagonal | Show the identity line and the error metric. |
| Where does the robot go, or what does it cover? | Trajectories over the scene layout; 2D density of visited states | Same viewpoint and scale across methods; mark start, goal, and failures. |
| Many tasks and methods at once | Heatmap or a results map grouped by task property, with a takeaway per group | Use a perceptually uniform colormap; annotate cells when values matter. |

## Multi-panel figures

- Panels that will be compared share axes, scales, and size; align them on a grid and label them (a), (b), (c) inside the figure.
- One legend for the whole figure, or direct labels; never a different color mapping per panel.
- Combine qualitative frames (robot rollouts, renders) with quantitative panels when the claim needs both, keeping each panel's role clear.

## Common mistakes

- Default styles and colors, legends covering data, tiny fonts after scaling to column width.
- Truncated bar axes, unlabeled log scales, dual y-axes that imply a relation.
- Error bars without saying what they are, or means without any spread.
- Rainbow colormaps for ordered values; red–green as the only distinction.
- Plotting every logged metric instead of the one that tests the claim.
