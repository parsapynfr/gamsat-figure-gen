"""Graph-type Section 3 generators. Each gen_*(rng, out, style) builds data from a model, draws it in ACER style,
and writes questions whose keys are computed from the same data (with a `recompute` expression for selfcheck)."""
import math, os
import numpy as np
from gamsat_style import setup, new_fig, axis_titles, series, markers, save, round_sig
from unit import Unit, numeric_q, text_q, sci


def _np(rng):
    return np.random.default_rng(rng.randrange(1 << 30))


def gen_multiseries_line(rng, out, style):
    setup(style)
    animal = rng.choice(["an intertidal crab", "a deep-water lobster", "a freshwater crayfish", "a burrowing shrimp"])
    temps = [5, 15, 25]
    p50 = [round(rng.uniform(5, 8), 1)]
    p50 += [round(p50[0] * 1.45, 1), round(p50[0] * 2.1, 1)]
    n = round(rng.uniform(2.4, 3.2), 1)
    P = np.linspace(0, 40, 161)
    sat = {t: (100 * P ** n / (p ** n + P ** n)).tolist() for t, p in zip(temps, p50)}
    fig, ax = new_fig()
    for i, t in enumerate(temps):
        ax.plot(P, sat[t], **series(i), label=f"{t} °C")
    ax.set_xlim(0, 40); ax.set_ylim(0, 100)
    axis_titles(ax, "partial pressure of oxygen (kPa)", "haemocyanin saturation (%)")
    ax.legend(loc="lower right")
    drops = lambda hi, lo: [100 * hi ** n / (p ** n + hi ** n) - 100 * lo ** n / (p ** n + lo ** n) for p in p50]
    margin = lambda hl: (lambda d: d[-1] - d[-2])(sorted(drops(*hl)))
    hi, lo = max(((h, l) for h in (10, 12, 14, 16, 18) for l in (2, 4, 6, 8)), key=margin)
    f1 = os.path.join(out, "figure1.png"); iss = save(fig, f1, "Figure 1")
    data = {"hi": hi, "lo": lo, "P": P.tolist(), "sat": {str(k): v for k, v in sat.items()}, "p50": p50, "n": n, "temps": temps}
    u = Unit("multiseries_line", f"Oxygen binding in {animal}", "biology – physiology",
             f"Many crustaceans carry oxygen bound to haemocyanin, a copper-containing protein dissolved in the blood. "
             f"Figure 1 shows the percentage saturation of haemocyanin from {animal} at three temperatures. "
             f"In this animal the partial pressure of oxygen is about {hi} kPa in blood leaving the gills and about {lo} kPa in the tissues.",
             figures=[(f1, "Figure 1")], data=data, render_issues=iss, style=style)
    P1 = rng.choice([8, 10, 12])
    s15 = 100 * P1 ** n / (p50[1] ** n + P1 ** n)
    u.questions.append(numeric_q(f"At 15 °C and an oxygen partial pressure of {P1} kPa, the saturation of haemocyanin is closest to",
        round(s15), [(round(100 * P1 ** n / (p50[0] ** n + P1 ** n)), "read from the 5 °C curve"),
                     (round(100 * P1 ** n / (p50[2] ** n + P1 ** n)), "read from the 25 °C curve"),
                     (round(100 * (P1 + 4) ** n / (p50[1] ** n + (P1 + 4) ** n)), "read at the wrong pressure gridline"),
                     (round(100 * (P1 - 4) ** n / (p50[1] ** n + (P1 - 4) ** n)), "read at the wrong pressure gridline"),
                     (round(100 - s15), "read down from 100 %: the unsaturated fraction")],
        0, "%", skill="read-off", topic="biology – respiratory pigments",
        solution=f"Go up from {P1} kPa to the 15 °C curve (dashed) and across: {s15:.0f} %.",
        shortcut="Find the curve first, then the gridline; the three curves are well separated at this pressure.",
        recompute=f"float(np.interp({P1}, np.array(data['P']), np.array(data['sat']['15'])))"))
    deliver = dict(zip(temps, drops(hi, lo)))
    best = max(deliver, key=deliver.get)
    u.questions.append(text_q(rng, "Between blood leaving the gills and blood in the tissues, the percentage saturation of the haemocyanin falls by the largest amount at",
        f"{best} °C", [(f"{t} °C", f"the saturation difference between {hi} kPa and {lo} kPa is smaller on this curve") for t in temps if t != best]
        + [("all three temperatures equally", "the curves are not parallel, so the differences are not equal")],
        skill="trend/compare", topic="biology – respiratory pigments",
        solution=f"For each curve subtract saturation at {lo} kPa from saturation at {hi} kPa: " + ", ".join(f"{t} °C: {d:.0f} %" for t, d in deliver.items()) + ".",
        shortcut=f"Compare how far each curve climbs between {lo} and {hi} kPa; the steepest climb wins.",
        recompute=f"max([(data['hi']**data['n']/(p**data['n']+data['hi']**data['n'])-data['lo']**data['n']/(p**data['n']+data['lo']**data['n']), t) for t,p in zip(data['temps'], data['p50'])])[1]"))
    u.questions.append(text_q(rng, "Which one of the following is most strongly suggested by Figure 1?",
        "As temperature rises, a higher partial pressure of oxygen is needed to half-saturate the haemocyanin.",
        [("Warmer water contains more dissolved oxygen, so the animal needs less haemocyanin.", "may be true of water, but Figure 1 shows nothing about dissolved oxygen or haemocyanin amount"),
         ("At every partial pressure, saturation is highest at 25 °C.", "reverses the order of the curves"),
         ("Temperature has no effect above 30 kPa because all curves reach 100 %.", "over-generalises: at 30 kPa the curves still differ")],
        skill="inference/assumption", topic="biology – respiratory pigments",
        solution=f"The 50 % saturation point (P50) moves right with temperature: about {p50[0]}, {p50[1]} and {p50[2]} kPa.",
        shortcut="Draw a horizontal line at 50 % and see where each curve crosses it."))
    return u


