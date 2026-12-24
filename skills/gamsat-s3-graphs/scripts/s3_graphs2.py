"""More graph-type generators: enzyme kinetics, dose–response, spectra, graph options, two-panel."""
import math, os
import numpy as np
from gamsat_style import setup, new_fig, axis_titles, series, markers, save
from unit import Unit, numeric_q, text_q, sci
from s3_graphs import _np


def gen_lineweaver_burk(rng, out, style):
    setup(style); nrng = _np(rng)
    Vmax = rng.choice([40, 50, 64, 80]); Km = rng.choice([0.5, 0.8, 1.2, 2.0])
    itype = rng.choice(["competitive", "non-competitive"]); f = rng.choice([2.0, 2.5])
    S = np.array([0.25, 0.4, 0.6, 1.0, 2.0, 4.0])
    Vi, Ki = (Vmax, Km * f) if itype == "competitive" else (Vmax / f, Km)
    v0 = Vmax * S / (Km + S) * (1 + nrng.normal(0, 0.02, S.size)); v1 = Vi * S / (Ki + S) * (1 + nrng.normal(0, 0.02, S.size))
    fig, ax = new_fig()
    xs = np.linspace(-1 / min(Km, Ki) * 1.1, 4.4, 50)
    for i, (v, V, K, lab) in enumerate([(v0, Vmax, Km, "no inhibitor"), (v1, Vi, Ki, "with inhibitor I")]):
        ax.plot(1 / S, 1 / v, linestyle="none", **markers(i), label=lab)
        ax.plot(xs, K / V * xs + 1 / V, **series(i))
    ax.axhline(0, color="black", lw=0.6); ax.axvline(0, color="black", lw=0.6)
    ax.set_xlim(xs[0], 4.4); ax.set_ylim(0, 1.15 * ax.get_ylim()[1])
    axis_titles(ax, "1/[S] (L mmol⁻¹)", "1/v (min µmol⁻¹)"); ax.legend(loc="upper left", bbox_to_anchor=(xs[0] / (xs[0] - 4.4), 1))
    f1 = os.path.join(out, "figure1.png"); iss = save(fig, f1, "Figure 1")
    data = {"S": S.tolist(), "v0": v0.tolist(), "v1": v1.tolist(), "Vmax": Vmax, "Km": Km, "Vi": Vi, "Ki": Ki, "type": itype}
    u = Unit("lineweaver_burk", "Inhibition of a bacterial phosphatase", "biology – biochemistry",
             "The initial rate v of a bacterial phosphatase was measured at several substrate concentrations [S], with and without compound I. "
             "Figure 1 plots 1/v against 1/[S]. For an enzyme obeying Michaelis–Menten kinetics:",
             formulas=["v = Vmax [S] / (Km + [S])", "1/v = (Km/Vmax)(1/[S]) + 1/Vmax"], figures=[(f1, "Figure 1")],
             data=data, render_issues=iss, style=style)
    u.questions.append(numeric_q("Without inhibitor, Vmax is closest to",
        Vmax, [(Vi, "read the intercept of the inhibitor line"), (Vmax / 2, "read the intercept as twice its value"), (Km * 10, "confused Km and Vmax"),
             (round(max(v0)), "took the highest measured rate as Vmax"), (Vmax * 2, "read the intercept as half of its value"), (Vmax / Km, "gave the reciprocal of the slope"), (Vmax * 10, "slipped a power of ten")],
        0, "µmol min⁻¹", gap=0.2, skill="rearrange formula", topic="biology – biochemistry",
        solution=f"y-intercept = 1/Vmax ≈ {1/Vmax:.4f} min µmol⁻¹, so Vmax ≈ {Vmax} µmol min⁻¹.",
        shortcut="Vmax is the reciprocal of where the line meets the 1/v axis.",
        recompute="1/np.polyfit(1/np.array(data['S']), 1/np.array(data['v0']), 1)[1]"))
    u.questions.append(numeric_q("Without inhibitor, Km is closest to",
        Km, [(round(1 / Km, 2), "used the x-intercept without taking –1/x"), (Ki, "read from the inhibitor line"), (Km * 2, "read the x-intercept at half its value"), (round(Km / Vmax, 3), "gave the slope"),
             (Km / 2, "read the x-intercept at twice its value"), (Km / 10, "slipped a power of ten"), (Km * 10, "slipped a power of ten")],
        2, "mmol L⁻¹", gap=0.2, skill="rearrange formula", topic="biology – biochemistry",
        solution=f"x-intercept = –1/Km ≈ {-1/Km:.2f} L mmol⁻¹, so Km ≈ {Km} mmol L⁻¹.",
        shortcut="Extend the line left to the x axis; Km = –1/(that value).",
        recompute="(lambda p: p[0]/p[1])(np.polyfit(1/np.array(data['S']), 1/np.array(data['v0']), 1))"))
    wrong = "non-competitive" if itype == "competitive" else "competitive"
    u.questions.append(text_q(rng, "Compound I is most likely",
        f"a {itype} inhibitor, because it changes {'Km but not Vmax' if itype=='competitive' else 'Vmax but not Km'}.",
        [(f"a {wrong} inhibitor, because it changes {'Km but not Vmax' if wrong=='competitive' else 'Vmax but not Km'}.", "matches the other pattern of intercepts"),
         ("an activator, because the lines cross.", "1/v is higher with I at every [S], so v is lower"),
         ("an irreversible inhibitor, because the slope changes.", "a slope change alone cannot distinguish reversibility")],
        skill="apply rule", topic="biology – biochemistry",
        solution="Same y-intercept → same Vmax (competitive); same x-intercept → same Km (non-competitive). Here the lines share the "
                 + ("y-intercept." if itype == "competitive" else "x-intercept."),
        shortcut="Find the shared intercept."))
    return u


