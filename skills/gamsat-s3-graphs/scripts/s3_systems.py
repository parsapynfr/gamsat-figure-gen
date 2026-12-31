"""Networks, invented rule systems and phase changes. Each type has several versions that test different concepts.
Network keys come from solving a small model of the diagram, not from typed answers."""
import itertools, math, os
import numpy as np
from gamsat_style import setup, new_fig, axis_titles, marks, patch, series, save
from s3_diagrams import _blank
from unit import Unit, numeric_q


# ---- networks ----

def respond(edges, clamp, cut=None):
    """Direction in which each node moves when the clamped nodes are pushed up (+1) or down (-1), or when one edge stops working.
    Linear steady state, solved for weak and strong links; None if the direction depends on the strength."""
    nodes = sorted({n for a, b, _ in edges for n in (a, b)}); at = {n: i for i, n in enumerate(nodes)}; seen = set()
    for gain in (0.2, 0.45, 0.7):
        M, c = np.eye(len(nodes)), np.zeros(len(nodes))
        for a, b, s in edges:
            if b in clamp:
                continue
            if cut and (a, b) == tuple(cut):
                c[at[b]] -= s
            else:
                M[at[b], at[a]] -= s * gain
        for n, v in clamp.items():
            c[at[n]] = v
        seen.add(tuple(0 if abs(x) < 1e-9 else int(math.copysign(1, x)) for x in np.linalg.solve(M, c)))
    return dict(zip(nodes, seen.pop())) if len(seen) == 1 else None


def _network_unit(out, style, title, topic, text, edges, draw, height=2.5):
    fig, ax = _blank(3.9, height); draw(ax)
    path = os.path.join(out, "figure1.png"); issues = save(fig, path, "Figure 1", kind="diagram")
    return Unit("flow_feedback", title, topic, text, figures=[(path, "Figure 1")], data={"edges": edges}, render_issues=issues, style=style)


def _boxes(ax, places, arrows, size=8):
    """Boxes at places {name: (x, y)} joined by arrows [(from, to, sign or None, curvature)]; dashed arrows inhibit."""
    boxes = {}
    for name, (x, y) in places.items():
        w = max(1.3, 0.155 * len(name) + 0.35)
        boxes[name] = patch(ax, "Rectangle", (x - w / 2, y - 0.27), w, 0.54, fc="white", ec="black", lw=0.9, zorder=3)
        ax.text(x, y, name, ha="center", va="center", fontsize=size, zorder=4)
    for a, b, s, rad in arrows:
        (xa, ya), (xb, yb) = places[a], places[b]
        ax.annotate("", xy=(xb, yb), xytext=(xa, ya), zorder=2, arrowprops=dict(arrowstyle="-|>", lw=1.0, facecolor="black", patchA=boxes[a], patchB=boxes[b], shrinkA=0, shrinkB=1,
                                                                             linestyle="--" if s == -1 else "-", connectionstyle=f"arc3,rad={rad}"))
        if s:
            x, y = (xa + xb) / 2 + rad / 2 * (yb - ya), (ya + yb) / 2 - rad / 2 * (xb - xa)
            ax.text(x, y, "(+)" if s > 0 else "(–)", ha="center", va="center", fontsize=8, zorder=5, bbox=dict(fc="white", ec="none", pad=0.6))
    xs, ys = zip(*places.values())
    ax.set_xlim(min(xs) - 1.5, max(xs) + 1.5); ax.set_ylim(min(ys) - 0.6, max(ys) + 0.6)


AXES = [
    dict(org="a coral-reef fish", stim="handling stress", top="brain centre", mid="anterior gland", gland="interrenal gland", H="cortisol", R1="CRF", R2="ACTH", side="P cells", S="peptide S"),
    dict(org="a freshwater snail", stim="lengthening day", top="cerebral ganglion", mid="neurohaemal lobe", gland="dorsal body", H="hormone D", R1="factor R", R2="factor T", side="Q cells", S="peptide Q"),
    dict(org="a desert lizard", stim="dehydration", top="hypothalamic centre", mid="neural lobe", gland="nasal salt gland", H="hormone N", R1="factor V", R2="factor W", side="K cells", S="peptide K"),
    dict(org="a cave salamander", stim="falling temperature", top="midbrain centre", mid="ventral gland", gland="neck gland", H="hormone M", R1="factor A", R2="factor B", side="L cells", S="peptide L"),
]