def gen_decay_points(rng, out, style):
    setup(style); nrng = _np(rng)
    drug = rng.choice(["a new antifungal agent", "an experimental anticonvulsant", "a new antibiotic"])
    C0 = rng.choice([40, 48, 60, 80]); thalf = rng.choice([1.5, 2.0, 2.5, 3.0]); k = math.log(2) / thalf
    t = np.arange(0, 10.5, 1.0); Cm = C0 * np.exp(-k * t) * (1 + nrng.normal(0, 0.04, t.size))
    tt = np.linspace(0, 10, 200)
    fig, ax = new_fig()
    ax.plot(tt, C0 * np.exp(-k * tt), **series(0))
    ax.plot(t, Cm, linestyle="none", **markers(0))
    ax.set_xlim(0, 10); ax.set_ylim(0, max(C0, Cm.max()) * 1.05)
    axis_titles(ax, "time after injection (h)", "concentration (µg mL⁻¹)")
    f1 = os.path.join(out, "figure1.png"); iss = save(fig, f1, "Figure 1")
    data = {"t": t.tolist(), "C_measured": Cm.tolist(), "C0": C0, "k": k, "thalf": thalf}
    u = Unit("decay_points", f"Elimination of {drug}", "chemistry – kinetics",
             f"A single dose of {drug} was injected into a volunteer and the plasma concentration was measured every hour (points in Figure 1). "
             f"The line is the model that best fits the measurements. For a first-order process the concentration C at time t is",
             formulas=["C = C₀ e^(–kt)    and    t½ = 0.693 / k"], figures=[(f1, "Figure 1")], data=data, render_issues=iss, style=style)
    u.questions.append(numeric_q("Of the following, the best estimate of the half-life of the drug is",
        thalf, [(thalf * 2, "read the time for the concentration to fall to one quarter"), (thalf / 2, "halved the half-life"),
                (thalf + 1, "read the time at the next gridline"), (C0 / 20, "confused concentration and time")],
        1, "h", skill="read-off", topic="chemistry – kinetics",
        solution=f"C₀ ≈ {C0} µg mL⁻¹, so find where the line reaches {C0/2:g}: t ≈ {thalf} h.",
        shortcut="Half of the starting value, read across to the line, read down.",
        recompute="data['thalf']"))
    target = C0 / 8
    u.questions.append(numeric_q(f"The time taken for the plasma concentration to fall to {target:g} µg mL⁻¹ is closest to",
        3 * thalf, [(2 * thalf, "counted two half-lives instead of three"), (8 * thalf / 2, "divided 8 by 2 half-lives"), (thalf * 8, "multiplied by the fold-reduction")],
        1, "h", skill="rearrange formula", topic="chemistry – kinetics",
        solution=f"{C0} → {C0/2:g} → {C0/4:g} → {C0/8:g} is three half-lives: 3 × {thalf} = {3*thalf:g} h (or t = ln 8 / k).",
        shortcut="Count halvings: ÷8 = three halvings.",
        recompute="math.log(8)/data['k']"))
    r0 = k * C0
    u.questions.append(numeric_q("The rate at which the concentration falls immediately after injection is closest to",
        round_sig(r0, 2), [(round_sig(r0 / 2, 2), "used the concentration at one half-life"), (round_sig(C0 / thalf, 2), "divided C₀ by t½ (chord, not tangent)"),
                           (round_sig(k, 2), "used k without multiplying by C₀")],
        1, "µg mL⁻¹ h⁻¹", skill="gradient/area", topic="chemistry – kinetics",
        solution=f"Initial rate = kC₀ = (0.693 / {thalf}) × {C0} = {r0:.1f} µg mL⁻¹ h⁻¹ (the slope of the tangent at t = 0).",
        shortcut="Tangent at t = 0 reaches zero at about 1.44 t½; slope ≈ C₀ / (1.44 t½).",
        recompute="data['k']*data['C0']"))
    return u


