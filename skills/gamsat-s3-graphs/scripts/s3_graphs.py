"""Graph-type Section 3 generators. Each gen_*(rng, out, style) builds data from a model, draws it in ACER style,
and writes questions whose keys are computed from the same data (with a `recompute` expression for selfcheck)."""
import math, os
import numpy as np
from gamsat_style import setup, new_fig, axis_titles, marks, series, markers, save
from unit import Unit, text_q, sci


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
    ax.set_xlim(0, 40); ax.set_ylim(0, 100); marks(ax.xaxis, 5); marks(ax.yaxis, 10)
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
             f"The line is a model of the elimination. For a first-order process the concentration C at time t is",
             formulas=["C = C₀ e^(–kt)    and    t½ = 0.693 / k"], figures=[(f1, "Figure 1")], data=data, render_issues=iss, style=style)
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
    return u


def gen_bar_errors(rng, out, style):
    setup(style); nrng = _np(rng)
    groups = ["control", "low dose", "high dose"]; conds = ["normal diet", "high-salt diet"]
    base = rng.uniform(95, 110)
    means = np.array([[base, base + 22], [base - 6, base + 17], [base - 18, base + 11]]) + nrng.normal(0, 1.5, (3, 2))
    se = np.abs(nrng.normal(3.5, 0.8, (3, 2)))
    fig, ax = new_fig(); w = 0.36; xs = np.arange(3)
    fills = ["#a6a6a6", "white"]  # the lower halves of the error bars would vanish on black
    for j in range(2):
        ax.bar(xs + (j - 0.5) * w, means[:, j], w, yerr=se[:, j], capsize=2, color=fills[j], edgecolor="black", linewidth=0.6,
               error_kw={"elinewidth": 0.6, "capthick": 0.6}, label=conds[j])
    ax.set_xticks(xs); ax.set_xticklabels(groups); ax.set_ylim(0, 180)
    axis_titles(ax, "treatment group (dose)", "systolic pressure (mm Hg)")
    ax.legend(loc="upper left", ncol=2)
    f1 = os.path.join(out, "figure1.png"); iss = save(fig, f1, "Figure 1")
    data = {"means": means.tolist(), "se": se.tolist(), "groups": groups, "conds": conds}
    u = Unit("bar_errors", "A new antihypertensive drug in rats", "biology – physiology",
             "Rats were fed a normal or a high-salt diet and given no drug (control), a low dose or a high dose of a new drug for four weeks. "
             "Figure 1 shows mean systolic blood pressure; error bars show ± one standard error (n = 8 per group).",
             figures=[(f1, "Figure 1")], data=data, render_issues=iss, style=style)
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
    ax.set_yticks(range(10, 31, 2)); ax2.set_yticks(range(4, 15))  # the gridlines fit both axes
    axis_titles(ax, "time of day (h)", "water temperature (°C)"); ax2.set_ylabel("dissolved oxygen (mg L⁻¹)")
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(True)
    h1, l1 = ax.get_legend_handles_labels(); h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, loc="upper left", fontsize=7.5)
    f1 = os.path.join(out, "figure1.png"); iss = save(fig, f1, "Figure 1")
    data = {"h": hours.tolist(), "T": T.tolist(), "O2": O2.tolist()}
    u = Unit("dual_axis", "Daily cycle in a weedy pond", "biology – ecology",
             "Water temperature and dissolved oxygen were logged every hour for one day in a shallow pond with dense pondweed (Figure 1).", figures=[(f1, "Figure 1")], data=data, render_issues=iss, style=style)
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
    ax.set_yscale("log"); ax.set_ylim(1e2, 10 ** (math.ceil(math.log10(max(map(max, N.values())))) + 1)); marks(ax.yaxis, None); ax.set_xlim(0, 360); ax.set_xticks(range(0, 361, 60))
    axis_titles(ax, "time (min)", "viable cells (cells mL⁻¹)"); ax.legend(loc="upper left")
    f1 = os.path.join(out, "figure1.png"); iss = save(fig, f1, "Figure 1")
    data = {"t": t.tolist(), "N": {k: v.tolist() for k, v in N.items()}, "td": td, "lag": lag}
    u = Unit("semilog_growth", "Growth of two soil bacteria", "biology – microbiology",
             "Two strains of a soil bacterium were inoculated into fresh broth at 1 × 10³ cells mL⁻¹ and counted every 30 minutes (Figure 1).",
             figures=[(f1, "Figure 1")], data=data, render_issues=iss, style=style)
    s = "strain P"
    return u


def gen_loglog_allometry(rng, out, style):
    setup(style); nrng = _np(rng)
    b = rng.choice([0.70, 0.75, 0.80]); a = rng.uniform(3.0, 4.0)
    M = 10 ** np.sort(nrng.uniform(-2, 3, 18)); B = a * M ** b * 10 ** nrng.normal(0, 0.06, M.size)
    fig, ax = new_fig()
    ax.loglog(M, B, linestyle="none", **markers(0))
    mm = np.array([1e-2, 1e3]); ax.loglog(mm, a * mm ** b, **series(1))
    ax.set_xlim(1e-2, 1e3); ax.set_ylim(1e-2, 1e4); marks(ax.yaxis, None)
    axis_titles(ax, "body mass (kg)", "resting metabolic rate (W)")
    f1 = os.path.join(out, "figure1.png"); iss = save(fig, f1, "Figure 1")
    data = {"M": M.tolist(), "B": B.tolist(), "a": a, "b": b}
    u = Unit("loglog_allometry", "Metabolic rate and body size in mammals", "biology – physiology",
             "Figure 1 shows the resting metabolic rate of 18 mammal species against body mass on logarithmic axes. "
             "The line is the best-fit relationship of the form", formulas=["B = a M^b"], figures=[(f1, "Figure 1")],
             data=data, render_issues=iss, style=style)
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
    return u


