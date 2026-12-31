"""Can the values that a question needs be read off the figure closely enough to choose one option?

A reader is taken to be wrong by a fifth of the space between two marks for every value (on a log axis, by a tenth of a decade where the
marks between the decades are drawn). READS lists, for each question whose answer depends on such values, what is read and how the
answer follows from it. With all of these errors together, the key must still be the nearest option."""
import math, re
import numpy as np


def step(axis):
    """Reading error on an axis, in its own units, or in decades on a log axis."""
    lo, hi = sorted(axis.get_view_interval()); inside = lambda ticks: [t for t in ticks if lo - 1e-9 <= t <= hi + 1e-9]
    marks, small = inside(axis.get_majorticklocs()), inside(axis.get_minorticklocs())
    if len(marks) < 2:
        return 0
    if axis.get_scale() == "log":
        return 0.1 if small else 0.2 * math.log10(marks[1] / marks[0])
    return 0.2 * min(np.diff(sorted({*marks, *small})))


def reads(t, d, stem, x, y, y2):
    """(function of the readings, the true readings, their errors), or None if nothing is read off the figure. x, y, y2: reading errors."""
    has = lambda p: re.search(p, stem)
    if t == "multiseries_line":
        at = lambda T, p: float(np.interp(p, d["P"], d["sat"][T]))
        if k := has(r"pressures of (\d+) kPa and (\d+) kPa do not change"):
            hi, lo = int(k[1]), int(k[2]); return lambda a, b, c, e: (a - b) / (c - e), [at("5", hi), at("5", lo), at("25", hi), at("25", lo)], [y] * 4
        if k := has(r"blood has at (\d+) kPa"):
            cold, P = d["sat"]["5"][:120], d["P"][:120]; return lambda s, e: float(np.interp(s, cold, P)) + e, [at("25", int(k[1])), 0], [y, x]
    if t == "decay_points":  # the time for two halvings gives the half-life
        h, C0 = d["thalf"], d["C0"]
        if has("How long does a single"): return lambda T: T / 2 * math.log2(d["q"]), [2 * h], [x]
        if has("extra time"): return lambda T: T / 2, [2 * h], [x]
        if has("kidneys have stopped working, the half-life"): return lambda T: T / 2 / (1 - d["f"]), [2 * h], [x]
        if k := has(r"again every ([\d.]+) h"): return lambda T, C: C * (1 + 0.5 ** (float(k[1]) / (T / 2))), [2 * h, C0], [x, y]
    if t == "spectrum":
        wl, X, Y, c = np.array(d["wl"]), np.array(d["epsX"]), np.array(d["epsY"]), d["c"]; i, j = d["ix"], d["iy"]
        if has("almost constant at a wavelength"): return lambda w: w, [d["cross"]], [x]
        if has("until half of the X"): return lambda a, b: (a + b) / 2, [X[i] * c, Y[i] * c], [y, y]
        if has("The ratio of the concentration"):
            f = lambda *r: (lambda s: s[0] / s[1])(np.linalg.solve(np.array(r).reshape(2, 2), [d["A1"], d["A2"]])); return f, [X[i] * c, Y[i] * c, X[j] * c, Y[j] * c], [y, y if Y[i] * c > 0.01 else 0, y if X[j] * c > 0.01 else 0, y]
    if t == "titration":
        V = d["Veq"]
        if has("times \\[HA\\] when the volume"): return lambda v: v * d["r"] / (d["r"] + 1), [V], [x]
        if has("10 times"): return lambda p: p + 1, [d["pKa"]], [y]
    if t == "energy_profile":
        levels = [d[k] for k in ("R", "TS1", "I", "TS2", "P")]
        if has("uncatalysed reverse reaction"): return lambda r, a, i, b, p: max(a - i, b - p), levels, [y] * 5
        if has("lowers only the transition state"): return lambda r, a, i, b, p: abs((a - r) - (b - i)), levels, [y] * 5
    if t == "scatter_trend":
        f = lambda z: d["icpt"] + d["slope"] * z
        if k := has(r"loading of (\d+) N m⁻². A bird of the same"): return lambda a: a, [f(2 * int(k[1]))], [y]
        if has("increases by a factor"): return lambda a, b: a / b, [f(20), f(5)], [y, y]
    if t == "two_panel" and has("removes the control of GFR"):
        i, j = d["i"], d["j"]; return lambda a, b, u: a * d["map"][j] / 100 - (b - u), [d["gfr"][i], d["gfr"][j], d["uo"][j]], [y, y, y2]
    if t == "semilog_growth":
        P, Q = "strain P", "strain Q"; td, lag = d["td"], d["lag"]; decades = lambda s: (360 - lag[s]) / td[s] * math.log10(2)  # slope over the whole line
        double = lambda s, e: (360 - lag[s]) * math.log10(2) / (decades(s) + e)
        if has("8 times as many"): return lambda e: 3 * double(Q, e), [0], [y]
        if has("equal numbers of cells again"):
            def meet(a, b):
                p, q = double(P, a), double(Q, b); return (lag[P] / p - lag[Q] / q) / (1 / p - 1 / q)
            return meet, [0, 0], [y, y]
        if k := has(r"After (\d+) min, the share"):
            n = lambda s: (int(k[1]) - lag[s]) / td[s] * math.log10(2); return lambda e: 1 / (1 + 10 ** (n(Q) - n(P) + e)), [0], [y]
    if t == "loglog_allometry":  # the slope over the five decades of the line
        slope = lambda e: d["b"] + e / 5
        if k := has(r"has (\d+) times the mass"): return lambda e: int(k[1]) ** slope(e), [0], [y]
        if k := has(r"mass (\d+)M"): return lambda e: int(k[1]) ** (slope(e) - 1), [0], [y]
    if t == "dual_axis":
        if k := has(r"At (\d+):00, the oxygen in the water, as"): return lambda o, T: 100 * o * (31.6 + T) / 468, [d["O2"][int(k[1])], d["T"][int(k[1])]], [y2, y]
        if k := has(r"between (\d+):00 and (\d+):00 mainly"): p, q = int(k[1]), int(k[2]); return lambda a, b: (a - b) / (q - p), [d["O2"][p], d["O2"][q]], [y2, y2]
    if t == "dose_response":
        if k := has(r"of C were (\d) times"): return lambda a, b: 1 + int(k[1]) * (d["shift"] * 10 ** (b - a) - 1), [0, 0], [x, x]  # one EC₅₀ from each curve
    if t == "lineweaver_burk":  # the two intercepts of each line
        K, V, Ki, Vi = d["Km"], d["Vmax"], d["Ki"], d["Vi"]
        if k := has(r"runs at (\d+) %"): return lambda a: d["x"] / a, [1 / K], [x]
        if has("The rate with inhibitor, divided by"):  # from the two slopes, read off at 1/[S] = 4
            return (lambda a, b: (1 + d["s"]) / (b / a + d["s"]) if Vi == V else a / b), [K / V, Ki / Vi], [y / 4, y / 4]
    if t == "phase_diagram" and "tm" in str(d).lower() and "power" in d:
        T = d["t"]; m, W = d["mass"], d["power"] * 60 / 1000
        if k := has(r"W at (\d+) °C is poured"): return lambda a, b, c, Tm, Tb: 0.1 * (b - a) * (Tb - Tm) / ((c - b) * (int(k[1]) - Tm)), [*T[1:4], d["Tm"], d["Tb"]], [x, x, x, y, y]
        if k := has(r"that (\d+) % of the heater"): return lambda a, b: W * (b - a) / m * (1 - int(k[1]) / 100), T[1:3], [x, x]
        if k := has(r"(\d) times as powerful"): return lambda a, b: (b - a) / int(k[1]), [T[1], T[4]], [x, x]
    if t == "phase_diagram" and "xe" in d:
        if k := has(r"with (\d+) % \w is cooled slowly to just above"): return lambda e: 100 * (1 - int(k[1]) / e), [d["xe"]], [0.5 * x]  # the lowest point is on a gridline
        if has("begins to freeze at a certain"): return lambda z: z, [d["xe"] + (d["T"] - d["Te"]) * (100 - d["xe"]) / (d["Tb"] - d["Te"])], [x]
    return None


def doubtful(u, axes, number):
    """[(question number, true value, reading error of the answer, options)] where the reading error could lead to another option."""
    out, seen = [], []
    x, y = (step(axes[0].xaxis), step(axes[0].yaxis)) if axes else (0, 0); y2 = step(axes[1].yaxis) if len(axes) > 1 else 0
    for i, q in enumerate(u["questions"], 1):
        if q["key_value"] is None or not (found := reads(u["type"], u["data"], q["stem"], x, y, y2)):
            continue
        f, values, errors = found; true = f(*values); seen.append(re.sub(r"[\d.]+", "#", q["stem"])[:50])
        change = [[f(*(v + sign * e * (j == n) for j, (v, e) in enumerate(zip(values, errors)))) - true for sign in (1, -1)] for n in range(len(values))]
        up, down = (math.sqrt(sum(max(0, way * a, way * b) ** 2 for a, b in change)) for way in (1, -1))
        options = [number(o) for o in q["options"]]; key = options["ABCD".index(q["answer"])]
        if any(min(options, key=lambda o: abs(o - x_)) != key for x_ in (true + up, true - down)):
            out.append((i, true, max(up, down), q["options"]))
    return out, seen