def gen_scatter_trend(rng, out, style):
    setup(style); nrng = _np(rng)
    a, b = rng.uniform(2.0, 3.0), rng.uniform(0.9, 1.4)
    x = np.sort(nrng.uniform(4, 20, 24)); y = a + b * x + nrng.normal(0, 1.2, x.size)
    slope, icpt = np.polyfit(x, y, 1); r = np.corrcoef(x, y)[0, 1]
    fig, ax = new_fig()
    ax.plot(x, y, linestyle="none", **markers(0))
    xx = np.array([0, 25]); ax.plot(xx, icpt + slope * xx, **series(1))
    ax.set_xlim(0, 25); ax.set_ylim(0, math.ceil((icpt + slope * 25) / 5) * 5)
    axis_titles(ax, "wing loading (N m⁻²)", "take-off speed (m s⁻¹)")
    ax.text(1, ax.get_ylim()[1] * 0.9, f"r = {r:.2f}", fontsize=8.5)
    f1 = os.path.join(out, "figure1.png"); iss = save(fig, f1, "Figure 1")
    data = {"x": x.tolist(), "y": y.tolist(), "slope": slope, "icpt": icpt, "r": r}
    u = Unit("scatter_trend", "Wing loading and take-off speed in birds", "physics – mechanics",
             "Wing loading is the body weight of a bird divided by the area of its wings. Figure 1 shows the minimum take-off "
             "speed measured for 24 bird species plotted against their wing loading, with the straight line of best fit.",
             figures=[(f1, "Figure 1")], data=data, render_issues=iss, style=style)
    x0 = rng.choice([10, 12, 15])
    u.questions.append(numeric_q(f"According to the line of best fit, a species with a wing loading of {x0} N m⁻² would have a take-off speed closest to",
        round(icpt + slope * x0, 1), [(round(icpt + slope * (x0 + 5), 1), "read at the wrong gridline"), (round(slope * x0, 1), "forgot the intercept"),
                                      (round(icpt + slope * x0 / 2, 1), "halved the wing loading")],
        1, "m s⁻¹", skill="interpolate/extrapolate", topic="physics – mechanics",
        solution=f"y = {icpt:.2f} + {slope:.2f} × {x0} = {icpt+slope*x0:.1f} m s⁻¹.",
        shortcut="Read the line, not the nearest point.",
        recompute=f"data['icpt']+data['slope']*{x0}"))
    u.questions.append(numeric_q("The slope of the line of best fit is closest to",
        round(slope, 2), [(round(1 / slope, 2), "inverted rise over run"), (round(slope * 2, 2), "used half the run"), (round(icpt, 2), "gave the intercept")],
        2, "m s⁻¹ per N m⁻²", skill="gradient/area", topic="physics – mechanics",
        solution=f"Between x = 0 and x = 25 the line rises from {icpt:.1f} to {icpt+25*slope:.1f}: slope = {slope:.2f}.",
        shortcut="Use the two ends of the drawn line, which are far apart, to reduce reading error.",
        recompute="data['slope']"))
    u.questions.append(text_q(rng, "Which one of the following conclusions is best supported by Figure 1?",
        "Species with higher wing loading tend to need higher take-off speeds.",
        [("Increasing a bird's wing loading causes it to take off faster.", "correlation across species does not show cause within a bird"),
         ("A species with a wing loading of 40 N m⁻² would take off at about twice the speed of one with 20 N m⁻².", "extrapolates far beyond the data and ignores the intercept"),
         ("Wing loading explains all of the variation in take-off speed.", f"r = {r:.2f}, so scatter remains")],
        skill="inference/assumption", topic="physics – mechanics",
        solution="The positive slope and r close to 1 show an association; the data are comparative, not experimental.",
        shortcut="Eliminate options that claim cause, certainty or values outside the data range."))
    return u


def gen_bar_errors(rng, out, style):
    setup(style); nrng = _np(rng)
    groups = ["control", "low dose", "high dose"]; conds = ["normal diet", "high-salt diet"]
    base = rng.uniform(95, 110)
    means = np.array([[base, base + 22], [base - 6, base + 17], [base - 18, base + 11]]) + nrng.normal(0, 1.5, (3, 2))
    se = np.abs(nrng.normal(3.5, 0.8, (3, 2)))
    fig, ax = new_fig(); w = 0.36; xs = np.arange(3)
    fills = ["black", "white"]
    for j in range(2):
        ax.bar(xs + (j - 0.5) * w, means[:, j], w, yerr=se[:, j], capsize=2, color=fills[j], edgecolor="black", linewidth=0.6,
               error_kw={"elinewidth": 0.6, "capthick": 0.6}, label=conds[j])
    ax.set_xticks(xs); ax.set_xticklabels(groups); ax.set_ylim(0, 160)
    axis_titles(ax, "treatment group (dose)", "systolic pressure (mm Hg)")
    ax.legend(loc="upper left", ncol=2)
    f1 = os.path.join(out, "figure1.png"); iss = save(fig, f1, "Figure 1")
    data = {"means": means.tolist(), "se": se.tolist(), "groups": groups, "conds": conds}
    u = Unit("bar_errors", "A new antihypertensive drug in rats", "biology – physiology",
             "Rats were fed a normal or a high-salt diet and given no drug (control), a low dose or a high dose of a new drug for four weeks. "
             "Figure 1 shows mean systolic blood pressure; error bars show ± one standard error (n = 8 per group).",
             figures=[(f1, "Figure 1")], data=data, render_issues=iss, style=style)
    d = means[0, 1] - means[2, 1]
    u.questions.append(numeric_q("In rats on the high-salt diet, the high dose lowered mean systolic pressure, compared with controls, by about",
        round(d), [(round(means[0, 0] - means[2, 0]), "used the normal-diet bars"), (round(means[0, 1] - means[1, 1]), "used the low dose"),
                   (round(means[2, 1]), "read the bar height, not the difference")],
        0, "mm Hg", skill="read-off", topic="biology – physiology",
        solution=f"Control (high salt) ≈ {means[0,1]:.0f}, high dose ≈ {means[2,1]:.0f}; difference ≈ {d:.0f} mm Hg.",
        shortcut="Compare the two white bars only.",
        recompute="data['means'][0][1]-data['means'][2][1]"))
    pct = 100 * (means[0, 1] - means[0, 0]) / means[0, 0]
    u.questions.append(numeric_q("In control rats, the high-salt diet raised mean systolic pressure by approximately",
        round(pct), [(round(pct / 2), "halved the change"), (round(means[0, 1] - means[0, 0]), "gave mm Hg not per cent"), (round(100 * (means[0, 1] - means[0, 0]) / means[0, 1]), "divided by the final value")],
        0, "%", skill="unit conversion", topic="biology – physiology",
        solution=f"({means[0,1]:.0f} – {means[0,0]:.0f}) / {means[0,0]:.0f} × 100 ≈ {pct:.0f} %.",
        shortcut="≈ 20 on a base of ≈ 100 is ≈ 20 %.",
        recompute="100*(data['means'][0][1]-data['means'][0][0])/data['means'][0][0]"))
    u.questions.append(text_q(rng, "Which one of the following statements is best supported by the data?",
        "The drug lowered blood pressure on both diets, but on the high-salt diet even the high dose did not bring it down to the normal-diet control level.",
        [("The drug works only in rats on a high-salt diet.", "the black bars also fall with dose"),
         ("Salt raises blood pressure by blocking the drug's target.", "the data show no mechanism"),
         ("The low dose had a larger effect than the high dose.", "reverses the ordering shown by the bars")],
        skill="inference/assumption", topic="biology – physiology",
        solution="Both sets of bars fall with dose; the high-dose white bar is still above the control black bar, and the error bars are small compared with these differences.",
        shortcut="Check each option against the picture: direction, both diets, no mechanism claims."))
    return u