def hormone_axis(rng, out, style):
    c = rng.choice(AXES); H, R1, R2, S = c["H"], c["R1"], c["R2"], c["S"]; topic = "biology – endocrinology"
    edges = [(R1, R2, 1), (R2, H, 1), (H, S, 1), (S, H, -1), (H, R2, -1)]

    def draw(ax):
        B = {"stim": (2.2, 5.3), "top": (2.2, 4.2), "mid": (2.2, 2.9), "gland": (2.2, 1.6), "target": (2.2, 0.3), "side": (5.0, 1.6)}
        lab = {k: c.get(k, "target tissues") for k in B}; left, right = {}, {}
        for k, (x, y) in B.items():
            w = max(1.9 if k != "side" else 1.3, 0.13 * len(lab[k]) + 0.3)
            left[k], right[k] = x - w / 2, x + w / 2
            patch(ax, "Rectangle", (x - w / 2, y - 0.25), w, 0.5, fill=False, lw=0.9, ec="#999999" if k == "stim" else "black")  # not dashed: that means inhibition
            ax.text(x, y, lab[k], ha="center", va="center", fontsize=8)

        def arr(p, q, text=None, dashed=False, rad=0.0):
            ax.annotate("", xy=q, xytext=p, arrowprops=dict(arrowstyle="-|>", lw=1.0, facecolor="black", shrinkA=0, shrinkB=1, linestyle="--" if dashed else "-", connectionstyle=f"arc3,rad={rad}"))
            if text:
                ax.text((p[0] + q[0]) / 2 + 0.1, (p[1] + q[1]) / 2, text, fontsize=7.5, va="center")
        arr((2.2, 5.05), (2.2, 4.45), "(+)"); arr((2.2, 3.95), (2.2, 3.15), f"{R1} (+)"); arr((2.2, 2.65), (2.2, 1.85), f"{R2} (+)"); arr((2.2, 1.35), (2.2, 0.55), f"{H} (+)")
        arr((right["gland"], 1.7), (left["side"], 1.7)); ax.text(right["gland"] + 0.1, 1.93, f"{H} (+)", fontsize=7)
        arr((5.0, 1.35), (right["gland"], 1.45), dashed=True, rad=-0.2); ax.text(4.3, 0.95, f"{S} (–)", fontsize=7)
        arr((left["gland"], 1.6), (left["mid"], 2.9), dashed=True, rad=-0.5); ax.text(min(left["gland"], left["mid"]) - 0.65, 2.25, f"{H} (–)", fontsize=7, rotation=90, va="center")
        ax.set_xlim(-0.2, 6.0); ax.set_ylim(-0.1, 5.7)
    return _network_unit(out, style, f"Control of {H} in {c['org']}", topic, f"Figure 1 shows a proposed model for the control of {H} release in {c['org']}. Solid arrows show stimulation (+) and dashed arrows inhibition (–). "
                         f"In this model {H} acts back on the {c['mid']} only, not on the {c['top']}. Answer according to the model.", edges, draw, height=3.3)


def signal_cascade(rng, out, style):
    where, L, R, X, Y, T = rng.choice([("a yeast", "pheromone", "kinase A", "protein X", "factor Y", "protein T"), ("a plant root", "auxin", "kinase R", "repressor I", "factor F", "protein G"), ("a mouse liver cell", "ligand L", "kinase K", "protein B", "factor N", "protein Z")])
    edges = [(L, R, 1), (R, X, -1), (X, Y, -1), (Y, T, 1), (T, R, -1)]; topic = "biology – cell signalling"
    draw = lambda ax: _boxes(ax, {L: (0, 3), R: (2.9, 3), X: (5.8, 3), Y: (5.8, 0.6), T: (2.9, 0.6)}, [(a, b, s, 0) for a, b, s in edges])
    return _network_unit(out, style, "A signalling cascade", topic, f"Figure 1 shows a signalling pathway in {where}. Solid arrows show activation (+) and dashed arrows show inhibition (–). {T[0].upper() + T[1:]} acts back on {R}. Answer according to the model.", edges, draw)


