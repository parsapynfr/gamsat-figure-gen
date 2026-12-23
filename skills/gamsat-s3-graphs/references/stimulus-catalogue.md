# Section 3 stimulus catalogue

What each type tests and what makes a good one. Shares are of 150 Section 3 stimuli reviewed for this skill;
`make_unit.py --list` shows the default weights, which follow those shares, with at least 2 % for every type.

| code | type | share % | generator |
|---|---|---|---|
| TB | data table (often with formula or definitions in the text) | 17.3 | `table_kinetics` |
| CS | chemical structures / reaction scheme | 10.0 | `structures` |
| FL | flow / pathway / feedback / process diagram | 9.3 | `flow_feedback` |
| AN | anatomical or cell diagram (labelled) | 8.0 | folded into `flow_feedback` (compartment schematic) |
| LM | multi-series line graph | 8.0 | `multiseries_line` |
| LS | single-series line graph / curve with data points | 6.7 | `decay_points` |
| FB | free-body / mechanics / field diagram | 6.0 | `free_body` |
| SP | spectrum / trace / chromatogram / waveform | 5.3 | `spectrum` |
| OP | graphs or diagrams as answer options | 4.7 | `graph_options` |
| AP | apparatus / method diagram | 4.7 | folded into `free_body`/`circuit` |
| CM | composite / multi-panel / nomogram | 4.0 | `two_panel` |
| BA | bar chart / histogram (± error bars) | 3.3 | `bar_errors` |
| LG | semi-log or log-log graph | 2.7 | `semilog_growth`, `loglog_allometry` |
| NO | notation or rule system defined in the stimulus | 2.7 | `rule_system` |
| CI | circuit diagram | 2.0 | `circuit` |
| RO | ray / optics / wave diagram | 1.3 | `ray_optics` |
| DY | dual-axis graph | 1.3 | `dual_axis` |
| PD | phase diagram (P–T, ternary, heating curve) | 0.7 | `phase_diagram` |
| PE | pedigree | 0.7 | `pedigree` |
| EP | energy profile | 0.7 | `energy_profile` |
| DR | dose–response curve (log dose) | 0.7 | `dose_response` |
| SC | scatter with trend line | 0 | `scatter_trend` |
| TI | titration / pH curve | 0 | `titration` |
| EK | Michaelis–Menten / Lineweaver–Burk | 0 | `lineweaver_burk` |
| PU | Punnett square / cross table | 0 | `punnett` |

Most units pair a short text with one or two stimuli and have 2–5 questions.

## Per-type notes

**TB data table** — 3–8 rows, units in headers, one awkward unit, at least one column that must be *combined*
with another (ratio, difference, product) to answer. Often paired with a defining formula in the text. Tests: read-off,
calculation with given formula, proportional reasoning, comparing rows, inferring a rule from the pattern
(e.g. initial-rate tables → order of reaction).

**CS chemical structures** — skeletal formulas, consistent bond lengths, heteroatoms labelled, stereo wedges where
asked. Pair them with a *defined* rule (naming cipher, counting stereocentres, H-bond donors) rather than for recall.
Tests: apply rule, count/compare features, predict product from a given reaction pattern.

**FL / AN flow, pathway, compartment diagram** — 5–10 labelled boxes or compartments, arrows with + / – signs for
stimulation/inhibition, a legend for arrow styles. Tests: trace consequences through the network ("shortest route"),
predict the effect of blocking a step, identify negative feedback.
Versions: hormone axis with two negative loops, signalling cascade (inhibitor of an inhibitor), positive feedback with a
brake, food web (trophic cascade, competition, energy transfer), branched enzyme pathway with end-product inhibition.

**LM multi-series line graph** — 2–4 series from one model with one varied parameter (temperature, pH, species),
realistic noise if measured, series labelled directly or in a boxed legend, curves that cross or converge so the reader
must compare carefully. Tests: read-off at a given x, compare series, identify trend, interpolate, infer mechanism.

**LS single series / curve with points** — measured points (markers) with a fitted model curve, or a line with a
threshold or kink. Tests: read-off, gradient, half-life / time to reach a value, extrapolation.