def gen_dual_axis(rng, out, style):
    setup(style)
    hours = np.arange(0, 25, 1)
    Tm = rng.uniform(18, 22); Ta = rng.uniform(3, 5)
    T = Tm + Ta * np.sin((hours - 9) / 24 * 2 * np.pi)
    O2 = 9.2 + 2.6 * np.sin((hours - 10) / 24 * 2 * np.pi) - 0.12 * (T - Tm)
    fig, ax = new_fig(3.8, 2.6)
    ax.plot(hours, T, **series(0), label="temperature (left axis)")
    ax2 = ax.twinx(); ax2.plot(hours, O2, **series(1), label="dissolved oxygen (right axis)")
    ax.set_xlim(0, 24); ax.set_xticks(range(0, 25, 4))
    ax.set_ylim(10, 34); ax2.set_ylim(4, 16)
    ax.set_yticks(range(10, 31, 5)); ax2.set_yticks(range(4, 15, 2))
    axis_titles(ax, "time of day (h)", "water temperature (°C)"); ax2.set_ylabel("dissolved oxygen (mg L⁻¹)")
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(True)
    h1, l1 = ax.get_legend_handles_labels(); h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, loc="upper left", fontsize=7.5)
    f1 = os.path.join(out, "figure1.png"); iss = save(fig, f1, "Figure 1")
    data = {"h": hours.tolist(), "T": T.tolist(), "O2": O2.tolist()}
    u = Unit("dual_axis", "Daily cycle in a weedy pond", "biology – ecology",
             "Water temperature and dissolved oxygen were logged every hour for one day in a shallow pond with dense pondweed (Figure 1). "
             "The molar mass of O₂ is 32 g mol⁻¹.", figures=[(f1, "Figure 1")], data=data, render_issues=iss, style=style)
    hq = rng.choice([4, 8, 20])
    u.questions.append(numeric_q(f"At {hq:02d}:00 the dissolved oxygen concentration was closest to",
        round(O2[hq], 1), [(round(T[hq] / 2 - 1, 1), "read the temperature curve against the right axis"), (round(O2[hq] + 2, 1), "read the next gridline"),
                           (round(O2[(hq + 12) % 24], 1), "read twelve hours out")],
        1, "mg L⁻¹", skill="read-off", topic="biology – ecology",
        solution=f"Follow the dashed line (right axis) at {hq} h: ≈ {O2[hq]:.1f} mg L⁻¹.",
        shortcut="Identify which line belongs to which axis from the legend before reading.",
        recompute=f"data['O2'][{hq}]"))
    mmol = O2.max() / 32
    u.questions.append(numeric_q("The maximum dissolved oxygen concentration, expressed in mmol L⁻¹, is closest to",
        round(mmol, 2), [(round(O2.max() / 16, 2), "used the molar mass of O, not O₂"), (round(O2.max() * 32 / 1000, 2), "multiplied by the molar mass"),
                         (round(O2.max() / 32 / 10, 3), "slipped a factor of 10")],
        2, "mmol L⁻¹", skill="unit conversion", topic="chemistry – stoichiometry",
        solution=f"{O2.max():.1f} mg L⁻¹ ÷ 32 mg mmol⁻¹ = {mmol:.2f} mmol L⁻¹.",
        shortcut="mg ÷ (g mol⁻¹) gives mmol directly.",
        recompute="max(data['O2'])/32"))
    u.questions.append(text_q(rng, "Which one of the following best explains why dissolved oxygen peaked in the afternoon although the water was then warmest?",
        "Oxygen released by photosynthesis outweighed the lower solubility of oxygen in warmer water.",
        [("Warm water holds more dissolved oxygen than cold water.", "the reverse is true"),
         ("Respiration by pond animals is greatest in the afternoon.", "would lower, not raise, oxygen"),
         ("Temperature and oxygen were measured with different instruments.", "irrelevant to the pattern")],
        skill="inference/assumption", topic="biology – ecology",
        solution="Oxygen rises through daylight and falls overnight, tracking light rather than temperature; the pondweed photosynthesises by day.",
        shortcut="A daily oxygen cycle in a weedy pond points to photosynthesis."))
    return u