def positive_feedback(rng, out, style):
    what, T, A, B, C, I = rng.choice([("clotting of the blood of a horseshoe crab", "toxin", "factor C", "factor B", "clot", "blocker P"), ("ripening of a tropical fruit", "bruising", "ethylene", "enzyme E", "sugar", "protein R"), ("an allergic reaction in a mouse", "allergen", "signal H", "signal K", "swelling", "protein D")])
    edges = [(T, A, 1), (A, B, 1), (B, A, 1), (B, C, 1), (C, I, 1), (I, A, -1)]; topic = "biology – physiology"
    draw = lambda ax: _boxes(ax, {T: (0, 3), A: (2.9, 3), B: (5.8, 3), C: (5.8, 0.6), I: (2.9, 0.6)}, [(T, A, 1, 0), (A, B, 1, -0.35), (B, A, 1, -0.35), (B, C, 1, 0), (C, I, 1, 0), (I, A, -1, 0)])
    return _network_unit(out, style, "Positive feedback with a brake", topic, f"Figure 1 is a model of {what}. Solid arrows show stimulation (+) and dashed arrows show inhibition (–). Where two routes lead to the same component, the route with fewer arrows has the greater effect. Answer according to the model.", edges, draw)


def food_web(rng, out, style):
    where, P, H, G, C, T = rng.choice([("a kelp forest", "kelp", "urchins", "abalone", "crabs", "octopuses"), ("a lake", "algae", "water fleas", "snails", "minnows", "pike"), ("a grassland", "grass", "voles", "locusts", "weasels", "owls")])
    pairs = [(P, H), (P, G), (H, C), (C, T)]; topic = "biology – ecology"
    edges = [e for a, b in pairs for e in ((a, b, 1), (b, a, -1))]
    draw = lambda ax: _boxes(ax, {P: (2.2, 0), H: (0.7, 1.4), G: (3.9, 1.4), C: (0.7, 2.8), T: (0.7, 4.2)}, [(a, b, None, 0) for a, b in pairs])
    return _network_unit(out, style, f"A food web in {where}", topic, f"Figure 1 is a simplified food web in {where}. Each arrow points from a food to the organism that eats it. Assume that numbers change only through the feeding links shown.", edges, draw, height=3.3)


def pathway(e2=1.0, e3=1.0, e4=1.0, drug=0.0, supply=0.0, sensitive=True, k=1.0):
    """Steady levels in S → A → B → P with a branch A → Q, where P (or a drug that imitates it) inhibits the first enzyme."""
    lo, hi, loss = 0.0, 50.0, 0.1
    def levels(p):
        A = 2 / (1 + (k * p if sensitive else 0) + drug) / (e2 + e4 + loss); B = e2 * A / (e3 + loss)
        return A, B, e3 * B / 0.5 + supply, e4 * A / 0.5
    for _ in range(80):
        p = (lo + hi) / 2
        lo, hi = (p, hi) if levels(p)[2] > p else (lo, p)
    return levels(p)