def gen_dose_response(rng, out, style):
    setup(style)
    ec50A = rng.choice([3e-8, 1e-7, 3e-7]); ec50B = ec50A * rng.choice([3, 300]); effB = rng.choice([0.5, 0.6])
    shift = rng.choice([30, 100])
    d = np.logspace(-10, -3, 300)
    R = lambda e, emax: 100 * emax * d / (e + d)
    fig, ax = new_fig()
    curves = [("agonist A", R(ec50A, 1)), ("agonist B", R(ec50B, effB)), ("A + antagonist C", R(ec50A * shift, 1))]
    for i, (lab, y) in enumerate(curves):
        ax.semilogx(d, y, **series(i), label=lab)
    ax.set_ylim(0, 155); ax.set_yticks(range(0, 101, 20)); ax.set_xlim(1e-10, 1e-3)
    axis_titles(ax, "drug concentration (mol L⁻¹)", "response (% of maximum)"); ax.legend(loc="upper left")
    f1 = os.path.join(out, "figure1.png"); iss = save(fig, f1, "Figure 1")
    data = {"ec50A": ec50A, "ec50B": ec50B, "effB": effB, "shift": shift}
    u = Unit("dose_response", "Contraction of isolated airway smooth muscle", "biology – pharmacology",
             "Strips of airway smooth muscle were exposed to increasing concentrations of two agonists, A and B, and to A in the presence of a fixed "
             "concentration of antagonist C. Figure 1 shows the contraction as a percentage of the maximum produced by A. "
             "EC₅₀ is the concentration that produces half of that drug's own maximum response.", figures=[(f1, "Figure 1")],
             data=data, render_issues=iss, style=style)
    fmt = lambda x: sci(x, 1)
    u.questions.append(numeric_q("The EC₅₀ of agonist A is closest to",
        ec50A, [(ec50A * 10, "misread one decade"), (ec50A * shift, "read the curve with antagonist"), (ec50B, "read agonist B"),
             (ec50A / 3, "read the concentration that gives a 25 % response"), (ec50A / 10, "misread one decade"), (ec50A / 100, "misread two decades"), (ec50A * 3, "read the concentration that gives a 75 % response")],
        "sci", "mol L⁻¹", recompute="data['ec50A']", gap=0.2, skill="log scale", topic="biology – pharmacology",
        solution=f"Agonist A reaches 50 % at {fmt(ec50A)} mol L⁻¹.",
        shortcut="Count decades from a labelled tick; the midpoint between decades is ≈ 3 ×, not 5 ×."))
    u.questions.append(numeric_q("In the presence of C, the concentration of A needed for a 50 % response is increased by a factor of about",
        shift, [(shift / 10, "misread one decade"), (2, "compared response heights, not concentrations"), (shift * 3, "read at the wrong decade midpoint"),
             (shift / 3, "read at the wrong decade midpoint"), (shift * 10, "misread one decade"), (shift * 100, "misread two decades")],
        0, "", gap=0.2, skill="log scale", topic="biology – pharmacology",
        solution=f"EC₅₀ moves from {fmt(ec50A)} to {fmt(ec50A*shift)}: a {shift}-fold shift.",
        shortcut="Horizontal distance between parallel curves, in decades: 1 decade = ×10.",
        recompute="data['shift']"))
    u.questions.append(text_q(rng, "Which one of the following is best supported by Figure 1?",
        "B produces a smaller maximum contraction than A does.",
        [("B is more potent than A because its curve is lower.", "potency is about position along the x axis, not height"),
         ("C reduces the maximum response that A can produce.", "with C the curve shifts right but still reaches 100 %"),
         ("B and C act on two different types of receptor.", "the figure gives no information on receptors for B")],
        skill="inference/assumption", topic="biology – pharmacology",
        solution=f"B plateaus at about {effB*100:.0f} % (lower efficacy); C produces a parallel rightward shift (competitive antagonism).",
        shortcut="Height = efficacy; left–right position = potency."))
    return u