def gen_semilog_growth(rng, out, style):
    setup(style); nrng = _np(rng)
    td = {"strain P": rng.choice([20, 30]), "strain Q": rng.choice([45, 60])}
    lag = {"strain P": 60, "strain Q": 30}; N0 = 1e3
    t = np.arange(0, 361, 30)
    fig, ax = new_fig(); N = {}
    for i, s in enumerate(td):
        g = np.where(t > lag[s], (t - lag[s]) / td[s], 0)
        N[s] = np.minimum(N0 * 2 ** g, 1e9) * 10 ** nrng.normal(0, 0.03, t.size)
        ax.plot(t, N[s], **series(i, points=True), label=s)
    ax.set_yscale("log"); ax.set_ylim(1e2, 1e10); ax.set_xlim(0, 360); ax.set_xticks(range(0, 361, 60))
    axis_titles(ax, "time (min)", "viable cells (cells mL⁻¹)"); ax.legend(loc="upper left")
    f1 = os.path.join(out, "figure1.png"); iss = save(fig, f1, "Figure 1")
    data = {"t": t.tolist(), "N": {k: v.tolist() for k, v in N.items()}, "td": td, "lag": lag}
    u = Unit("semilog_growth", "Growth of two soil bacteria", "biology – microbiology",
             "Two strains of a soil bacterium were inoculated into fresh broth at 1 × 10³ cells mL⁻¹ and counted every 30 minutes (Figure 1).",
             figures=[(f1, "Figure 1")], data=data, render_issues=iss, style=style)
    s = "strain P"
    u.questions.append(numeric_q("During its period of steady growth, the doubling time of strain P is closest to",
        td[s], [(td[s] * 3.3, "read the time for a tenfold increase"), (td[s] / 2, "halved"), (td["strain Q"], "used strain Q")],
        0, "min", skill="log scale", topic="biology – microbiology",
        solution=f"On the log axis strain P rises one decade (×10) in about {td[s]*math.log2(10):.0f} min; doubling time = that ÷ 3.32 ≈ {td[s]} min.",
        shortcut="One decade = 3.3 doublings.",
        recompute="data['td']['strain P']"))
    tq = 240
    ratio = N["strain P"][t.tolist().index(tq)] / N["strain Q"][t.tolist().index(tq)]
    u.questions.append(numeric_q("At 240 min, the ratio of the cell density of strain P to that of strain Q is closest to",
        round_sig(ratio, 1), [(round_sig(ratio / 10, 1), "misread one decade"), (round_sig(ratio * 10, 1), "misread one decade the other way"), (round_sig(math.log10(ratio), 1), "gave the difference in log units")],
        1, "", skill="log scale", topic="biology – microbiology",
        solution=f"P ≈ {N['strain P'][8]:.1e}, Q ≈ {N['strain Q'][8]:.1e}; ratio ≈ {ratio:.0f}.",
        shortcut="Count decades between the two points: each decade is ×10.",
        recompute="data['N']['strain P'][8]/data['N']['strain Q'][8]"))
    u.questions.append(text_q(rng, "Which one of the following is most clearly shown by Figure 1?",
        "Strain P begins to grow later than strain Q but then grows faster.",
        [("Strain Q reaches a higher maximum density than strain P.", "strain P is well above strain Q by the end"),
         ("Both strains grow linearly with time.", "straight lines on a log axis mean exponential growth"),
         ("Strain P dies faster than strain Q after 300 min.", "neither curve falls")],
        skill="trend/compare", topic="biology – microbiology",
        solution="P stays flat until ~60 min then has the steeper straight section; Q starts at ~30 min with a shallower slope.",
        shortcut="On a log axis, compare slopes for rate and start points for lag."))
    return u


def gen_loglog_allometry(rng, out, style):
    setup(style); nrng = _np(rng)
    b = rng.choice([0.70, 0.75, 0.80]); a = rng.uniform(3.0, 4.0)
    M = 10 ** np.sort(nrng.uniform(-2, 3, 18)); B = a * M ** b * 10 ** nrng.normal(0, 0.06, M.size)
    fig, ax = new_fig()
    ax.loglog(M, B, linestyle="none", **markers(0))
    mm = np.array([1e-2, 1e3]); ax.loglog(mm, a * mm ** b, **series(1))
    ax.set_xlim(1e-2, 1e3)
    axis_titles(ax, "body mass (kg)", "resting metabolic rate (W)")
    f1 = os.path.join(out, "figure1.png"); iss = save(fig, f1, "Figure 1")
    data = {"M": M.tolist(), "B": B.tolist(), "a": a, "b": b}
    u = Unit("loglog_allometry", "Metabolic rate and body size in mammals", "biology – physiology",
             "Figure 1 shows the resting metabolic rate of 18 mammal species against body mass on logarithmic axes. "
             "The line is the best-fit relationship of the form", formulas=["B = a M^b"], figures=[(f1, "Figure 1")],
             data=data, render_issues=iss, style=style)
    u.questions.append(numeric_q("The exponent b is closest to",
        b, [(1.0, "assumed rate proportional to mass"), (round(1 / b, 2), "inverted the slope"), (0.5, "measured the slope on linear-looking gridlines")],
        2, "", skill="gradient/area", topic="biology – physiology",
        solution=f"Over 5 decades of mass (10⁻² to 10³ kg) the line rises about {5*b:.2f} decades: slope = {b}.",
        shortcut="Slope on log-log axes = decades up ÷ decades across.",
        recompute="data['b']"))
    Mq = 100
    u.questions.append(numeric_q("According to the line, a 100 kg mammal would have a resting metabolic rate closest to",
        round(a * Mq ** b), [(round(a * Mq), "used b = 1"), (round(a * Mq ** b / 10), "slipped a decade"), (round(a * 10 ** b), "used 10 kg")],
        0, "W", skill="log scale", topic="biology – physiology",
        solution=f"B = {a:.2f} × 100^{b} = {a*Mq**b:.0f} W.",
        shortcut="Read up from 10² on the x axis to the line, then across: count decades carefully.",
        recompute=f"data['a']*{Mq}**data['b']"))
    u.questions.append(text_q(rng, "If b is less than 1, which one of the following must be true?",
        "Metabolic rate per kilogram of body mass decreases as body mass increases.",
        [("Larger mammals have lower total metabolic rates than smaller ones.", "B still rises with M"),
         ("Metabolic rate is proportional to body surface area.", "an explanation, not something b < 1 requires"),
         ("Doubling body mass more than doubles metabolic rate.", "only true if b > 1")],
        skill="rearrange formula", topic="biology – physiology",
        solution="B/M = a M^(b–1); with b – 1 < 0 this falls as M rises.",
        shortcut="Divide the formula by M and look at the sign of the new exponent."))
    return u