def enzyme_pathway(rng, out, style):
    where, S, A, B, P_, Q_ = rng.choice([("a soil bacterium", "threonine", "acid A", "acid B", "isoleucine", "pigment Q"), ("a yeast", "sugar S", "compound A", "compound B", "vitamin P", "alcohol Q"), ("a marine alga", "acetate", "lipid A", "lipid B", "sterol P", "pigment Q")])
    names = (A, B, P_, Q_); topic = "biology – biochemistry"

    def draw(ax):
        _boxes(ax, {S: (0, 3), A: (2.9, 3), B: (5.8, 3), P_: (5.8, 0.6), Q_: (2.9, 0.6)}, [(S, A, None, 0), (A, B, None, 0), (B, P_, None, 0), (A, Q_, None, 0)])
        for x, y, n in ((1.45, 3.25, 1), (4.35, 3.25, 2), (6.0, 1.8, 3), (2.7, 1.8, 4)):
            ax.text(x, y, f"E{n}", ha="center" if n < 3 else "left" if n == 3 else "right", va="center", fontsize=8)
        ax.plot([5.8, 5.8, 1.45, 1.45], [0.33, -0.1, -0.1, 2.8], color="black", lw=1.0, ls="--")
        ax.annotate("", xy=(1.45, 2.95), xytext=(1.45, 2.8), arrowprops=dict(arrowstyle="-|>", lw=1.0, facecolor="black", shrinkA=0, shrinkB=0))
        ax.text(1.3, 1.5, "(–)", ha="right", va="center", fontsize=8); ax.set_ylim(-0.4, 3.6)
    fig, ax = _blank(3.9, 2.6); draw(ax)
    path = os.path.join(out, "figure1.png"); issues = save(fig, path, "Figure 1", kind="diagram")
    u = Unit("flow_feedback", "End-product inhibition", topic, f"Figure 1 shows how {where} makes {P_} and {Q_}. E1 to E4 are enzymes. The dashed arrow shows that {P_} inhibits E1. The supply of {S} is constant, and unused compounds are slowly lost from the cell. Answer according to the model.",
             figures=[(path, "Figure 1")], data={"names": names}, render_issues=issues, style=style)
    return u


FLOW = {f.__name__: f for f in (hormone_axis, signal_cascade, positive_feedback, food_web, enzyme_pathway)}


def gen_flow_feedback(rng, out, style, variant=None):
    setup(style)
    return FLOW[variant or rng.choice(list(FLOW))](rng, out, style)


# ---- rule systems: a notation or law is defined in the text and must be applied exactly ----

def longest_chain(n, branches):
    """Carbon atoms in the longest chain of a main chain of n carbons with straight branches [(position, length)]."""
    arms = [(1, 0), (n, 0), *branches]  # each free end: where it joins the main chain, and its distance from it
    return max(abs(p - q) + a + b + 1 for (p, a), (q, b) in itertools.combinations(arms, 2))


def _code(n, branches):
    return f"C{n}({','.join(f'{p}:{b}' for p, b in sorted(branches))})"


def alkane_code(rng, out, style):
    topic = "chemistry – organic structure"; mirror = lambda n, br: [(n + 1 - p, b) for p, b in br]
    while True:
        n = rng.choice([6, 7, 8]); br = sorted((p, rng.choice([1, 2])) for p in rng.sample(range(2, n), 2))
        if longest_chain(n, br) == n and [p for p, _ in br] < sorted(p for p, _ in mirror(n, br)):
            break
    m = n - 1; long = rng.choice([m - 1, m]); C = n + sum(b for _, b in br)
    text = ("A laboratory records branched alkanes with a shorthand code. The code Cn(a:b, …) means: a main chain of n carbon atoms, with a straight-chain branch of b carbon atoms attached to main-chain carbon a. Two rules apply: "
            "(1) the main chain must be the longest chain in the molecule; (2) the main chain is numbered from the end that gives the lower number at the first point of difference. For example, C4(2:1) is 2-methylbutane, C₅H₁₂. Every alkane has formula CₓH₂ₓ₊₂.")
    (p1, b1), (p2, b2) = br
    return Unit("rule_system", "A shorthand for branched alkanes", topic, text, data={"n": n, "branches": br, "C": C, "over": [m, 3, long]}, style=style)


def fragments(length, cuts, circular=False):
    cuts = sorted(cuts); inner = [b - a for a, b in zip(cuts, cuts[1:])]
    return sorted(inner + ([length - cuts[-1] + cuts[0]] if circular else [cuts[0], length - cuts[-1]]), reverse=True)


