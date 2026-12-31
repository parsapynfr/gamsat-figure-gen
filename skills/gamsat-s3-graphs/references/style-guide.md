# GAMSAT Section 3 style guide

Read this only to write a unit the script can't make. Rules marked ✔ are checked by `make_unit.py`.

## Adding a type
1. Copy the `scripts` folder to `$WORK` and add `gen_<type>(rng, out, style)` to one of the `s3_*.py` files, following an
   existing one.
2. Build the data from a model, with realistic noise for measurements, then draw it with `setup`, `new_fig`, `series`,
   `markers`, `axis_titles` and `save` from `gamsat_style`.
3. Write the questions in `s3_exam.py`: a function that returns a pool, added to `EXAM`. `Ask` gives every numeric key a
   `recompute` expression over `data`. `numeric_q` puts the key in a random place among the four numbers, so list believable mistakes both below and above it,
   three on each side where possible.
4. Add the type to `WEIGHTS` in `make_unit.py`, then generate as usual.

## Difficulty: exam level
The model is the published ACER papers. Everything needed is given or is first-year science, formulas included; the work lies in
**deciding what to do**. In a unit, let one question be a way in, most need two steps, and about a third need three or more.
Fewer than a third have a number as the answer. Aim for these patterns, and use at least three in a unit:
1. a rule, code or definition from the text applied to a case that it doesn't show, with an exception
2. rival explanations: which ones do the data rule out, and which measurement would decide?
3. one condition changes: what else changes, and what stays the same?
4. backwards, from the result to the cause: the fault, the parents, the structure
5. two sources joined: a figure with a table, two panels, or a figure with the text
6. ratios with no absolute values: what cancels?
7. what must, could or can't be true; statements I–III in combination
8. a balance: what goes in, comes out and is left

Give the stimulus one complication that at least two questions use (a second treatment, a fault, a rule with an exception), and
no sentence that nothing uses. Each wrong option comes from one named slip, such as stopping a step early or ignoring a condition.
In code, exam questions live in `s3_exam.py` and `s3_exam_bio.py`: a function per type that sets `u.more` (text after the
formulas) and returns a pool of five or so questions. `make_unit.py` picks four. A question that a generator puts in `u.questions` is an easier one, and at most one is used as the way in.

## Two looks
**Default to the computer-based (CBT) look**: the live exam is on screen. Use print only when asked.

| | CBT (default) | Print |
|---|---|---|
| Font | sans-serif | serif |
| Series colours | black, #4d4d4d, #808080, #b3b3b3 | black only |
| Grid | light grey dashed, or none | none, or thin graph-paper grid when precise reading is the point |
| Legend | boxed, inside the axes | no box; direct labels are fine when unambiguous |

## 1 Figure geometry
- Single graph: 3.6 × 2.6 in at 300 dpi, width/height 1.3–1.5. ✔ Never outside 0.8–2.9.
- Two side-by-side panels: 7.2 × 2.8 in, labelled (a) (b) above each panel, shared y label allowed.
- Stacked panels sharing an x axis (physiology traces): 3.6 × 1.4 in per panel.
- White background, no frame around the whole figure, no drop shadows, no 3-D effects.

## 2 Lines, markers, text
- Axis spines: 0.6 pt black, left and bottom only (CBT) or full box (print, allowed). Ticks point outward, 3 pt long.
- Data lines 1.0–1.4 pt. Reference/construction lines 0.6 pt dashed.
- Font sizes: tick labels 8.5–9 pt, axis titles 9–9.5 pt, series labels 8.5 pt, caption 10 pt bold. ✔ Nothing below 7 pt.
- ✔ Greyscale only: every pixel must be neutral grey (R = G = B).
- Separate series in this order (both eras; never rely on grey level alone):
  1. solid black ─ ● filled circle
  2. dashed (6,3) dark grey ─ ○ open circle
  3. dotted (1,2) black ─ ■ filled square
  4. dash-dot (6,2,1,2) mid grey ─ □ open square
  5. solid light grey ─ ▲ filled triangle
- Maximum five series in one panel; ACER mostly uses 2–4.
- Markers only where measurements exist (experimental data); smooth model curves have no markers.
- Error bars: thin (0.6 pt) with 2 pt caps; state in the caption or text what they show (SD, SE, range).

## 3 Axes
- ✔ Every axis has a title in the form **`quantity (unit)`**: lower-case quantity unless it starts with a symbol or proper noun; unit in round brackets; negative exponents, not slashes: `nitrate uptake (µmol h⁻¹ g⁻¹)`, `serum urea concentration (mmol L⁻¹)`, `Pressure (kPa)`. Dimensionless quantities: `relative absorbance` or `% saturation of haemoglobin`.
- Use realistic, slightly awkward units (mmol L⁻¹, µmol min⁻¹ mg⁻¹, kPa and mm Hg, nmol g⁻¹ min⁻¹).
- 4–7 major ticks per linear axis at 1, 2, 2.5 or 5 × 10ⁿ steps. Minor ticks on a linear axis only when a question needs a closer reading (`marks`).
- Log axes: decades labelled 10⁰, 10¹ … or 0.1, 1, 10, 100; minor ticks at 2–9 shown; title says nothing about "log" (the reader must notice) unless the question is easy.
- Secondary (right) y axis: same font, its own title, and each series must say which axis it uses (label "(right axis)" or matching dash style in the legend).
- Origins: start at 0 unless the data sit far from zero; a broken/offset axis is allowed when ACER would (e.g. temperature 33–42 °C).