def gen_table_kinetics(rng, out, style):
    m, n = rng.choice([(1, 1), (1, 2), (2, 1), (2, 0), (0, 1)])
    k = rng.choice([0.012, 0.025, 0.040, 0.075])
    exps = [(0.10, 0.10), (0.20, 0.10), (0.10, 0.20), (0.30, 0.20)]
    rates = [k * a ** m * b ** n for a, b in exps]
    rows = [[i + 1, f"{a:.2f}", f"{b:.2f}", sci(r, 3)] for i, ((a, b), r) in enumerate(zip(exps, rates))]
    u = Unit("table_kinetics", "Initial rates of a substitution reaction", "chemistry – kinetics",
             "The reaction  X + Y → Z  was studied by measuring its initial rate at 25 °C for several starting concentrations (Table 1). "
             "The rate law has the form", formulas=["rate = k [X]^m [Y]^n"],
             tables=[("Table 1", ["experiment", "[X] (mol L⁻¹)", "[Y] (mol L⁻¹)", "initial rate (mol L⁻¹ s⁻¹)"], rows, "")],
             data={"exps": exps, "rates": rates, "m": m, "n": n, "k": k}, style=style)
    pairs = {0: "the rate is unchanged", 1: "the rate doubles", 2: "the rate quadruples"}
    u.questions.append(text_q(rng, "Comparing experiments 1 and 2, the order of reaction with respect to X is",
        f"{m}", [(f"{x}", f"would mean that when [X] doubles {pairs[x]}") for x in (0, 1, 2) if x != m] + [("3", "would make the rate rise eightfold")],
        sort="num", skill="apply rule", topic="chemistry – kinetics",
        solution=f"[X] doubles, [Y] constant; rate changes ×{rates[1]/rates[0]:.0f} = 2^{m}, so m = {m}.",
        shortcut="×2 → ×1, ×2 or ×4 means order 0, 1 or 2.",
        recompute="round(math.log(data['rates'][1]/data['rates'][0],2))"))
    pred = k * 0.4 ** m * 0.4 ** n
    u.questions.append(numeric_q("The initial rate when [X] = [Y] = 0.40 mol L⁻¹ would be closest to",
        pred, [(k * 0.4 * 0.4, "assumed both orders are 1"),
               (pred * 4, "applied the change in X twice"), (pred / 4, "divided instead of multiplied")],
        "sci", "mol L⁻¹ s⁻¹", skill="rearrange formula", topic="chemistry – kinetics",
        solution=f"rate = {k} × 0.40^{m} × 0.40^{n} = {sci(pred, 3)} mol L⁻¹ s⁻¹.",
        shortcut="Scale experiment 1: ×4 in X and ×4 in Y multiplies the rate by 4^m × 4^n.",
        recompute="data['k']*0.4**data['m']*0.4**data['n']"))
    units = {0: "mol L⁻¹ s⁻¹", 1: "s⁻¹", 2: "L mol⁻¹ s⁻¹", 3: "L² mol⁻² s⁻¹"}
    o = m + n
    u.questions.append(text_q(rng, "The units of the rate constant k are",
        units[o], [(units[j], f"units for overall order {j}, not {o}") for j in units if j != o][:3],
        skill="unit conversion", topic="chemistry – kinetics",
        solution=f"Overall order {o}: k = rate / [conc]^{o} → (mol L⁻¹ s⁻¹)/(mol L⁻¹)^{o} = {units[o]}.",
        shortcut="Each extra order adds L mol⁻¹."))
    return u


def _ph_weak_acid(Va, Ca, Cb, Ka, Vb):
    """pH after adding Vb: the charge balance gives Vb directly for each pH, so tabulate that and interpolate."""
    ph = np.linspace(0, 14, 14001)
    excess = 10 ** -ph - 10 ** (ph - 14)
    ph, excess = ph[excess > -0.9 * Cb], excess[excess > -0.9 * Cb]
    volume = Va * (Ca * Ka / (Ka + 10 ** -ph) - excess) / (Cb + excess)
    return np.interp(Vb, volume, ph)