def restriction_map(rng, out, style):
    topic = "biology – molecular biology"; join = lambda sizes: ", ".join(map(str, sizes)) + " kb"
    while True:
        L = rng.choice([20, 24, 30, 36, 40]); sites = sorted(rng.sample(range(2, L - 1), rng.choice([3, 4]))); P = sorted(rng.sample(sites, 2)); Q = [s for s in sites if s not in P]
        every, onlyP, ring = fragments(L, sites), fragments(L, P), fragments(L, P, True)
        options = {join(ring), join(onlyP), join(sorted([P[0], L - P[0]], reverse=True)), join(sorted([P[1], L - P[1]], reverse=True))}
        if len(set(every)) == len(every) and min(every) >= 2 and len(options) == 4 and onlyP[0] - every[0] >= 3 and every[0] - every[1] >= 2 and abs(sites[-1] - every[0]) >= 3 and abs(L - every[0] - every[0]) >= 3:
            break
    show = lambda x: ", ".join(map(str, x))
    text = (f"A map code describes where restriction enzymes cut a DNA molecule. L{L}[P: 5, 9] means a linear molecule of {L} kilobases (kb) that enzyme P cuts 5 kb and 9 kb from the left end. "
            f"A code that starts with O describes a circular molecule, measured from a fixed starting point. Each enzyme cuts at all of its sites. A sample has the code L{L}[P: {show(P)}; Q: {show(Q)}].")
    return Unit("rule_system", "A code for restriction maps", topic, text, data={"L": L, "P": P, "Q": Q}, style=style)


def shell_rules(rng, out, style):
    topic = "chemistry – atomic structure"; extra, spins = rng.choice([(0, 3), (0, 4), (1, 2), (1, 3)])
    limit = "n – 1" if not extra else "n"; n = rng.choice([2, 3])
    text = (f"In an imaginary universe, electrons in atoms obey these rules. The shell number n is 1, 2, 3, … . For each n, l can be any whole number from 0 to {limit}. For each l, m can be any whole number from –l to +l. "
            f"Each combination of n, l and m is one orbital, and one orbital can hold up to {spins} electrons. Shells fill completely in order of n. In our universe l runs from 0 to n – 1 and an orbital holds 2 electrons.")
    return Unit("rule_system", "Electron shells in another universe", topic, text, data={"extra": extra, "spins": spins, "n": n}, style=style)


def fatty_acid_code(rng, out, style):
    topic = "chemistry – organic structure"
    while True:
        C, D, omega = rng.choice([16, 18, 20, 22]), rng.choice([2, 3, 4]), rng.choice([3, 6, 7]); at = [C - omega - 3 * i for i in range(D)][::-1]
        if at[0] >= 4:
            break
    text = ("A code for straight-chain fatty acids gives the number of carbon atoms, the number of C=C double bonds and their positions. In C18:2(9,12) there are 18 carbons and two double bonds, which start at carbons 9 and 12. Carbon 1 is the carbon of the COOH group. "
            "Biologists also count from the other end (the CH₃ carbon is ω-1): an ω-k fatty acid has its last double bond starting k carbons from the CH₃ end, so C18:2(9,12) is ω-6. A fatty acid with no double bonds has the formula CₙH₂ₙO₂.")
    return Unit("rule_system", "A code for fatty acids", topic, text, data={"C": C, "at": at, "omega": omega}, style=style)


RULES = {f.__name__: f for f in (alkane_code, restriction_map, shell_rules, fatty_acid_code)}


def gen_rule_system(rng, out, style, variant=None):
    return RULES[variant or rng.choice(list(RULES))](rng, out, style)


# ---- phase changes ----

MATTER = "chemistry – states of matter"