- **Readable:** if a value that a question needs is misread by a fifth of the space between two marks, the key must still be the nearest option. Space the
  options with `gap` or `space` in `numeric_q`, or add marks. The legend covers no data ✔.

## 4 Captions and stimulus text
- Caption `Figure 1` (bold) centred below each figure; tables get `Table 1` (bold) centred above. Number figures and tables separately and in order of appearance.
- S3 captions carry no title sentence; the description lives in the stimulus text above ("Figure 1 shows the uptake of … at three temperatures.").
- Stimulus text: 60–220 words, plain scientific prose, third person, past tense for experiments. It introduces the context, defines every symbol and gives any formula needed **in the text, one per line, centred**, e.g.

        pKa = –log₁₀ Ka            v = Vmax[S] / (Km + [S])

  Formulas that a candidate would not be expected to know are always given; well-known ones (v = d/t, F = ma, PV = nRT, pH = –log[H⁺]) may be given or not (give them in about half of units).
- Unit header above the stimulus: `Questions 12 – 15` (print) or `There are 3 questions in this unit.` (CBT).

## 5 Tables
- `Table 1` bold above; optional title on the same line in normal weight.
- Rules: top rule, rule under the header row, bottom rule (print); or light full grid (CBT). No shading except an optional light grey header row (#e6e6e6).
- Header row bold; units in brackets in the header (`[X] (mol L⁻¹)`), never repeated in cells.
- Numbers right- or decimal-aligned, consistent significant figures within a column, scientific notation as `3.2 × 10⁻⁵`.
- Footnotes below the table in 8 pt, marked `*`, `†`, or `NA = not available`.
- Typical size 3–8 rows × 3–6 columns; dense ACER tables reach 15 rows.

## 6 Questions
- **Questions per unit:** 2–5; default 3 (CBT units in the sample: 2, 3, 4, 5; print units 2–7).
- **Stems** (use these forms):
  - `Of the following, the best estimate of … is` / `… is closest to`
  - `According to Figure 1, …`
  - `Which one of the following is most strongly suggested by Figure 2?`
  - `Which statement does the information **not** support?` (negatives in bold)
  - `If … were doubled, … would` (proportional reasoning)
  - `The graph that best represents … is` (graph options)
  - `According to hypothesis I, …` / `Using the rule given, …` (apply a model from the stimulus)
- **Options:** exactly four, A–D. Draw the key's letter at random before writing the options, also in ascending lists: no letter may be a better guess than another. Numerical options in ascending order, same units, same significant figures, spaced so that an estimate decides (adjacent options differ by ≥ 25 % or by a clear factor). Verbal options parallel in grammar and similar in length ✔: the key must not stand out as the longest, but don't always make it a short one either. Graph options drawn as four small panels with identical axes.
- **Default question-type mix** (from 146 classified stems):

  | Reasoning skill | share | default per 10 questions |
  |---|---|---|
  | inference / evaluate explanation or hypothesis | 25 % | 2–3 |
  | calculate with given formula / proportional reasoning / rearrange | 20 % | 2 |
  | apply a rule, model or notation defined in the stimulus | 17 % | 2 |
  | read off value from figure or table | 7 % | 1 |
  | interpolate / extrapolate / estimate from graph | 6 % | 1 (shared with read-off) |
  | compare series / identify trend or relationship | 6 % | 1 |
  | gradient or area under graph | 5 % | ½ |
  | units, dimensions, log scales | 2 % | ½ |
  | match data to a graph shape | 1 % | occasional |
  | content knowledge applied in a novel context | 11 % | 1 |

- **Distractor patterns** (each wrong option should come from one named error):
  - wrong series / wrong panel / wrong axis (right axis read on left scale)
  - scale slip: factor of 10 or one log decade; reading a minor gridline as a major step
  - unit slip: mL vs L, min vs s, mm Hg vs kPa, g vs mg
  - reading at the wrong x value (adjacent gridline, or the value on the other curve)
  - value instead of gradient (or gradient instead of value); area vs height
  - inverted proportion (×2 instead of ÷2), squaring forgotten, sign error
  - true-in-general but not supported by these data; over-generalising one point; confusing correlation and cause
  - right trend, wrong magnitude; right magnitude, wrong direction
- **Answer key and working**: computed from the same data model that drew the figure (never typed by hand). Worked solutions show full working *and* a fast estimation shortcut (round to one significant figure, use gridlines, eliminate by sign/order of magnitude).

- **Skill tags** (use exactly these): read-off, interpolate/extrapolate, gradient/area, rearrange formula, unit conversion,
  log scale, trend/compare, match graph, apply rule, inference/assumption, knowledge in context.

## 7 Content balance
- Topic share for Section 3: biology 40 %, chemistry 40 %, physics 20 %. Default to that mix across a set.
- Contexts should be unfamiliar (an animal, a material, a clinical test, an industrial process) with the science underneath at first-year level.
