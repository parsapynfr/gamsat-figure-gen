# Hand-written SVG fallback (no code execution, or RDKit unavailable)

Use only when `scripts/make_unit.py` cannot run. The look must still follow `style-guide.md`. State the model in the answers.
Work out the data and the key **before** drawing: write the model (e.g. C = 40 e^(–0.35t)), tabulate the
points you will plot, and keep that table for the answers.

## Coordinate mapping
Plot area: x from 60 to 340 px, y from 20 to 220 px, in a 360 × 280 viewBox (caption below at y = 268).
For data value (X, Y) with axis ranges [x0, x1], [y0, y1]:

    px = 60 + (X – x0) / (x1 – x0) × 280
    py = 220 – (Y – y0) / (y1 – y0) × 200

Compute every point explicitly; for curves use 15–30 points in a `polyline`.

## Graph template (CBT look)
```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 360 280" font-family="Arial, Helvetica, sans-serif" font-size="9">
  <rect width="360" height="280" fill="white"/>
  <g stroke="#d0d0d0" stroke-width="0.5" stroke-dasharray="3 3">
    <line x1="116" y1="20" x2="116" y2="220"/>
    <line x1="60" y1="170" x2="340" y2="170"/>
  </g>
  <g stroke="black" stroke-width="0.8"><line x1="60" y1="220" x2="340" y2="220"/><line x1="60" y1="20" x2="60" y2="220"/></g>
  <g stroke="black" stroke-width="0.8"><line x1="116" y1="220" x2="116" y2="224"/><line x1="56" y1="170" x2="60" y2="170"/></g>
  <text x="116" y="235" text-anchor="middle">2</text>
  <text x="52" y="173" text-anchor="end">10</text>
  <text x="200" y="252" text-anchor="middle" font-size="9.5">time after injection (h)</text>
  <text transform="translate(18,120) rotate(-90)" text-anchor="middle" font-size="9.5">concentration (µg mL⁻¹)</text>
  <polyline fill="none" stroke="black" stroke-width="1.4" points="60,30 88,62 116,90 …"/>
  <polyline fill="none" stroke="#4d4d4d" stroke-width="1.4" stroke-dasharray="6 3" points="…"/>
  <circle cx="88" cy="62" r="2.6" fill="black"/>
  <circle cx="88" cy="80" r="2.6" fill="white" stroke="black" stroke-width="0.9"/>
  <g transform="translate(250,28)"><rect width="84" height="30" fill="white" stroke="black" stroke-width="0.6"/>
    <line x1="6" y1="10" x2="24" y2="10" stroke="black" stroke-width="1.4"/><text x="28" y="13">15 °C</text>
    <line x1="6" y1="22" x2="24" y2="22" stroke="#4d4d4d" stroke-width="1.4" stroke-dasharray="6 3"/><text x="28" y="25">25 °C</text></g>
  <text x="180" y="270" text-anchor="middle" font-size="10" font-weight="bold">Figure 1</text>
</svg>
```
- Repeat the grid line, tick and tick label for each major tick. Measured points: filled circles for series 1, open for series 2.
- Dotted series: `stroke-dasharray="1 2"`; dash-dot: `stroke-dasharray="6 2 1 2"`.
- Log axis: place decade ticks evenly (log10 of the value is what you map), label them 10⁰, 10¹ …
- Bars: `rect` with `fill="black"` or `fill="white" stroke="black"`; error bars as a line with 4 px caps.

## Tables
Write tables in Markdown (or HTML) in the answer text, not as SVG: `**Table 1**` above, units in the header row.

## Diagrams
- **Resistor:** zig-zag `polyline` 30 px long, 6 px amplitude. **Cell:** long thin line (24 px) + short thick
  line (12 px, stroke-width 3), 6 px apart. **Lamp:** circle r 8 with an X. **Switch:** short line at 30° with
  an open circle at the pivot.
- **Force arrows:** `line` + `marker-end` arrowhead (define `<marker>` with a filled triangle), label beside the
  head (`mg`, `N`, `F`), angles marked with a small arc `path`.
- **Lens:** thin vertical ellipse; principal axis a 0.6 px line; focal points as short ticks labelled F.
- **Skeletal structures:** bond length 20 px, 120° angles. Benzene centred at (cx, cy): vertices at
  (cx ± 17.3, cy ± 10) and (cx, cy ± 20); alternate inner double-bond lines 3 px inside. Label heteroatoms
  (O, N, OH) with a white background rectangle under the text so the bond does not run through it.
- **Pedigree:** squares 14 px (males), circles r 7 (females), filled black = affected, roman numerals for
  generations at the left, individual numbers below symbols.
- **Flow/feedback:** rectangles with centred labels; solid arrows for stimulation (+), dashed for inhibition (–).

## Checks for SVG output
Axis titles with units, nothing overlapping or cut off, greyscale only,
"Figure n" below, and the key's value readable at the drawn scale.