def _ph_weak_acid(Va, Ca, Cb, Ka, Vb):
    """pH after adding Vb: the charge balance gives Vb directly for each pH, so tabulate that and interpolate."""
    ph = np.linspace(0, 14, 14001)
    excess = 10 ** -ph - 10 ** (ph - 14)
    ph, excess = ph[excess > -0.9 * Cb], excess[excess > -0.9 * Cb]
    volume = Va * (Ca * Ka / (Ka + 10 ** -ph) - excess) / (Cb + excess)
    return np.interp(Vb, volume, ph)


INDICATORS = [("methyl orange", 3.1, 4.4), ("bromothymol blue", 6.0, 7.6), ("phenolphthalein", 8.2, 10.0), ("alizarin yellow", 10.1, 12.0)]


def gen_titration(rng, out, style):
    setup(style)
    acid, pKa = rng.choice([("lactic acid", 3.86), ("propanoic acid", 4.87), ("a substituted phenol", 7.2), ("benzoic acid", 4.20)])
    Ka = 10 ** -pKa; Va = 25.0; Cb = 0.100; Ca = round(rng.uniform(0.06, 0.14), 3)
    Veq = Ca * Va / Cb
    Vb = np.linspace(0, 2 * Veq if Veq < 25 else 45, 300); Vb = np.sort(np.concatenate([Vb, Veq + np.linspace(-0.5, 0.5, 101)])); pH = _ph_weak_acid(Va, Ca, Cb, Ka, Vb)
    phe = float(_ph_weak_acid(Va, Ca, Cb, Ka, Veq))  # not read from Vb: the curve is too steep there
    fig, ax = new_fig()
    ax.plot(Vb, pH, **series(0)); ax.set_ylim(0, 14); ax.set_xlim(0, Vb[-1])
    axis_titles(ax, "volume of NaOH added (mL)", "pH")
    f1 = os.path.join(out, "figure1.png"); iss = save(fig, f1, "Figure 1")
    data = {"Vb": Vb.tolist(), "pH": pH.tolist(), "Ca": Ca, "Va": Va, "Cb": Cb, "pKa": pKa, "Veq": Veq}
    u = Unit("titration", f"Titration of {acid}", "chemistry – acids and bases",
             f"A 25.0 mL sample of {acid} solution of unknown concentration was titrated with 0.100 mol L⁻¹ NaOH while the pH was recorded (Figure 1). "
             "For a weak acid HA:", formulas=["pH = pKa + log₁₀([A⁻]/[HA])        pKa = –log₁₀ Ka"],
             tables=[("Table 1 Indicators", ["indicator", "colour change pH range"], [[name, f"{lo} – {hi}"] for name, lo, hi in INDICATORS], "")],
             figures=[(f1, "Figure 1")], data=data, render_issues=iss, style=style)
    best = next(name for name, lo, hi in INDICATORS if lo <= phe <= hi)
    u.questions.append(text_q(rng, "The most suitable indicator for this titration is",
        best, [(name, f"its colour change (pH {lo} – {hi}) {'is over before' if hi < phe else 'begins only after'} the pH at equivalence, about {phe:.1f}") for name, lo, hi in INDICATORS if name != best],
        skill="apply rule", topic="chemistry – acids and bases",
        solution=f"The pH at equivalence ({Veq:.1f} mL) is about {phe:.1f}, which is inside the range of {best} only.",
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
    ax.set_xticks([]); ax.set_xlim(-0.4, 4.3); ax.set_ylim(min(P, 0) - 30, max(TS1, TS2) + 45); marks(ax.yaxis, 20)
    for x, lab in [(0.05, "X + Y"), (2, "intermediate"), (3.95, "Z")]:
        ax.annotate(lab, (x, dict(knots)[round(x)] if lab != "Z" else P), xytext=(0, -11), textcoords="offset points", ha="center", fontsize=8)
    axis_titles(ax, "reaction coordinate (progress)", "potential energy (kJ mol⁻¹)"); ax.legend(loc="upper center", ncol=2)
    f1 = os.path.join(out, "figure1.png"); iss = save(fig, f1, "Figure 1")
    data = {"R": R, "TS1": TS1, "I": I, "TS2": TS2, "P": P, "cat_scale": 0.6}
    u = Unit("energy_profile", "A two-step reaction with and without a catalyst", "chemistry – energetics",
             "Figure 1 shows the potential energy profile for the reaction X + Y → Z, which proceeds through an intermediate, with and without a catalyst. "
             "The rate-determining step is the step with the highest activation energy.", figures=[(f1, "Figure 1")], data=data, render_issues=iss, style=style)
    return u