def gen_spectrum(rng, out, style):
    setup(style)
    lamX, lamY = rng.choice([(430, 560), (450, 620), (410, 530)]); eX, eY = rng.choice([1.2e4, 1.6e4]), rng.choice([8e3, 2.2e4])
    wl = np.arange(350, 751, 2)
    g = lambda l0, w: np.exp(-0.5 * ((wl - l0) / w) ** 2)
    epsX = eX * g(lamX, 28); epsY = eY * (g(lamY, 35) + 0.25 * g(lamY - 90, 25))
    c = 5e-5
    fig, ax = new_fig()
    ax.plot(wl, epsX * c, **series(0), label="pigment X"); ax.plot(wl, epsY * c, **series(1), label="pigment Y")
    ax.set_xlim(350, 750); ax.set_ylim(0, None)
    axis_titles(ax, "wavelength (nm)", "absorbance"); ax.legend(loc="upper right")
    f1 = os.path.join(out, "figure1.png"); iss = save(fig, f1, "Figure 1")
    data = {"wl": wl.tolist(), "epsX": epsX.tolist(), "epsY": epsY.tolist(), "c": c, "l": 1.0}
    u = Unit("spectrum", "Pigments from a marine alga", "chemistry – spectroscopy",
             "Two pigments, X and Y, were extracted from a red alga. Figure 1 shows the absorbance of separate 5.0 × 10⁻⁵ mol L⁻¹ solutions of each "
             "pigment in a 1.00 cm cell. Absorbance A obeys the Beer–Lambert law, and the absorbances of a mixture add:",
             formulas=["A = ε c l      (ε: molar absorption coefficient, c: concentration, l: path length)"], figures=[(f1, "Figure 1")],
             data=data, render_issues=iss, style=style)
    u.questions.append(numeric_q("The molar absorption coefficient of pigment X at its absorbance maximum is closest to",
        eX, [(eX / 10, "slipped a power of ten"), (eX * 2, "used half the concentration"),
             (eX / 2, "used twice the concentration"), (eY, "used the peak of pigment Y"), (eX * 5, "divided by 10⁻⁵ and forgot the 5"), (eX * 10, "slipped a power of ten")],
        0, "L mol⁻¹ cm⁻¹", gap=0.2, skill="rearrange formula", topic="chemistry – spectroscopy",
        solution=f"Peak A ≈ {eX*c:.2f}; ε = A/(cl) = {eX*c:.2f} / (5.0 × 10⁻⁵ × 1.00) = {eX:.0f} L mol⁻¹ cm⁻¹.",
        shortcut="Dividing by 5 × 10⁻⁵ is multiplying by 2 × 10⁴.",
        recompute="max(data['epsX'])"))
    u.questions.append(text_q(rng, "To measure the concentration of Y in a mixture of X and Y with a single reading, the best wavelength is",
        f"{lamY} nm", [(f"{lamX} nm", "X absorbs strongly here"), (f"{(lamX+lamY)//2} nm", "Y absorbs far less here than at its peak; low sensitivity"), ("700 nm", "neither pigment absorbs much here")],
        skill="inference/assumption", topic="chemistry – spectroscopy",
        solution=f"Choose a wavelength where Y absorbs strongly and X hardly at all: {lamY} nm.",
        shortcut="Look for where only one line is high."))
    k = list(wl).index(lamX)
    Amix = (epsX[k] + epsY[k]) * c
    u.questions.append(numeric_q(f"A mixture containing both pigments, each at 5.0 × 10⁻⁵ mol L⁻¹, would have an absorbance at {lamX} nm closest to",
        round(Amix, 2), [(round(epsX[k] * c, 2), "ignored Y's absorbance"), (round(Amix / 2, 2), "averaged instead of adding"), (round(Amix * 2, 2), "doubled the path length"),
             (round(float(epsX.max() + epsY.max()) * c, 2), "added the two peak heights, which are at different wavelengths"), (round(epsY[k] * c, 2), "ignored X's absorbance")],
        2, "", gap=0.2, skill="rearrange formula", topic="chemistry – spectroscopy",
        solution=f"A(mix) = A(X) + A(Y) = {epsX[k]*c:.2f} + {epsY[k]*c:.2f} = {Amix:.2f}.",
        shortcut="Read both lines at the same wavelength and add.",
        recompute=f"(data['epsX'][{k}]+data['epsY'][{k}])*data['c']"))
    return u


