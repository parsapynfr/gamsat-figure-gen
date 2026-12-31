"""More graph-type generators: enzyme kinetics, dose–response, spectra, graph options, two-panel."""
import math, os
import numpy as np
from gamsat_style import setup, new_fig, axis_titles, marks, series, markers, save
from unit import Question, Unit
from s3_graphs import _np


def gen_lineweaver_burk(rng, out, style):
    setup(style); nrng = _np(rng)
    Vmax = rng.choice([40, 50, 64, 80]); Km = rng.choice([0.5, 0.8, 1.2, 2.0])
    itype = rng.choice(["competitive", "non-competitive"]); f = rng.choice([2.0, 2.5])
    S = np.array([0.25, 0.4, 0.6, 1.0, 2.0, 4.0])
    Vi, Ki = (Vmax, Km * f) if itype == "competitive" else (Vmax / f, Km)
    v0 = Vmax * S / (Km + S) * (1 + nrng.normal(0, 0.02, S.size)); v1 = Vi * S / (Ki + S) * (1 + nrng.normal(0, 0.02, S.size))
    fig, ax = new_fig()
    xs = np.linspace(-1 / min(Km, Ki) * 1.2, 4.4, 50)
    for i, (v, V, K, lab) in enumerate([(v0, Vmax, Km, "no inhibitor"), (v1, Vi, Ki, "with inhibitor I")]):
        ax.plot(1 / S, 1 / v, linestyle="none", **markers(i), label=lab)
        ax.plot(xs, K / V * xs + 1 / V, **series(i))
    ax.axhline(0, color="black", lw=0.6); ax.axvline(0, color="black", lw=0.6)
    ax.set_xlim(xs[0], 4.4); ax.set_ylim(0, 1.15 * ax.get_ylim()[1])
    big = 0.05 if ax.get_ylim()[1] < 0.3 else 0.1; marks(ax.xaxis, 1, 0.25); marks(ax.yaxis, big, big / 5)
    axis_titles(ax, "1/[S] (L mmol⁻¹)", "1/v (min µmol⁻¹)"); ax.legend(loc="upper left", bbox_to_anchor=(xs[0] / (xs[0] - 4.4), 1))
    f1 = os.path.join(out, "figure1.png"); iss = save(fig, f1, "Figure 1")
    data = {"S": S.tolist(), "v0": v0.tolist(), "v1": v1.tolist(), "Vmax": Vmax, "Km": Km, "Vi": Vi, "Ki": Ki, "type": itype}
    u = Unit("lineweaver_burk", "Inhibition of a bacterial phosphatase", "biology – biochemistry",
             "The initial rate v of a bacterial phosphatase was measured at several substrate concentrations [S], with and without compound I. "
             "Figure 1 plots 1/v against 1/[S]. The vertical line inside the graph marks 1/[S] = 0. For an enzyme obeying Michaelis–Menten kinetics:",
             formulas=["v = Vmax [S] / (Km + [S])", "1/v = (Km/Vmax)(1/[S]) + 1/Vmax"], figures=[(f1, "Figure 1")],
             data=data, render_issues=iss, style=style)
    return u