def pressure_temperature(rng, out, style):
    Tt, Pt, Tc, Pc = rng.choice([160, 180, 200, 220, 240]), rng.choice([10, 20, 50, 200, 500]), rng.choice([90, 110, 130]), rng.choice([3000, 4000, 6000, 8000]); Tc += Tt
    lean = rng.choice([1, -1]) * rng.uniform(8, 14)  # kelvin by which the melting line has moved at the top of the figure
    warm, cold = np.linspace(Tt, Tc, 100), np.linspace(Tt - 45, Tt, 60); high = np.geomspace(Pt, 1e5, 80)
    fig, ax = new_fig()
    ax.plot(warm, Pt * (Pc / Pt) ** ((warm - Tt) / (Tc - Tt)), **series(0)); ax.plot(cold, Pt * np.exp(4.5 * (cold - Tt) / 45), **series(0)); ax.plot(Tt + lean * (high - Pt) / 1e5, high, **series(0))
    ax.set_yscale("log"); ax.set_ylim(1, 1e5); ax.set_xlim(Tt - 45, Tc + 60); marks(ax.xaxis, 40); marks(ax.yaxis, None); ax.plot([Tt, Tc], [Pt, Pc], "ko", ms=3.5)
    ax.annotate(f"triple point\n({Tt} K, {Pt} kPa)", (Tt, Pt), xytext=(7, -20), textcoords="offset points", fontsize=7.5)
    ax.annotate(f"critical point\n({Tc} K, {Pc} kPa)", (Tc, Pc), xytext=(0, 6), textcoords="offset points", fontsize=7.5, ha="center")
    ax.text(Tt - 36, 3000, "solid", fontsize=8.5); ax.text(Tt + 22, 3000, "liquid", fontsize=8.5); ax.text(Tc + 10, 60, "gas", fontsize=8.5)
    axis_titles(ax, "temperature (K)", "pressure (kPa)")
    path = os.path.join(out, "figure1.png"); issues = save(fig, path, "Figure 1")
    return Unit("phase_diagram", "Phase diagram of a refrigerant", MATTER, "Figure 1 is the phase diagram of compound R, a possible refrigerant. The pressure axis is logarithmic. Atmospheric pressure is about 100 kPa.", figures=[(path, "Figure 1")],
                data={"Tt": Tt, "Pt": Pt, "Tc": Tc, "Pc": Pc, "lean": lean}, render_issues=issues, style=style)


def heating_curve(rng, out, style):
    mass, power = rng.choice([(0.50, 200), (0.50, 250), (0.40, 200)]); Tm, Tb = rng.choice([(20, 80), (-10, 60), (30, 90), (10, 70)]); start = Tm - 40
    t = [0, 3, 3 + rng.choice([5, 6, 7])]; t += [t[2] + rng.choice([4, 5, 6])]; t += [t[3] + rng.choice([10, 12, 14])]; t += [t[4] + 2]
    T = [start, Tm, Tm, Tb, Tb, Tb + 35]
    fig, ax = new_fig(3.8, 2.6); ax.plot(t, T, **series(0)); ax.set_xlim(0, math.ceil(t[-1] / 5) * 5); ax.set_ylim(math.floor(start / 20) * 20, math.ceil(T[-1] / 20) * 20 + 10); ax.set_xticks(range(0, math.ceil(t[-1] / 5) * 5 + 1, 5)); ax.set_xticks(range(0, math.ceil(t[-1] / 5) * 5 + 1), minor=True); marks(ax.yaxis, 20)
    axis_titles(ax, "time (min)", "temperature (°C)"); path = os.path.join(out, "figure1.png"); issues = save(fig, path, "Figure 1")
    return Unit("phase_diagram", "Heating curve of substance W", MATTER, f"A {mass:.2f} kg sample of a pure solid, W, is heated in an insulated container by a {power} W heater at constant pressure. Figure 1 shows its temperature. Assume that all of the energy goes into W.", figures=[(path, "Figure 1")],
                data={"mass": mass, "power": power, "t": t, "Tm": Tm, "Tb": Tb}, render_issues=issues, style=style)