def gen_graph_options(rng, out, style):
    setup(style)
    m, kdrag = rng.choice([0.05, 0.08, 0.1]), rng.choice([0.002, 0.004])
    g = 9.8; vt = math.sqrt(m * g / kdrag)
    t = np.linspace(0, 12, 200); v = vt * np.tanh(g * t / vt)
    shapes = {"correct": v, "linear": vt * t / 8, "overshoot": vt * (1 - np.exp(-t / 2) * np.cos(t)), "decay": vt * np.exp(-t / 3)}
    order = list(shapes); rng.shuffle(order)
    paths, iss = [], []
    for L, key in zip("ABCD", order):
        fig, ax = new_fig(1.7, 1.4)
        ax.plot(t, shapes[key], **series(0)); ax.set_ylim(0, vt * 1.6); ax.set_xticks([]); ax.set_yticks([])
        axis_titles(ax, "time (s)", "speed (m s⁻¹)")
        p = os.path.join(out, f"option_{L}.png"); iss += save(fig, p); paths.append(p)
    data = {"m": m, "k": kdrag, "g": g, "vt": vt, "order": order}
    u = Unit("graph_options", "A falling seed pod", "physics – mechanics",
             f"A seed pod of mass {m} kg falls from rest from a tall tree. Air resistance acts upward with a force proportional to the square of its speed,",
             formulas=[f"F_drag = k v²     with k = {kdrag} kg m⁻¹"], data=data, render_issues=iss, style=style)
    q1 = text_q(rng, "The graph that best represents the speed of the seed pod against time is",
        "A", [("B", ""), ("C", ""), ("D", "")], keep_order=True, skill="match graph", topic="physics – mechanics",
        solution="Speed rises with initial slope g, then levels off at terminal speed as drag approaches weight; it never overshoots or falls.",
        shortcut="Start slope = g, end flat, no bumps.")
    correct = "ABCD"[order.index("correct")]
    q1.options = ["A", "B", "C", "D"]; q1.answer = correct; q1.option_images = paths
    reasons = {"linear": "speed rising steadily for ever ignores drag", "overshoot": "speed cannot exceed terminal speed in a steady fall from rest", "decay": "the pod starts from rest, so speed cannot start high"}
    q1.why_wrong = {L: reasons[key] for L, key in zip("ABCD", order) if key != "correct"}
    u.questions.append(q1)
    u.questions.append(numeric_q("The terminal speed of the seed pod is closest to",
        round(vt, 1), [(round(m * g / kdrag, 0), "forgot the square root"), (round(math.sqrt(kdrag / (m * g)), 3), "inverted the ratio"), (round(vt / 2, 1), "halved"),
             (round(math.sqrt(m / kdrag), 1), "left out g"), (round(vt * 2, 1), "doubled"), (round(vt * math.sqrt(g), 1), "multiplied by g twice")],
        1, "m s⁻¹", skill="rearrange formula", topic="physics – mechanics",
        solution=f"At terminal speed kv² = mg → v = √(mg/k) = √({m}×9.8/{kdrag}) = {vt:.1f} m s⁻¹.",
        shortcut="mg/k first, then a square root you can bracket between two perfect squares.",
        recompute="math.sqrt(data['m']*data['g']/data['k'])"))
    u.questions.append(text_q(rng, "If the mass of the pod were four times as large (same k), its terminal speed would be",
        "twice as large.", [("four times as large.", "forgot the square root"), ("sixteen times as large.", "squared instead of rooting"), ("unchanged.", "terminal speed depends on mass here")],
        skill="rearrange formula", topic="physics – mechanics",
        solution="v ∝ √m, so ×4 in mass gives ×2 in speed.", shortcut="Square root of 4 is 2."))
    return u


