"""Independent answers for exam-level Section 3 questions: brute force, simulation, solved circuits and a hand-made table of
the molecules. Nothing here uses the generators' formulas. answers(unit) returns [(question number, expected answer)]."""
import cmath, itertools, math, re
import numpy as np

# acetyl groups gained, and stereocentres before and after mild oxidation: worked out by hand from the structures
MOLECULES = {"serotonin": (2, 0, 0), "ephedrine": (2, 2, 1), "salicylic acid": (1, 0, 0), "threonine": (2, 2, 1), "menthol": (1, 3, 2), "lactic acid": (1, 1, 0),
             "dopamine": (3, 0, 0), "citric acid": (1, 0, 0), "isoleucine": (1, 2, 2), "paracetamol": (1, 0, 0)}
ROM = ["I", "II", "III", "IV"]
number = lambda s: float(s)


def decay(d, doses, end, step=0.001):
    """Concentration after repeated doses, one small step at a time."""
    c, t, k, doses = 0.0, 0.0, math.log(2) / d["thalf"], sorted(doses)
    while t <= end + step / 2:
        while doses and t >= doses[0] - step / 2:
            c += d["C0"]; doses.pop(0)
        if t >= end - step / 2:
            break
        c -= c * k * step; t += step
    return c


def slide(th, mu, pull=0.0, g=9.8, length=5.0, steps=4000):
    """Speed at the bottom of a ramp and heat per unit of lost potential energy, in small steps."""
    v2 = heat = 0.0; ds = length / steps; s, c = math.sin(math.radians(th)), math.cos(math.radians(th))
    for _ in range(steps):
        v2 += 2 * (g * s - mu * g * c) * ds; heat += mu * g * c * ds
    return math.sqrt(v2), heat / (g * length * s)


def network(E, r, R1, R2, R3):
    """Potential difference across R2 | R3, by bisection on the node voltage."""
    lo, hi = 0.0, E
    for _ in range(80):
        v = (lo + hi) / 2; lo, hi = (v, hi) if (E - v) / (r + R1) > v / R2 + v / R3 else (lo, v)
    return v


def lens(f, total, first):
    """The other lens position between a fixed object and screen."""
    return max((x for x in np.arange(f + 0.001, total - f, 0.001)), key=lambda x: -abs(1 / x + 1 / (total - x) - 1 / f) - 9 * (abs(x - first) < 1))


def pieces(L, cuts, ring=False):
    line = [0] * L
    for i in range(L):
        line[i] = sum(c <= i for c in cuts)
    if ring:
        line = [0 if x == len(cuts) else x for x in line]
    return sorted((line.count(x) for x in set(line)), reverse=True)


def codes(text):
    L, P, Q = re.match(r"L(\d+)\[P: ([\d, ]+); Q: ([\d, ]+)\]", text).groups(); ints = lambda s: [int(x) for x in s.split(",")]
    return int(L), ints(P), ints(Q)


def statements(u):
    """Truth of the statements (I, II, III) that depend on a unit's data: [(question number, statement, in the key?, true?)]."""
    d, out = u["data"], []
    truth = {r"the rate falls to (half|a quarter) when half of the X": lambda k: 0.5 ** d["m"] == {"half": 0.5, "a quarter": 0.25}[k[1]], r"^X takes part in the slow step": lambda k: d["m"] >= 1, r"more sensitive to \[Y\] than to \[X\]": lambda k: d["n"] > d["m"],
             r"Solid R sinks in liquid R": lambda k: d["lean"] > 0, r"higher pressure raises the melting temperature": lambda k: d["lean"] > 0, r"The effect of compound I almost disappears": lambda k: d["Vi"] == d["Vmax"],
             r"take-off speed of ([\d.]+) m s⁻¹ takes off faster": lambda k: float(k[1]) > d["icpt"] + 15 * d["slope"], r"photosynthesis is at its fastest": lambda k: False}
    for i, q in enumerate(u["questions"], 1):
        key = re.findall(r"I+", q["options"]["ABCD".index(q["answer"])])
        for n, text in re.findall(r"\n(I+)\. ([^\n]+?) *(?=\n|$)", q["stem"]):
            out += [(i, text, n in key, bool(f(k))) for p, f in truth.items() if (k := re.search(p, text))]
    return out