def eutectic(rng, out, style):
    a, b = rng.choice([("X", "Y"), ("M", "N")]); Ta, Tb = rng.choice([(320, 280), (300, 270), (340, 300)]); xe, Te = rng.choice([50, 60]), rng.choice([160, 180])
    x0 = rng.choice([20, 30]); left = lambda x: Ta + (Te - Ta) * x / xe; start = left(x0)
    T1 = Te + (start - Te) * rng.choice([0.4, 0.5]); T1 = round(T1 / 10) * 10; xl = (Ta - T1) * xe / (Ta - Te); fraction = 100 * x0 / xl
    fig, ax = new_fig(3.8, 2.7); ax.plot([0, xe, 100], [Ta, Te, Tb], **series(0)); ax.plot([0, 100], [Te, Te], **series(0))
    ax.set_xlim(0, 100); ax.set_ylim(100, Ta + 40); ax.set_yticks(range(100, Ta + 41, 20 if Ta < 300 else 40)); ax.set_xticks(range(0, 101, 10))
    ax.text(xe, (Ta + Te) / 2 + 25, "liquid", ha="center", fontsize=8.5); ax.text(4, Te + 14, f"liquid + solid {a}", fontsize=7.5); ax.text(98, Te + 7, f"liquid +\nsolid {b}", fontsize=7.5, ha="right"); ax.text(50, (100 + Te) / 2, f"solid {a} + solid {b}", ha="center", va="center", fontsize=8.5)
    axis_titles(ax, f"mass of {b} (%)", "temperature (°C)"); path = os.path.join(out, "figure1.png"); issues = save(fig, path, "Figure 1")
    n = lambda stem, value, wrongs, unit, skill, solution, shortcut, recompute: numeric_q(stem, value, wrongs, 0, unit, skill=skill, topic=MATTER, solution=solution, shortcut=shortcut, recompute=recompute)
    pool = [
        n(f"A mixture with {x0} % {b} is held at {T1} °C until nothing more changes. The liquid that remains contains a percentage of {b} closest to", xl, [(x0, "is the composition of the whole mixture"), (xe + (100 - xe) * (Tb - T1) / (Tb - Te) if T1 < Tb else 100, f"reads the line on the {b} side"), (100 - xl, f"gives the percentage of {a}"), (xl / 2, "reads halfway to the line"),
             (xe, "is the composition of the mixture with the lowest melting point")], "%", "read-off",
          f"Go across from {T1} °C to the sloping line on the {a} side: {xl:.0f} % {b}.", "Move horizontally to the liquid line.", f"(data['Ta'] - {T1}) * data['xe'] / (data['Ta'] - data['Te'])"),
        n(f"A mixture with {x0} % {b} is held at {T1} °C until nothing more changes. The solid is pure {a}. The percentage of the total mass that is liquid is closest to", fraction, [(100 - fraction, "gives the percentage that is solid"), (xl, f"gives the percentage of {b} in the liquid"), (x0, f"gives the percentage of {b} in the whole mixture"), (100, "ignores the solid"),
             (100 * x0 / xe, "uses the mixture with the lowest melting point")], "%", "rearrange formula",
          f"All of the {b} is in the liquid. In 100 g of mixture there are {x0} g of {b}, and the liquid is {xl:.0f} % {b}, so its mass is {x0} / {xl / 100:.2f} = {fraction:.0f} g.", f"Conserve {b}: it is found only in the liquid.", f"100 * {x0} / ((data['Ta'] - {T1}) * data['xe'] / (data['Ta'] - data['Te']))")]
    return Unit("phase_diagram", "Melting of a two-component mixture", MATTER, f"Figure 1 shows which phases are present in mixtures of two substances, {a} and {b}, at constant pressure. The solids do not dissolve in each other, so each solid that forms is pure.", figures=[(path, "Figure 1")],
                data={"Ta": Ta, "Tb": Tb, "Te": Te, "xe": xe}, render_issues=issues, style=style, questions=[rng.choice(pool)])


PHASE = {f.__name__: f for f in (pressure_temperature, heating_curve, eutectic)}


def gen_phase_diagram(rng, out, style, variant=None):
    setup(style)
    return PHASE[variant or rng.choice(list(PHASE))](rng, out, style)