def gen_two_panel(rng, out, style):
    setup(style); nrng = _np(rng)
    map_ = np.arange(60, 181, 10)
    gfr = 125 / (1 + np.exp(-(map_ - 72) / 6)) * (1 + 0.0008 * (map_ - 100)) * (1 + nrng.normal(0, 0.01, map_.size))
    uo = np.clip(0.4 + 0.045 * (map_ - 80), 0.1, None) * (1 + nrng.normal(0, 0.03, map_.size))
    fig, axs = new_fig(7.2, 2.8, ncols=2)
    axs[0].plot(map_, gfr, **series(0, points=True)); axs[0].set_ylim(0, 160)
    axis_titles(axs[0], "mean arterial pressure (mm Hg)", "GFR (mL min⁻¹)")
    axs[1].plot(map_, uo, **series(1, points=True)); axs[1].set_ylim(0, 6)
    axis_titles(axs[1], "mean arterial pressure (mm Hg)", "urine flow (mL min⁻¹)")
    for a, l in zip(axs, "ab"):
        a.set_title(f"({l})", fontsize=9, loc="left")
    f1 = os.path.join(out, "figure1.png"); iss = save(fig, f1, "Figure 1")
    data = {"map": map_.tolist(), "gfr": gfr.tolist(), "uo": uo.tolist()}
    u = Unit("two_panel", "Pressure natriuresis in a perfused kidney", "biology – physiology",
             "An isolated dog kidney was perfused at different mean arterial pressures. Figure 1 shows (a) the glomerular filtration rate (GFR) and "
             "(b) the rate of urine flow. The fraction of filtrate excreted is urine flow ÷ GFR.", figures=[(f1, "Figure 1")],
             data=data, render_issues=iss, style=style)
    i = list(map_).index(rng.choice([140, 160]))
    frac = 100 * uo[i] / gfr[i]
    u.questions.append(numeric_q(f"At a mean arterial pressure of {map_[i]} mm Hg, the percentage of the filtrate that is excreted is closest to",
        round(frac, 1), [(round(100 * gfr[i] / uo[i] / 100, 1), "divided GFR by urine flow"), (round(uo[i], 1), "gave urine flow in mL min⁻¹"), (round(frac * 10, 1), "slipped a factor of 10"),
             (round(100 * uo[i] / map_[i], 1), "divided by the pressure instead of the GFR"), (round(frac / 2, 1), "halved"), (round(frac / 10, 1), "slipped a factor of 10")],
        1, "%", gap=0.2, skill="unit conversion", topic="biology – physiology",
        solution=f"Urine flow ≈ {uo[i]:.1f} mL min⁻¹ (b), GFR ≈ {gfr[i]:.0f} mL min⁻¹ (a): {uo[i]:.1f}/{gfr[i]:.0f} × 100 ≈ {frac:.1f} %.",
        shortcut="A few mL out of ~125 mL is a few per cent.",
        recompute=f"100*data['uo'][{i}]/data['gfr'][{i}]"))
    u.questions.append(text_q(rng, "Between 100 and 180 mm Hg, which one of the following is most strongly suggested by Figure 1?",
        "Urine flow rises mainly because less of the filtrate is reabsorbed.",
        [("Urine flow rises because GFR rises in proportion to pressure.", "GFR is nearly constant over this range (a)"),
         ("The kidney stops filtering blood at pressures above 160 mm Hg.", "GFR stays high"),
         ("Urine flow and GFR are both independent of the arterial pressure.", "urine flow clearly rises (b)")],
        skill="inference/assumption", topic="biology – physiology",
        solution="Panel (a) is flat (autoregulation) while (b) rises steeply: the excreted fraction increases.",
        shortcut="Compare shapes: flat (a), rising (b)."))
    u.questions.append(text_q(rng, "Below about 80 mm Hg, GFR",
        "falls steeply as pressure falls.", [("rises steeply as pressure falls.", "reads the curve backwards"), ("stays constant as pressure falls.", "autoregulation fails below the plateau"),
                                            ("is equal to the flow of urine.", "the two are different by two orders of magnitude")],
        skill="trend/compare", topic="biology – physiology",
        solution="The left end of panel (a) drops sharply below ~80 mm Hg.", shortcut="Look at the left edge of (a)."))
    return u