def gen_dose_response(rng, out, style):
    setup(style)
    ec50A = rng.choice([3e-8, 1e-7, 3e-7]); ec50B = ec50A * rng.choice([3, 300]); effB = rng.choice([0.6, 0.8])
    shift = rng.choice([30, 100])
    d = np.logspace(-9, -2, 300)
    R = lambda e, emax: 100 * emax * d / (e + d)
    fig, ax = new_fig()
    curves = [("agonist A", R(ec50A, 1)), ("agonist B", R(ec50B, effB)), ("A + antagonist C", R(ec50A * shift, 1))]
    for i, (lab, y) in enumerate(curves):
        ax.semilogx(d, y, **series(i), label=lab)
    ax.set_ylim(0, 170); ax.set_yticks([0, 50, 100]); ax.set_yticks(range(10, 100, 10), minor=True); ax.set_xlim(1e-9, 1e-2); marks(ax.xaxis, None)  # wide enough for every curve to level off
    axis_titles(ax, "drug concentration (mol L⁻¹)", "response\n(% of maximum of A)"); ax.legend(loc="upper left")
    f1 = os.path.join(out, "figure1.png"); iss = save(fig, f1, "Figure 1")
    data = {"ec50A": ec50A, "ec50B": ec50B, "effB": effB, "shift": shift}
    u = Unit("dose_response", "Contraction of isolated airway smooth muscle", "biology – pharmacology",
             "Strips of airway smooth muscle were exposed to increasing concentrations of two agonists, A and B, and to A in the presence of a fixed "
             "concentration of antagonist C. Figure 1 shows the contraction as a percentage of the maximum produced by A. "
             "EC₅₀ is the concentration that produces half of that drug's own maximum response.", figures=[(f1, "Figure 1")],
             data=data, render_issues=iss, style=style)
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
    ax.set_xlim(350, 750); ax.set_ylim(0, 1.4 * c * max(epsX.max(), epsY.max())); marks(ax.xaxis, 50)
    axis_titles(ax, "wavelength (nm)", "absorbance"); ax.legend(loc="upper right")
    f1 = os.path.join(out, "figure1.png"); iss = save(fig, f1, "Figure 1")
    data = {"wl": wl.tolist(), "epsX": epsX.tolist(), "epsY": epsY.tolist(), "c": c, "l": 1.0}
    u = Unit("spectrum", "Pigments from a marine alga", "chemistry – spectroscopy",
             "Two pigments, X and Y, were extracted from a red alga. Figure 1 shows the absorbance of separate 5.0 × 10⁻⁵ mol L⁻¹ solutions of each "
             "pigment in a 1.00 cm cell. Absorbance A obeys the Beer–Lambert law, and the absorbances of a mixture add:",
             formulas=["A = ε c l      (ε: molar absorption coefficient, c: concentration, l: path length)"], figures=[(f1, "Figure 1")],
             data=data, render_issues=iss, style=style)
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
        ax.plot(t, shapes[key], **series(0)); ax.set_ylim(0, vt * 1.6); ax.set_xlim(0, 12.5); ax.set_xticks([]); ax.set_yticks([])
        axis_titles(ax, "time (s)", "speed (m s⁻¹)")
        p = os.path.join(out, f"option_{L}.png"); iss += save(fig, p); paths.append(p)
    data = {"m": m, "k": kdrag, "g": g, "vt": vt, "order": order}
    u = Unit("graph_options", "A falling seed pod", "physics – mechanics",
             f"A seed pod of mass {m} kg falls from rest from a tall tree. Air resistance acts upward with a force proportional to the square of its speed,",
             formulas=[f"F_drag = k v²     with k = {kdrag} kg m⁻¹ and g = 9.8 m s⁻²"], data=data, render_issues=iss, style=style)
    reasons = {"linear": "speed rising steadily for ever ignores drag", "overshoot": "speed cannot exceed terminal speed in a steady fall from rest", "decay": "the pod starts from rest, so speed cannot start high"}
    u.questions.append(Question("The graph that best represents the speed of the seed pod against time, while the pod stays closed, is", list("ABCD"), "ABCD"[order.index("correct")], "match graph", "physics – mechanics",
        "Speed rises with initial slope g, then levels off at terminal speed as drag approaches weight; it never overshoots or falls.", "Start slope = g, end flat, no bumps.",
        {L: reasons[key] for L, key in zip("ABCD", order) if key != "correct"}, option_images=paths))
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
             "An isolated dog kidney was perfused with an artificial fluid at different mean arterial pressures. Figure 1 shows (a) the glomerular filtration rate (GFR) and "
             "(b) the rate of urine flow. The fraction of filtrate excreted is urine flow ÷ GFR.", figures=[(f1, "Figure 1")],
             data=data, render_issues=iss, style=style)
    return u