def gen_titration(rng, out, style):
    setup(style)
    acid, pKa = rng.choice([("lactic acid", 3.86), ("propanoic acid", 4.87), ("a substituted phenol", 7.2), ("benzoic acid", 4.20)])
    Ka = 10 ** -pKa; Va = 25.0; Cb = 0.100; Ca = round(rng.uniform(0.06, 0.14), 3)
    Veq = Ca * Va / Cb
    Vb = np.linspace(0, 2 * Veq if Veq < 25 else 45, 300); pH = _ph_weak_acid(Va, Ca, Cb, Ka, Vb)
    fig, ax = new_fig()
    ax.plot(Vb, pH, **series(0)); ax.set_ylim(0, 14); ax.set_xlim(0, Vb[-1])
    axis_titles(ax, "volume of NaOH added (mL)", "pH")
    f1 = os.path.join(out, "figure1.png"); iss = save(fig, f1, "Figure 1")
    data = {"Vb": Vb.tolist(), "pH": pH.tolist(), "Ca": Ca, "Va": Va, "Cb": Cb, "pKa": pKa, "Veq": Veq}
    u = Unit("titration", f"Titration of {acid}", "chemistry – acids and bases",
             f"A 25.0 mL sample of {acid} solution of unknown concentration was titrated with 0.100 mol L⁻¹ NaOH while the pH was recorded (Figure 1). "
             "For a weak acid HA:", formulas=["pH = pKa + log₁₀([A⁻]/[HA])        pKa = –log₁₀ Ka"],
             tables=[("Table 1 Indicators", ["indicator", "colour change pH range"], [["methyl orange", "3.1 – 4.4"], ["bromothymol blue", "6.0 – 7.6"], ["phenolphthalein", "8.3 – 10.0"], ["alizarin yellow", "10.1 – 12.0"]], "")],
             figures=[(f1, "Figure 1")], data=data, render_issues=iss, style=style)
    u.questions.append(numeric_q("The concentration of the acid in the sample is closest to",
        Ca, [(Ca / 2, "used the half-equivalence volume"), (Ca * 2, "doubled"), (Cb, "gave the concentration of NaOH")],
        3, "mol L⁻¹", skill="rearrange formula", topic="chemistry – acids and bases",
        solution=f"Equivalence (steepest rise) at ≈ {Veq:.1f} mL: n(NaOH) = 0.100 × {Veq/1000:.4f} = n(HA); c = n / 0.0250 = {Ca:.3f} mol L⁻¹.",
        shortcut="c(acid) = 0.100 × Veq / 25.",
        recompute="data['Cb']*data['Veq']/data['Va']"))
    u.questions.append(numeric_q("Of the following, the best estimate of the pKa of the acid is",
        round(pKa, 1), [(round(float(np.interp(Veq, Vb, pH)), 1), "read the pH at equivalence"), (round(pH[0], 1), "read the starting pH"), (round(pKa + 2, 1), "read at the wrong volume")],
        1, "", skill="read-off", topic="chemistry – acids and bases",
        solution=f"At half-equivalence ({Veq/2:.1f} mL) [A⁻] = [HA], so pH = pKa ≈ {pKa:.1f}.",
        shortcut="Halve the equivalence volume and read pH.",
        recompute=f"float(np.interp({Veq/2}, np.array(data['Vb']), np.array(data['pH'])))"))
    phe = float(np.interp(Veq, Vb, pH))
    best = min([("methyl orange", 3.75), ("bromothymol blue", 6.8), ("phenolphthalein", 9.15), ("alizarin yellow", 11.05)], key=lambda x: abs(x[1] - phe))[0]
    u.questions.append(text_q(rng, "The most suitable indicator for this titration is",
        best, [(i, "its colour change does not span the steep part at equivalence") for i in ("methyl orange", "bromothymol blue", "phenolphthalein", "alizarin yellow") if i != best],
        skill="apply rule", topic="chemistry – acids and bases",
        solution=f"pH at equivalence ≈ {phe:.1f}; choose the indicator whose range contains it.",
        shortcut="Weak acid + strong base → equivalence above 7."))
    return u


def gen_energy_profile(rng, out, style):
    setup(style)
    R = 0; TS1 = rng.choice([80, 90, 100]); I = rng.choice([30, 40]); P = rng.choice([-40, -30, 20])
    TS2 = rng.choice([x for x in (60, 70, 110, 120) if x - I != TS1 and 0.6 * x - I >= 10])
    xs = np.linspace(0, 4, 400)
    knots = [(0, R), (1, TS1), (2, I), (3, TS2), (4, P)]
    def path(scale):
        y = np.zeros_like(xs)
        for (x0, y0), (x1, y1) in zip(knots, knots[1:]):
            m = (xs >= x0) & (xs <= x1); s = (xs[m] - x0) / (x1 - x0)
            yy0 = y0 if (x0 in (0, 2, 4)) else y0 * scale
            yy1 = y1 if (x1 in (0, 2, 4)) else y1 * scale
            y[m] = yy0 + (yy1 - yy0) * (3 * s ** 2 - 2 * s ** 3)
        return y
    fig, ax = new_fig()
    ax.plot(xs, path(1.0), **series(0), label="uncatalysed")
    ax.plot(xs, path(0.6), **series(1), label="catalysed")
    ax.set_xticks([]); ax.set_xlim(-0.4, 4.3); ax.set_ylim(min(P, 0) - 30, max(TS1, TS2) + 45)
    for x, lab in [(0.05, "X + Y"), (2, "intermediate"), (3.95, "Z")]:
        ax.annotate(lab, (x, dict(knots)[round(x)] if lab != "Z" else P), xytext=(0, -11), textcoords="offset points", ha="center", fontsize=8)
    axis_titles(ax, "reaction coordinate (progress)", "potential energy (kJ mol⁻¹)"); ax.legend(loc="upper center", ncol=2)
    f1 = os.path.join(out, "figure1.png"); iss = save(fig, f1, "Figure 1")
    data = {"R": R, "TS1": TS1, "I": I, "TS2": TS2, "P": P, "cat_scale": 0.6}
    u = Unit("energy_profile", "A two-step reaction with and without a catalyst", "chemistry – energetics",
             "Figure 1 shows the potential energy profile for the reaction X + Y → Z, which proceeds through an intermediate, with and without a catalyst. "
             "The rate-determining step is the step with the highest activation energy.", figures=[(f1, "Figure 1")], data=data, render_issues=iss, style=style)
    u.questions.append(numeric_q("For the uncatalysed reaction, the activation energy of the second step is closest to",
        TS2 - I, [(TS2, "measured from the reactants, not the intermediate"), (TS2 - P, "measured from the products"), (TS1 - R, "gave the first step")],
        0, "kJ mol⁻¹", skill="read-off", topic="chemistry – energetics",
        solution=f"Second-step barrier = TS2 – intermediate = {TS2} – {I} = {TS2-I} kJ mol⁻¹.",
        shortcut="Each barrier is measured from the valley immediately before it.",
        recompute="data['TS2']-data['I']"))
    rds = "the first step" if TS1 - R > TS2 - I else "the second step"
    u.questions.append(text_q(rng, "For the uncatalysed reaction, the rate-determining step is",
        rds, [("the second step" if rds == "the first step" else "the first step", "has the smaller barrier measured from its own starting valley"),
              ("both steps equally", "the two barriers have different heights"),
              ("indeterminable from Figure 1", "both barriers can be read")],
        skill="apply rule", topic="chemistry – energetics",
        solution=f"Barriers: step 1 = {TS1-R}, step 2 = {TS2-I} kJ mol⁻¹.",
        shortcut="Compare barrier heights, not peak heights."))
    u.questions.append(numeric_q("The enthalpy change for X + Y → Z is closest to",
        P - R, [(R - P, "sign reversed"), (P - I, "measured from the intermediate"), (round((P - R) * 0.6), "read the catalysed curve as different")],
        0, "kJ mol⁻¹", skill="read-off", topic="chemistry – energetics",
        solution=f"ΔH = E(products) – E(reactants) = {P} – {R} = {P-R} kJ mol⁻¹; a catalyst does not change it.",
        shortcut="End level minus start level; ignore the bumps.",
        recompute="data['P']-data['R']"))
    return u