**FB free-body / mechanics** — one body, 3–4 forces as arrows with labels and angles, dimensions in metres.
Tests: resolve forces, moments, energy conservation, proportional reasoning (what happens if mass doubles).

**SP spectra / traces** — absorbance vs wavelength with 1–3 bands, or a physiological trace with marked events.
Tests: identify λmax, compare spectra, Beer–Lambert reasoning (A = εcl given), read time intervals.

**OP graph options** — four small panels with identical axes; one correct shape, three plausible mis-shapes
(linear vs exponential, wrong intercept, wrong direction, wrong curvature).

**CM composite / two-panel** — (a) and (b) panels sharing a context; the question needs both panels.

**BA bar chart** — grouped bars, grey fills or hatching, error bars with stated meaning, n per group in the caption or
text. Tests: compare groups, judge whether a difference exceeds the error, evaluate a claim.

**LG semi-log / log-log** — log axis with labelled decades; data that are straight on the log scale (exponential growth,
power law). Tests: read values across decades, doubling time, exponent from slope, spot the log scale.

**NO rule / notation system** — a novel notation, code or rule set defined by worked examples in the stimulus. Tests: apply the rule forwards and backwards, find the case the rule does not cover.
Versions: branched-alkane code, DNA restriction maps (linear and circular), electron shells with changed quantum rules,
fatty-acid code (hydrogens, ω number, iodine added, chain lengthening).

**CI circuit** — cells, resistors, lamps, switches, meters drawn with standard symbols; values in Ω, V, A.
Tests: series/parallel combination, current division, what changes when a switch closes.

**RO ray optics** — thin lens or mirror with principal axis, focal points F, object arrow, three principal rays,
image position computed from 1/f = 1/u + 1/v (given). Tests: image position/size, real/virtual, effect of moving the object.

**DY dual-axis** — two quantities against one x; every series names its axis. Tests: read the correct axis, relate
the two quantities at one x.

**PD phase diagram** — P–T diagram with solid/liquid/gas regions, triple and critical points labelled with values.
Tests: phase at given conditions, effect of pressure change, sublimation vs melting.
Versions: P–T diagram, heating curve (latent heat, specific heat), two-component melting diagram (first solid,
composition of the liquid, lever rule).

**PE pedigree** — 3 generations, squares/circles, shading for affected, roman numerals for generations, numbers for
individuals. Tests: mode of inheritance, probability for a named individual, carrier status.
Versions: autosomal, X-linked (each recessive or dominant), Y-linked, mitochondrial. The family is simulated until it
rules out the wrong options.

**EP energy profile** — energy vs reaction coordinate with reactant, transition state(s), intermediate, product levels
and values. Tests: Ea forward/reverse, ΔH sign, rate-determining step, catalyst effect.

**DR dose–response** — response (% of max) vs log dose for 2–3 agents (agonist, partial agonist, agonist + antagonist).
Tests: EC50 read-off on a log axis, potency vs efficacy, shift by competitive antagonist.

**SC scatter + trend line** — 15–40 noisy points from a linear model, fitted line, optional r. Tests: predict from the
line, slope meaning, outlier, correlation vs causation.

**TI titration curve** — pH vs volume of titrant computed from Henderson–Hasselbalch and charge balance, equivalence
and half-equivalence points readable. Tests: pKa at half-equivalence, concentration from equivalence volume,
indicator choice.

**EK Michaelis–Menten / Lineweaver–Burk** — measured v at several [S] (with noise) and the double-reciprocal plot with
and without inhibitor. Tests: Vmax and Km from intercepts, inhibitor type from intercept changes.

**PU Punnett square** — 2×2 or 4×4 grid with gametes on the margins. Tests: ratios, probability, linked vs independent.
Versions: complete and incomplete dominance, multiple alleles (codominance), X-linked, lethal allele, sex-influenced,
imprinting, incomplete penetrance, independent assortment, linkage, recessive and dominant epistasis, complementary genes,
duplicate genes, polygenic.