def answers(u):
    d, t, out = u["data"], u["type"], []; text = u["text"] + " " + u["more"]
    def rule(pattern, value):
        for i, q in enumerate(u["questions"], 1):
            if m := re.search(pattern, q["stem"]):
                out.append((i, value(m, q)))
    options = lambda q, ok: (lambda good: good[0] if len(good) == 1 else f"{len(good)} options fit")([o for o in q["options"] if ok(o)])
    if t == "table_kinetics":
        R = d["rates"]; m, n = (math.log(R[1] / R[0], 2), math.log(R[2] / R[0], 2)); rate = lambda x, y: R[0] * (x / 0.1) ** m * (y / 0.1) ** n
        rule(r"\[X\] is (\d) times its value in experiment 1, and \[Y\] is 1/(\d)", lambda k, q: rate(0.1 * int(k[1]), 0.1 / int(k[2])) / R[0])
        rule("half of the X has been used. The rate", lambda k, q: rate(0.05, 0.15) / R[2])
    if t == "structures":
        M = [MOLECULES[n] for n in d["names"]]
        rule(r"relative molecular mass of molecule (\w+) by", lambda k, q: 42 * M[ROM.index(k[1])][0]); rule("In how many of the four", lambda k, q: sum(a < b for _, b, a in M)); rule(r"does molecule (\w+) have", lambda k, q: 2 ** M[ROM.index(k[1])][1])
        rule("most hydrogen atoms bonded", lambda k, q: ROM[max(range(4), key=lambda i: d["donors"][i] - M[i][0])])
    if t == "decay_points":
        h = d["thalf"]; q_ = int(re.search(r"C₀/(\d)", text)[1]); kidney = int(re.search(r"remove (\d+) %", text)[1]) / 100
        last = lambda c0: next(x for x in np.arange(0, 60, 0.005) if c0 * 0.5 ** (x / h) <= 1 / q_)
        rule("How long does a single", lambda k, q: last(1)); rule("Doubling the dose", lambda k, q: last(2) - last(1)); rule("kidneys have stopped working, the half-life", lambda k, q: h * 1 / (1 - kidney)); rule(r"again every ([\d.]+) h", lambda k, q: decay(d, [0, number(k[1])], number(k[1])))
    if t == "spectrum":
        wl, X, Y = (np.array(d[k]) for k in ("wl", "epsX", "epsY")); at = lambda w: list(wl).index(float(w)); mix = lambda i, x, y: (x * X[i] + y * Y[i]) * d["c"]
        rule("almost constant at a wavelength", lambda k, q: float(options(q, lambda o: abs(mix(at(2 * round(float(o.split()[0]) / 2)), 0.5, 0.5) / mix(at(2 * round(float(o.split()[0]) / 2)), 1, 0) - 1) < 0.2 and X[at(2 * round(float(o.split()[0]) / 2))] > 0.02 * X.max()).split()[0]))
        rule(r"Its absorbance at (\d+) nm is then", lambda k, q: mix(at(k[1]), 0.5, 0.5))
        rule(r"absorbance of ([\d.]+) at (\d+) nm and ([\d.]+) at (\d+)", lambda k, q: min(((a, b) for a in np.arange(0.1, 2.5, 0.02) for b in np.arange(0.1, 2.5, 0.02)), key=lambda z: abs(mix(at(k[2]), *z) - float(k[1])) + abs(mix(at(k[4]), *z) - float(k[3])))[0] / min(((a, b) for a in np.arange(0.1, 2.5, 0.02) for b in np.arange(0.1, 2.5, 0.02)), key=lambda z: abs(mix(at(k[2]), *z) - float(k[1])) + abs(mix(at(k[4]), *z) - float(k[3])))[1])
    if t == "titration":
        rule(r"\[A⁻\] is (\d) times", lambda k, q: next(v for v in np.arange(0.01, d["Veq"], 0.01) if v / (d["Veq"] - v) >= int(k[1])))
        rule("10 times", lambda k, q: next(d["pH"][i] for i, v in enumerate(d["Vb"]) if v >= d["Veq"] * 10 / 11))
    if t == "energy_profile":
        levels = [d[k] for k in ("R", "TS1", "I", "TS2", "P")]; hardest = lambda e: max(e[1] - e[0], e[3] - e[2])
        rule("uncatalysed reverse reaction", lambda k, q: hardest(levels[::-1]))
        def enough(k, q):
            i = 1 if k[1] == "first" else 3; e = levels[:]; x = 0
            while (e[1] - e[0] > e[3] - e[2]) == (i == 1) and e[1] - e[0] != e[3] - e[2]:
                e[i] -= 1; x += 1
            return x
        rule(r"lowers only the transition state of the (\w+) step", enough)
    if t == "free_body":
        s, c = math.sin(math.radians(d["th"])), math.cos(math.radians(d["th"]))
        rule("tangent of this angle", lambda k, q: math.tan(math.radians(next(x for x in np.arange(0.1, 60, 0.01) if math.sin(math.radians(x)) >= d["mu"] * math.cos(math.radians(x))))))
        rule("tension in the rope", lambda k, q: next(F for F in np.arange(0, 200, 0.01) if F - d["m"] * 9.8 * s - d["mu"] * d["m"] * 9.8 * c >= 0)); rule("turned into heat", lambda k, q: slide(d["th"], d["mu"])[1]); rule("speed of the crate at the bottom", lambda k, q: slide(d["th"], d["mu"])[0] / slide(d["th"], 0)[0])
    if t == "graph_options":
        a = lambda v, k=1: 9.8 - k * d["k"] * v * v / d["m"]
        rule(r"is ([\d.]+) of its terminal", lambda k, q: a(float(k[1]) * d["vt"])); rule(r"becomes (\d) times as large. At that", lambda k, q: abs(a(d["vt"], int(k[1]))))
    if t == "circuit":
        p = [d[k] for k in ("E", "r", "R1", "R2", "R3")]; V = network(*p); big, small = 1e9, 1e-9; E, r, R1, R2, R3 = p
        state = {"R₁ no longer conducts": (E, r, big, R2, R3), "R₂ no longer conducts": (E, r, R1, big, R3), "R₃ no longer conducts": (E, r, R1, R2, big), "R₁ has short-circuited": (E, r, small, R2, R3), "R₂ or R₃ has short-circuited": (E, r, R1, small, R3)}
        rule(r"one day it reads ([\d.]+) V", lambda k, q: options(q, lambda o: abs(network(*state[o.rstrip(".")]) - float(k[1])) < 0.06)); rule("power released in R₁ divided", lambda k, q: ((E - V) / (r + R1)) ** 2 * R1 / (V * V / R2)); rule("half of the emf", lambda k, q: next(x for x in np.arange(0.01, 50, 0.01) if network(E, r, R1, x, big) >= E / 2))
    if t == "ray_optics":
        f, x, v = d["f"], d["u"], d["v"]
        rule("same size as the object", lambda k, q: min(a + 1 / (1 / f - 1 / a) for a in np.arange(f + 0.5, 6 * f, 0.01))); rule("second position", lambda k, q: (lambda a: (x + v - a) / a)(lens(f, x + v, x))); rule("twice as tall", lambda k, q: min(np.arange(f + 0.01, 6 * f, 0.01), key=lambda a: abs(1 / (1 / f - 1 / a) / a - 2 * v / x)))
    if t == "scatter_trend":
        y = lambda z: d["icpt"] + d["slope"] * z; rule(r"loading of (\d+) N m⁻². A bird of the same", lambda k, q: y(int(k[1]) * 8 / 4)); rule("factor closest", lambda k, q: y(20) / y(5))
    if t == "multiseries_line":
        P, S = d["P"], d["sat"]; at = lambda T, p: float(np.interp(p, P, S[T])); rule(r"as at 5 °C. If the pressures of (\d+) kPa and (\d+)", lambda k, q: (at("5", int(k[1])) - at("5", int(k[2]))) / (at("25", int(k[1])) - at("25", int(k[2])))); rule(r"blood has at (\d+) kPa", lambda k, q: float(np.interp(at("25", int(k[1])), S["5"][:120], P[:120])))
    if t == "semilog_growth":
        td, lag = d["td"], d["lag"]; cells = lambda s, m: 2.0 ** (max(0, m - lag["strain " + s]) / td["strain " + s])
        rule("equal numbers of cells again", lambda k, q: next(m for m in np.arange(lag["strain P"] + 0.01, 360, 0.01) if cells("P", m) >= cells("Q", m))); rule("8 times as many", lambda k, q: next(m for m in np.arange(30, 900, 0.05) if cells("Q", m) >= 80) - next(m for m in np.arange(30, 900, 0.05) if cells("Q", m) >= 10)); rule(r"After (\d+) min, the share", lambda k, q: cells("P", int(k[1])) / (cells("P", int(k[1])) + cells("Q", int(k[1]))))
    if t == "loglog_allometry":
        B = lambda M: d["a"] * math.exp(d["b"] * math.log(M)); rule(r"has (\d+) times the mass", lambda k, q: B(int(k[1])) / B(1)); rule(r"mass (\d+)M", lambda k, q: B(int(k[1])) / int(k[1]) / B(1))
    if t == "dual_axis":
        rule(r"At (\d+):00, the oxygen in the water, as", lambda k, q: 100 * d["O2"][int(k[1])] / (468 / (31.6 + d["T"][int(k[1])]))); rule(r"between (\d+):00 and (\d+):00 mainly", lambda k, q: (d["O2"][int(k[1])] - d["O2"][int(k[2])]) / (int(k[2]) - int(k[1])))
    if t == "dose_response":
        rule(r"of C were (\d) times", lambda k, q: d["shift"] + (int(k[1]) - 1) * (d["shift"] - 1))
    if t == "lineweaver_burk":
        v = lambda V, K, s: V / (1 + K / s); rule(r"runs at (\d+) %", lambda k, q: next(s for s in np.arange(0.01, 60, 0.005) if v(1, d["Km"], s) >= int(k[1]) / 100)); rule(r"\[S\] is (equal|3 times)", lambda k, q: (lambda s: v(d["Vi"], d["Ki"], s) / v(d["Vmax"], d["Km"], s))(d["Km"] * (1 if k[1] == "equal" else 3)))
    if t == "rule_system" and "restriction" in u["title"]:
        L, P, Q = d["L"], d["P"], d["Q"]; ints = lambda s: [int(x) for x in s.split(", ")]
        rule(r"both enzymes gives pieces of ([\d, ]+) kb", lambda k, q: options(q, lambda o: "at" in o and pieces(L, [x for x in sorted(P + Q) if x != int(re.search(r"at (\d+)", o)[1])]) == ints(k[1])))
        rule(r"P alone gives ([\d, ]+) kb, Q alone gives ([\d, ]+) kb, and both together give ([\d, ]+) kb", lambda k, q: options(q, lambda o: (lambda n, a, b: [pieces(n, sorted(x)) for x in (a, b, a + b)])(*codes(o)) == [ints(k[i]) for i in (1, 2, 3)])); rule("different pieces that can be found", lambda k, q: len(list(itertools.combinations([0, L] + P + Q, 2))))
    if t == "rule_system" and "universe" in u["title"]:
        top, spin = 0 if "to n – 1. For" in u["text"] else 1, int(re.search(r"hold up to (\d)", u["text"])[1]); room = lambda n: sum(spin for l in range(n + top) for m in range(-l, l + 1)); rule("charge of 2", lambda k, q: room(1) + room(2) + 2); rule("outermost electrons in the third", lambda k, q: room(3))
        def formula(k, q):
            give, get = int(k[1]) - room(1) - room(2), room(1) + room(2) - int(k[2]); low = str.maketrans("₂₃", "23")
            return options(q, lambda o: (lambda m: int(m[1] or 1) * give == int(m[2] or 1) * get)(re.match(r"M(\d?)X(\d?)", o.translate(low))))
        rule(r"M has the atomic number (\d+), and element X has the atomic number (\d+)", formula)
    if t == "phase_diagram" and "heating" in u["title"].lower():
        m, W, T = d["mass"], d["power"], d["t"]; per = W * 60 / 1000
        rule(r"W at (\d+) °C is poured", lambda k, q: 0.1 * (per * (T[2] - T[1]) / m) / (per * (T[3] - T[2]) / m * (int(k[1]) - d["Tm"]) / (d["Tb"] - d["Tm"]))); rule(r"that (\d+) % of the heater", lambda k, q: per * (T[2] - T[1]) / m * (100 - int(k[1])) / 100); rule(r"(\d) times as powerful", lambda k, q: (T[4] - T[1]) / int(k[1]))
    if t == "phase_diagram" and "two-component" in u["title"]:
        def frozen(x0):  # freeze in small steps: A leaves as solid until the liquid reaches the lowest point
            solid, liquid = 0.0, 100.0
            while 100 * x0 / liquid < d["xe"]:
                solid += 0.01; liquid -= 0.01
            return solid
        rule(r"with (\d+) % \w is cooled slowly to just above", lambda k, q: frozen(int(k[1])))
        rule(r"with (\d+) % \w begins to freeze at a certain", lambda k, q: (lambda T: next(x for x in np.arange(d["xe"], 100, 0.01) if d["Te"] + (d["Tb"] - d["Te"]) * (x - d["xe"]) / (100 - d["xe"]) >= T))(np.interp(int(k[1]), [0, d["xe"]], [d["Ta"], d["Te"]])))
    if t == "punnett":
        rule("mate with one another at random. The fraction of their", lambda k, q: sum(p == q_ == "a" for p in "AAAAaa" for q_ in "AAAAaa") / 36)
        rule(r"After (\d) generations, the fraction", lambda k, q: 0.5 ** int(k[1])); rule("child of group O. The probability", lambda k, q: 0.5); rule("brother with the disorder", lambda k, q: 1 / 8); rule(r"1 in (\d+) males", lambda k, q: 1 / int(k[1]) ** 2)
        rule("Among their living offspring", lambda k, q: (lambda kids: sum(len(set(x)) == 2 for x in kids) / sum(x != "AA" for x in kids))([p + q_ for p in "AaAaaa" for q_ in "AaAaaa"])); rule("this lamb is a ewe", lambda k, q: (lambda g: sum(x == "HH" for x in g) / (sum(x == "HH" for x in g) + sum(x != "hh" for x in g)))(["HH", "Hh", "Hh", "hh"])); rule("affected Gg man has a son", lambda k, q: 0.25)
        if m := re.search(r"Only (\d+) %", text):
            p = int(m[1]) / 100; rule("first child of this healthy person", lambda k, q: (0.5 * (1 - p)) / (0.5 * (1 - p) + 0.5) * 0.5 * p)
        if "counts" in d:
            c = d["counts"]; k_ = list(c); new = (c[k_[2]] + c[k_[3]]) / sum(c.values()); rule(r"crossed. The fraction of their offspring that is", lambda k, q: (0.5 - new / 2) ** 2)
        if "selfed" not in d and len(d.get("cells", [])) >= 8 and len(d["cells"][0][0]) == 4:
            look = dict(map(tuple, d["cells"])); big = "".join(c for c in d["cells"][0][0][::2]).upper()
            see = lambda g: look.get(g) or next(p for h, p in look.items() if all((x in h) == (x in g) for x in big))
            def offspring(g, h):
                kids = {}
                for a, b, c, e in itertools.product(g[:2], h[:2], g[2:], h[2:]):
                    x = see("".join(sorted(a + b)) + "".join(sorted(c + e))); kids[x] = kids.get(x, 0) + 1
                return kids
            def parents(k, q):
                want = {(b or c).strip("()"): int(a) for a, b, c in re.findall(r"(\d+) (?:(\([^)]*\))|([a-z][a-z ]*?))(?= :|$)", k[3])}
                return options(q, lambda o: (lambda g, h: sorted((see(g), see(h))) == sorted((k[1], k[2])) and (lambda kids: kids.keys() == want.keys() and len({kids[x] / want[x] for x in want}) == 1)(offspring(g, h)))(*re.match(r"(\w+) and (\w+)", o).groups()))
            rule(r"both parents are ((.+?))\. Their many offspring are in the ratio (.+?)\. The", parents)
            rule(r"one parent is (.+?) and the other is (.+?)\. Their many offspring are in the ratio (.+?)\. The", parents)
            cells = d["cells"]; low = big[0].lower() * 2 + big[1].lower() * 2
            rule(r"in Figure 1 that are (.+?) are chosen at random. The probability that both", lambda k, q: (sum(p == k[1] and len(set(g)) == 4 for g, p in cells) / sum(p == k[1] for g, p in cells)) ** 2); rule(r"different genotypes among the offspring in Figure 1 that are (.+?) is", lambda k, q: len({g for g, p in cells if p == k[1]}))
            rule(r"in Figure 1 that are (.+?) is used in a test cross", lambda k, q: sum(p == k[1] and len(offspring(g, low)) == 1 for g, p in cells) / sum(p == k[1] for g, p in cells))
    if t == "pedigree":
        rule("known to be a carrier", lambda k, q: sum("a" in g and g != "aa" for g in ("AA", "Aa", "aA")) / 3 / 4); rule("unaffected man. The probability that the child is an affected boy", lambda k, q: 1 / 8)
    return out