def gen_phase_diagram(rng, out, style):
    setup(style)
    Tt, Pt = rng.choice([(216, 5.1), (195, 0.6), (250, 2.2)]); Tc, Pc = Tt + 90, 60
    melt_slope = rng.choice([+1, -1]) * rng.uniform(0.15, 0.3)
    T = np.linspace(Tt - 40, Tc, 200)
    vap = Pt * np.exp(np.log(Pc / Pt) * (T[T >= Tt] - Tt) / (Tc - Tt))
    sub_T = np.linspace(Tt - 40, Tt, 60); sub = Pt * np.exp(4.5 * (sub_T - Tt) / 40)
    melt_P = np.linspace(Pt, 100, 50); melt_T = Tt + (melt_P - Pt) * melt_slope * 0.5
    fig, ax = new_fig()
    ax.plot(T[T >= Tt], vap, **series(0)); ax.plot(sub_T, sub, **series(0)); ax.plot(melt_T, melt_P, **series(0))
    ax.set_yscale("log"); ax.set_ylim(0.1, 100); ax.set_xlim(Tt - 40, Tc + 60)
    ax.plot([Tt], [Pt], "ko", ms=3.5); ax.plot([Tc], [Pc], "ko", ms=3.5)
    ax.annotate(f"triple point\n({Tt} K, {Pt} kPa)", (Tt, Pt), xytext=(6, -18), textcoords="offset points", fontsize=7.5)
    ax.annotate("critical point", (Tc, Pc), xytext=(-6, -13), textcoords="offset points", fontsize=7.5)
    ax.text(Tt - 30, 30, "solid", fontsize=8.5); ax.text(Tt + 30, 30, "liquid", fontsize=8.5); ax.text(Tc - 20, 0.2, "gas", fontsize=8.5)
    axis_titles(ax, "temperature (K)", "pressure (kPa)")
    f1 = os.path.join(out, "figure1.png"); iss = save(fig, f1, "Figure 1")
    data = {"Tt": Tt, "Pt": Pt, "Tc": Tc, "Pc": Pc, "melt_slope": melt_slope}
    u = Unit("phase_diagram", "Phase diagram of a refrigerant", "chemistry – states of matter",
             "Figure 1 is the phase diagram of compound R, a candidate refrigerant. Note that the pressure axis is logarithmic. "
             "Normal atmospheric pressure is 101 kPa.", figures=[(f1, "Figure 1")], data=data, render_issues=iss, style=style)
    Pq = round(Pt / 3, 2)
    u.questions.append(text_q(rng, f"If solid R is warmed slowly at a constant pressure of {Pq} kPa, it will",
        "sublime directly to a gas.", [("melt and then boil.", f"melting needs a pressure above the triple-point pressure ({Pt} kPa)"),
                                       ("melt but never boil.", "the liquid region is not reached at this pressure"),
                                       ("remain solid at all temperatures.", "the sublimation curve is crossed")],
        skill="read-off", topic="chemistry – states of matter",
        solution=f"{Pq} kPa is below the triple point ({Pt} kPa), so the horizontal path crosses the solid–gas line only.",
        shortcut="Below the triple-point pressure there is no liquid."))
    ans = "increases" if melt_slope > 0 else "decreases"
    u.questions.append(text_q(rng, "According to Figure 1, as the pressure on R increases, its melting temperature",
        ans, [("decreases" if ans == "increases" else "increases", "reads the slope of the solid–liquid line the wrong way"),
              ("stays the same", "the solid–liquid line is not vertical"), ("first rises then falls", "the line leans the same way all the way up")],
        skill="trend/compare", topic="chemistry – states of matter",
        solution=f"The solid–liquid boundary leans {'right' if melt_slope>0 else 'left'} as pressure rises.",
        shortcut="Follow the solid–liquid line upward and see which way temperature moves."))
    u.questions.append(text_q(rng, f"At 101 kPa and {Tc + 10} K, R is",
        "a supercritical fluid.", [("a liquid.", "above the critical temperature no liquid forms"), ("a solid.", "far right of the solid region"),
                                   ("a mixture of liquid and gas.", "only on the vaporisation curve below the critical point")],
        skill="apply rule", topic="chemistry – states of matter",
        solution=f"T > Tc ({Tc} K) and P > Pc ({Pc} kPa): beyond the critical point.",
        shortcut="Locate both the critical temperature and pressure before choosing."))
    return u
