# Design principles

## Hierarchy and layout

- One focal point: the paper's own idea is the most salient element; context and standard components are visually quieter (lighter fill, thinner lines, gray).
- Flow follows reading direction, usually left to right, with one main axis. Branches, loops, and feedback use reserved lanes off the main axis.
- Align to a grid: same-kind elements share size, spacing, and baseline. Parallel structures (two branches, train versus inference, several stages) are drawn as isomorphic rows or columns with elements in matching positions.
- Group by meaning with light background zones or thin brackets rather than heavy boxes inside boxes.
- Leave breathing room between groups. Fix lopsided empty space by adjusting layout or canvas, not by adding decoration.
- Shape carries meaning: tokens as small colored cells, feature maps as stacked planes or grids, models as blocks, data as cylinders or image thumbnails, the robot or environment as a photo or render. Do not give every concept the same rounded card.
- Panels: label (a), (b), (c) inside the figure, close to the panel, and group related panels visually.

## Color

- Start from black, white, and grays; add color only where it encodes something. One color per role (for example, one hue for the paper's module, one for frozen components, one for data), the same role in the same color across all figures of the paper.
- Light, low-saturation fills for zones and blocks; dark strokes and text for legibility; one accent color for the key difference or the paper's contribution.
- Use colorblind-safe combinations and check that the figure still reads in grayscale.

## Typography and labels

- One sans-serif family matching or complementing the paper; math in the paper's math font. Two or three sizes at most: panel or stage titles, labels, small annotations.
- At print size, label text is not smaller than the caption text, roughly 7 to 9 pt for IEEE two-column papers. When space runs out, change the layout before shrinking text.
- Short, exact labels using the paper's terms and symbols. No sentences inside the figure; explanations go in the caption.

## Arrows and lines

- Every arrow has a clear source and target and attaches to the element's edge or port, with consistent gaps to the arrowhead.
- Prefer straight lines and few orthogonal bends. Keep parallel lines evenly spaced. Avoid crossings; where unavoidable, make them visibly not connections.
- Encode line types consistently: solid for the main data flow, dashed for optional, training-only, or feedback paths, lighter or thinner for secondary flows. Same arrowhead size everywhere.
- Lines never pass through text; move the label or route the line.

## Teaser figures

- Readable in five seconds by someone who has not read the paper. Current award papers mostly show what the method makes possible rather than its architecture: the robot doing the hardest task, the outputs the method produces, a results map across tasks, or real robot, simulation, and measured traces side by side. A concept graphic contrasting prior computation with the paper's also works when the idea is the contribution.
- Real photos: consistent viewpoint, lighting, and crop; remove clutter; use thin, sparing overlays and callouts.

## Cyber-physical and information-model figures

Only when the paper is about such a system, for example a digital twin, an industrial architecture, or a standardized information model: keep a clear layer or containment structure, place the physical and virtual sides in separate regions, draw interfaces as explicit ports, and use the notation readers of that venue expect (such as UML or the standard's own metamodel). Engineering venues often use state or sequence diagrams, structure diagrams of the information model, annotated tool screenshots, and comparison tables in place of a teaser; take their style from the venue papers found during calibration.

## Export

- Vector PDF or SVG for the paper; embed or outline fonts; check that no element was rasterized unintentionally. Photos inside the figure at sufficient resolution for print (about 300 dpi at the printed size) and compressed sensibly to respect submission size limits.
- Check the exported file, not only the editor view: blank areas, clipping, missing glyphs, wrong fonts.
