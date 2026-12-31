"""Exam-level questions. Each function takes a finished unit, adds what the new questions need to its text or tables, and
returns the questions. Keys are computed from u.data: numbers through an expression that selfcheck.py evaluates again,
and lists of statements (I, II, III) through the truth of each statement.

What makes them exam level (see references/style-guide.md, "Difficulty"): a rule applied to a new case, a changed
condition, a cause worked out from its result, rival explanations tested against data, ratios without absolute numbers.
"""
import itertools, math
import numpy as np
import unit
from unit import SUP, numeric_q, sci, text_q

SETS = [(0,), (1,), (2,), (0, 1), (0, 2), (1, 2), (0, 1, 2)]
NAMES = {1: "{} only", 2: "{} and {} only", 3: "{}, {} and {}"}


class Ask:
    """Question builders that share a unit, its topic and the random generator."""

    def __init__(self, rng, u, topic=None):
        self.rng, self.u, self.topic = rng, u, topic or u.topic

    def num(self, stem, expr, wrongs, dp, unit_, solution, shortcut, skill="rearrange formula", **kw):
        value = float(eval(expr, {"data": self.u.data, "np": np, "math": math}))
        return numeric_q(stem, value, wrongs, dp, unit_, skill=skill, topic=self.topic, solution=solution, shortcut=shortcut, recompute=expr, **kw)

    def text(self, stem, key, wrongs, solution, shortcut, skill="inference/assumption", **kw):
        return text_q(self.rng, stem, key, wrongs, skill=skill, topic=self.topic, solution=solution, shortcut=shortcut, **kw)

    def which(self, stem, pool, solution, shortcut, skill="inference/assumption"):
        """Three statements from pool [(text, true?, why)], and four lists of them as options in the usual order.
        The letter of the key is drawn first, then a list that can stand there, then the statements that make it true."""
        yes, no = ([s for s in pool if bool(s[1]) == ok] for ok in (True, False)); can = [s for s in SETS if len(s) <= len(yes) and 3 - len(s) <= len(no)]
        rank = unit.position.choice([n for n in range(4) if any(n <= SETS.index(s) <= n + 3 for s in can)])
        key = self.rng.choice([s for s in can if rank <= SETS.index(s) <= rank + 3]); at = SETS.index(key)
        yes, no = iter(self.rng.sample(yes, len(yes))), iter(self.rng.sample(no, len(no))); three = [next(yes) if i in key else next(no) for i in range(3)]
        options = sorted(self.rng.sample(SETS[:at], rank) + [key] + self.rng.sample(SETS[at + 1:], 3 - rank), key=SETS.index)
        show = lambda s: NAMES[len(s)].format(*(("I", "II", "III")[i] for i in s))
        def fault(s):
            i = next(i for i in range(3) if (i in s) != (i in key))
            return f"{'includes' if i in s else 'leaves out'} {('I', 'II', 'III')[i]}: {three[i][2]}"
        answer = "ABCD"[options.index(key)]
        why = {"ABCD"[i]: fault(s) for i, s in enumerate(options) if s != key}
        lines = "".join(f"  \n{n}. {t}" for n, (t, _, _) in zip(("I", "II", "III"), three))
        return unit.Question(f"{stem}{lines}", [show(s) for s in options], answer, skill=skill, topic=self.topic, shortcut=shortcut, why_wrong=why,
                             solution=" ".join(f"{n} is {'true' if ok else 'false'}: {w}." for n, (_, ok, w) in zip(("I", "II", "III"), three)) + (" " + solution if solution else ""))


def fits(key, others):
    """The right option must not stand out by its length."""
    return len(key) <= max(20, 1.1 * max(map(len, others)))


def asked(questions):
    """Leaves out the questions that this unit's data do not support."""
    return [q for q in questions if q]


def choose(rng, pool, easy, keep_order=False):
    """Four questions from the pool. At most one is an easier one that came with the unit, as the way in, unless there are too few new ones,
    and one or two have a number as the answer (about a quarter of the published questions do), unless too few have not."""
    new = [q for q in pool if q not in easy]; old = [q for q in pool if q in easy]; numbers = rng.choice([1, 1, 2]); chosen = []
    old = rng.sample(old, min(len(old), max(1, 4 - len(new)))); is_number = lambda q: q.key_value is not None
    for q in old + rng.sample(new, len(new)):
        if len(chosen) < 4 and not (is_number(q) and q not in old and sum(map(is_number, chosen)) >= numbers):
            chosen.append(q)
    chosen += [q for q in new if q not in chosen][:4 - len(chosen)]
    return [q for q in pool if q in chosen] if keep_order else [q for q in pool if q in chosen and q in old] + [q for q in pool if q in chosen and q not in old]


SUPPORTED = "Which of the following statements can be concluded?"

# ---- chemistry ----

MECHANISMS = {(1, 1): ("X + Y → Z (slow)", "none"), (2, 0): ("X + X → X₂ (slow)", "X₂ + Y → Z + X (fast)"), (0, 1): ("Y → Y* (slow)", "Y* + X → Z (fast)"), (1, 0): ("X → X* (slow)", "X* + Y → Z (fast)"),
              (2, 1): ("X + X ⇌ X₂ (fast)", "X₂ + Y → Z + X (slow)"), (1, 2): ("X + Y ⇌ XY (fast)", "XY + Y → Z + Y (slow)")}


def table_kinetics(rng, u):
    a = Ask(rng, u); d = u.data; m, n = d["m"], d["n"]; law = lambda x, y: "rate = k" + "".join(f"[{s}]{'' if p == 1 else str(p).translate(SUP)}" for s, p in (("X", x), ("Y", y)) if p)
    four = [(m, n)] + rng.sample([k for k in MECHANISMS if k != (m, n)], 3); rng.shuffle(four); rom = ["I", "II", "III", "IV"]
    u.text = ("The reaction  X + Y → Z  was studied by measuring its initial rate at 25 °C for several starting concentrations (Table 1). Four mechanisms have been proposed (Table 2). "
              "The slow step sets the rate of the whole reaction. The rate of a step is proportional to the concentration of every particle that enters it, so a particle that enters twice counts twice. "
              "When a fast reversible step (⇌) comes first, the concentration of its product is proportional to the concentrations of its reactants multiplied together.")
    u.tables.append(("Table 2", ["mechanism", "first step", "second step"], [[r, *MECHANISMS[k]] for r, k in zip(rom, four)], ""))
    pairs = {(1, 2): 1, (3, 4): 1, (1, 3): 0, (1, 4): 0, (2, 3): 0, (2, 4): 0}; good = rng.choice([p for p in pairs if pairs[p]]); say = lambda p: f"experiments {p[0]} and {p[1]}"
    x, y = rng.choice([(3, 2), (2, 4), (4, 2)])
    return asked([
        a.text("The order with respect to X is to be found from only two experiments, without knowing the order with respect to Y. A suitable pair is", say(good),
               [(say(p), "[X] is the same in both" if d["exps"][p[0] - 1][0] == d["exps"][p[1] - 1][0] else "[Y] changes as well as [X]") for p in rng.sample([p for p in pairs if not pairs[p]], 3)],
               "Only [X] may differ between the two experiments.", "Look for equal [Y].", skill="apply rule"),
        a.text("Which mechanism is consistent with Table 1?", rom[four.index((m, n))], [(r, f"predicts {law(*k)}") for r, k in zip(rom, four) if k != (m, n)],
               f"Table 1 gives {law(m, n)}. Doubling [X] multiplies the rate by {2 ** m}, and doubling [Y] multiplies it by {2 ** n}.", "Find the law from the table first, then the law of each mechanism.", skill="apply rule", sort="roman"),
        a.num(f"In a new experiment [X] is {x} times its value in experiment 1, and [Y] is 1/{y} of its value there. The new initial rate divided by the rate in experiment 1 is closest to", f"{x}**data['m'] / {y}**data['n']",
              [(x / y, "treats both orders as 1"), (x ** n / y ** m, "swaps the two orders"), (float(x ** m), "ignores the change in [Y]"), (1 / y ** n, "ignores the change in [X]"), (x ** m * y ** n, "multiplies by the change in [Y]"), (x * m / y if m else 1 / y, "multiplies by the order")],
              2, "", f"{x}^{m} ÷ {y}^{n} = {x ** m / y ** n:.2f}.", "Raise each factor to its order, then combine."),
        a.num("In experiment 3 the reaction is followed until half of the X has been used. The rate at that moment, as a fraction of the initial rate, is closest to", "0.5**data['m'] * 0.75**data['n']",
              [(0.5 ** (m + n), "halves [Y] as well, although only 0.05 of the 0.20 mol L⁻¹ has been used"), (0.5 ** m, "forgets that Y is used too"), (0.75 ** n, "forgets the change in [X]"), (0.5 ** m * 0.25 ** n, "uses the share of Y that has gone"), (0.75 ** (m + n), "uses 0.75 for both"), (1.0, "assumes a constant rate")],
              3, "", f"X falls from 0.10 to 0.05 mol L⁻¹. One Y is used for each X, so Y falls from 0.20 to 0.15. The rate is multiplied by 0.5^{m} × 0.75^{n}.", "Use the equation to find how much of Y is left.", skill="apply rule"),
        a.which(SUPPORTED, [(f"If [Y] is made so large that it hardly changes, the rate falls to {'a quarter' if m == 2 else 'half' if m == 1 else 'a quarter'} when half of the X has been used.", m > 0, f"with [Y] constant the rate depends on [X] to the power {m}"),
                            ("Adding an equal volume of solvent to the mixture lowers the initial rate.", True, "every concentration is halved, and at least one order is above zero"),
                            ("The data prove that the reaction takes place in one step.", False, "a rate law can rule mechanisms out, but it cannot prove one"),
                            ("X takes part in the slow step or in a step before it.", m > 0, f"the order with respect to X is {m}"),
                            ("At these concentrations the rate is more sensitive to [Y] than to [X].", n > m, f"the orders are {m} for X and {n} for Y")],
                "", "Orders come from experiments, not from the overall equation.")])


def structures(rng, u):
    from rdkit import Chem
    a = Ask(rng, u); mols = [Chem.MolFromSmiles(s) for s in u.data["smiles"]]; rom = ["I", "II", "III", "IV"]
    count = lambda m, smarts: len({x[0] for x in m.GetSubstructMatches(Chem.MolFromSmarts(smarts))})
    acid = [count(m, "[OX2H1][CX3]=O") for m in mols]; alcohol = [count(m, "[OX2H1][#6;!$(C=O)]") for m in mols]
    amine = [count(m, "[NX3;H1,H2;!$(NC=O);!$(N=*);!$([n])]") for m in mols]
    secondary = Chem.MolFromSmarts("[CX4;H1:1]([#6])([#6])[OX2H1:2]"); after = []
    for m in mols:
        w = Chem.RWMol(m)
        for c, _, _, o in m.GetSubstructMatches(secondary):
            w.GetBondBetweenAtoms(c, o).SetBondType(Chem.BondType.DOUBLE); w.GetAtomWithIdx(c).SetNoImplicit(False); w.GetAtomWithIdx(c).SetNumExplicitHs(0)
        out = w.GetMol(); Chem.SanitizeMol(out); after.append(len(Chem.FindMolChiralCenters(out, includeUnassigned=True, useLegacyImplementation=False)))
    stereo, donors = u.data["stereocentres"], u.data["donors"]; groups = [x + y for x, y in zip(alcohol, amine)]
    u.data.update(acid=acid, amine=amine, groups=groups, after=after)
    u.text = ("Figure 1 shows four molecules, I–IV, from a screening library. Hydrogen atoms bonded to carbon are not shown. A stereocentre is a carbon atom bonded to four different groups. The library is treated in two separate ways.\n\n"
              "Treatment 1 adds acetyl groups. One H is replaced by CH₃CO on every O–H group that is bonded to a carbon without a C=O bond, and on every nitrogen that has at least one H, unless the nitrogen is next to a C=O group or in an aromatic ring. Each replacement adds 42 to the relative molecular mass.\n\n"
              "Treatment 2 is a mild oxidation. Every carbon that carries one O–H group, one H and two other carbon atoms becomes a C=O group. Nothing else changes.")
    out = []
    j = rng.choice([i for i in range(4) if groups[i]] or [0])
    if groups[j]:
        out.append(a.num(f"Treatment 1 increases the relative molecular mass of molecule {rom[j]} by", f"42 * data['groups'][{j}]", [(42 * k, w) for k, w in ((groups[j] + 1, "counts a group that the rule leaves out"), (groups[j] - 1, "misses one group"), (groups[j] + 2, "counts every O and N atom"), (groups[j] + 3, "replaces every H on O and N"), (groups[j] - 2, "misses two groups")) if k >= 0], 0, "",
                         f"{alcohol[j]} O–H group(s) and {amine[j]} nitrogen atom(s) react: {groups[j]} × 42 = {42 * groups[j]}.", "Apply each exception before counting. NH₂ reacts once.", skill="apply rule"))
    sign = [(g, x < y) for g, x, y in zip(groups, after, stereo)]; alone = [i for i in range(4) if sign.count(sign[i]) == 1]
    if alone:
        i = rng.choice(alone); out.append(a.text(f"One of the four molecules gains {42 * sign[i][0]} in relative molecular mass from treatment 1, and treatment 2 {'reduces' if sign[i][1] else 'does not change'} its number of stereocentres. It is molecule", rom[i], [(rom[k], f"gains {42 * sign[k][0]}, and its number of stereocentres {'falls' if sign[k][1] else 'does not change'}") for k in range(4) if k != i],
            "Work out both results for each molecule: " + "; ".join(f"{r} +{42 * g}, {'fewer' if c else 'same'}" for r, (g, c) in zip(rom, sign)) + ".", "Use the easier test first to cut the list.", skill="apply rule", sort="roman"))
    left = [x - y for x, y in zip(donors, groups)]; u.data["left"] = left
    if left.count(max(left)) == 1:
        k = left.index(max(left)); out.append(a.text("After treatment 1, which molecule has the most hydrogen atoms bonded to O or N?", rom[k], [(rom[i], f"has {left[i]} left of {donors[i]}") for i in range(4) if i != k],
            "Hydrogens on O and N before minus after: " + ", ".join(f"{r} {x} – {y} = {z}" for r, x, y, z in zip(rom, donors, groups, left)) + ".", "Count what is left, not what reacts.", skill="apply rule", sort="roman", recompute="['I','II','III','IV'][int(np.argmax(data['left']))]"))
    fewer = sum(x < y for x, y in zip(after, stereo)); total = sum(s > 0 for s in stereo)
    out.append(a.num("In how many of the four molecules does treatment 2 reduce the number of stereocentres?", "sum(x < y for x, y in zip(data['after'], data['stereocentres']))", [(k, "misses a molecule" if k < fewer else "counts a molecule whose stereocentres do not change") for k in (total, fewer + 1, fewer - 1, 4, 0, 3, 2) if 0 <= k <= 4 and k != fewer], 0, "",
                     "Stereocentres before and after: " + ", ".join(f"{r} {x} → {y}" for r, x, y in zip(rom, stereo, after)) + ".", "A C=O carbon has only three groups, so it cannot be a stereocentre. Then check its neighbours.", skill="apply rule", top=4))
    s = max(range(4), key=lambda i: stereo[i])
    if stereo[s]:
        out.append(a.num(f"How many stereoisomers, including itself, does molecule {rom[s]} have?", f"2 ** data['stereocentres'][{s}]", [(stereo[s], "gives the number of stereocentres"), (2 * stereo[s], "doubles instead of raising to a power"), (stereo[s] ** 2, "squares the number"), (2 ** stereo[s] - 1, "leaves out the molecule itself"), (2 ** (stereo[s] + 1), "counts one stereocentre too many"), (2 ** (stereo[s] + 2), "counts two stereocentres too many"), (1, "misses the stereocentres")], 0, "",
                         f"{stereo[s]} stereocentre(s), and no plane of symmetry: 2^{stereo[s]} = {2 ** stereo[s]}.", "Each stereocentre doubles the number of forms.", skill="apply rule"))
    zw = [rom[i] for i in range(4) if acid[i] and amine[i]]
    out.append(a.which("In water at pH 7, COOH groups lose H⁺, and amine nitrogens that react in treatment 1 gain H⁺. Which of the following statements are correct?",
        [("At least one of the molecules carries both a positive and a negative charge.", bool(zw), "an acid group and an amine occur together in " + (" and ".join(zw) if zw else "none of the molecules")),
         *([("Treatment 1 prevents a nitrogen atom that reacts from gaining H⁺ in the way described.", True, "after treatment that nitrogen is next to a C=O group")] if any(amine) else [("None of the molecules gains H⁺.", True, "none has a nitrogen atom that reacts in treatment 1")]),
         ("Every molecule carries a charge.", all(x or y for x, y in zip(acid, amine)), "a molecule with neither an acid group nor such a nitrogen stays neutral, and here " + (", ".join(r for r, x, y in zip(rom, acid, amine) if not x and not y) or "none") + " is of that kind"),
         ("Molecules with a COOH group outnumber those without one.", sum(x > 0 for x in acid) > 2, f"{sum(x > 0 for x in acid)} of the four have a COOH group")], "", "Mark acid groups and amine nitrogens first.", skill="apply rule"))
    return asked(out)


def decay_points(rng, u):
    a = Ask(rng, u); d = u.data; h, C0 = d["thalf"], d["C0"]; k = rng.choice([1, 2]); f = rng.choice([0.5, 0.75, 0.8]); q = rng.choice([4, 8]); s = rng.choice([2, 3])
    u.more = (f"The drug leaves the blood in two ways: the kidneys remove {100 * f:.0f} % of it and the liver removes the rest. Both are first order, so the rate constants add: k = k(kidney) + k(liver). "
               f"The drug works only while its concentration is above a fixed level, which is C₀/{q} for the dose in Figure 1. C₀ is proportional to the dose, and a new dose adds its own C₀ to whatever is left of earlier ones."); u.formulas = ["C = C₀ e^(–kt)    and    t½ = 0.693 / k"]
    n = round(math.log2(q)); d.update(f=f, q=q)
    return asked([
        a.num("How long does a single dose work?", "data['thalf'] * math.log2(data['q'])", [(h, "gives one half-life"), (h * q, "multiplies the half-life by the factor"), (h * (n - 1), "counts one half-life too few"), (h * (n + 1), "counts one half-life too many"), (h * q / 2, "divides the factor by two"), (h * n / 0.693, "divides by 0.693 as well")], 1, "h",
              f"C₀ to C₀/{q} is {n} half-lives of {h} h.", "Write the factor as a power of 2.", gap=0.15),
        a.num("Doubling the dose makes the drug work for longer. The extra time is closest to", "data['thalf']", [(h * n, "doubles the working time"), (h / 2, "halves the half-life"), (h * 2, "adds a half-life at each end"), (h * 0.693, "gives 1/k multiplied by 0.48"), (h / 0.693, "gives 1/k"), (h * 3, "adds three half-lives"), (h / 4, "takes half of a half")], 1, "h",
              "After one half-life, the double dose has fallen to the usual C₀. From then on everything is the same.", "Doubling a dose always buys one half-life.", skill="inference/assumption", gap=0.2),
        a.num("In a patient whose kidneys have stopped working, the half-life of the drug would be closest to", "data['thalf'] / (1 - data['f'])", [(h / f, "removes the liver's share instead"), (h * (1 + f), "adds the lost share to the half-life"), (h * f, "multiplies by the kidney's share"), (h * (1 - f), "multiplies by the liver's share"), (h, "assumes no change"), (h * 2 / (1 - f), "doubles the answer")], 1, "h",
              f"Only {100 * (1 - f):.0f} % of k is left, and t½ is inversely proportional to k: {h} / {1 - f:.2f} = {h / (1 - f):.1f} h.", "A smaller k gives a longer half-life in proportion.", gap=0.3),
        a.num(f"The same dose is given again every {k * h:g} h. Just after the second dose, the concentration is closest to", f"data['C0'] * (1 + 0.5**{k})", [(2 * C0, "ignores what has been lost"), (C0, "ignores what is left of the first dose"), (C0 * 0.5 ** k, "gives what is left before the second dose"), (C0 * 1.5 if k == 2 else C0 * 1.25, "uses the wrong number of half-lives"), (C0 * (2 - 0.5 ** k) if k == 2 else C0 * 1.75, "subtracts the fraction that is left"), (C0 * 3, "adds a third dose"), (C0 * 2.5, "adds the lost fraction")], 0, "µg mL⁻¹",
              f"{k * h:g} h is {k} half-li{'fe' if k == 1 else 'ves'}, so C₀/{2 ** k} is left. Adding C₀ gives {C0 * (1 + 0.5 ** k):.0f} µg mL⁻¹.", "What is left, plus one full dose."),
        a.text("Another drug has the same C₀ and twice the half-life. Compared with the first drug, just after injection its concentration falls", "half as fast, and it works for twice as long.", [("half as fast, and it works for the same time.", "the working time is a fixed number of half-lives"), ("twice as fast, and it works for half as long.", "a longer half-life means a smaller k"), ("at the same rate, and it works for twice as long.", "the rate is kC₀, and k is halved")], "The rate at the start is kC₀, and k = 0.693/t½ is halved. The working time is a fixed number of half-lives.", "Write both quantities with t½ and see where it stands."),
        a.text("A patient whose kidneys have stopped working is given the usual doses at the usual times. After many doses, the concentration of the drug", "settles at a higher level than usual, because less is lost in each interval.", [("settles at the usual level, because the liver removes all of the extra drug.", "k(liver) does not change, so the liver removes the same share as before"), ("rises without any limit, because the drug is now added faster than it is lost.", "the loss grows with the concentration until it equals the input"), ("settles at a lower level than usual, because the half-life is now longer.", "a longer half-life leaves more of each dose")], "A smaller k means that a higher concentration is needed before the loss equals the input.", "First order: the loss rises with the concentration, so there is always a level at which it catches up."),
        a.which(f"The same dose is given every {h:g} h for a long time. Which of the following statements are correct?", [("The highest concentration settles close to 2C₀.", True, "at the steady level, the C₀ that each dose adds equals the half that is lost before the next one"),
                ("The concentration keeps rising by C₀ with every dose.", False, "more is lost in each interval as the concentration rises"), (f"The drug works all the time once the second dose has been given.", True, f"the concentration does not fall below C₀/2, which is above C₀/{q}"),
                ("Doubling every dose would double the highest concentration that is reached.", True, "all concentrations are proportional to the dose"), ("Doubling every dose would halve the time taken to come close to the steady level.", False, "that time depends on the half-life only")],
                "", "At the steady level, input per interval equals loss per interval.")])


def spectrum(rng, u):
    a = Ask(rng, u); d = u.data; wl, X, Y = (np.array(d[k]) for k in ("wl", "epsX", "epsY")); ix, iy = int(X.argmax()), int(Y.argmax()); c = d["c"]
    between = range(ix, iy); cross = next(i for i in between if X[i] >= Y[i] and X[i + 1] < Y[i + 1]); lam = 10 * round(float(wl[cross]) / 10)
    p, q = rng.choice([(1, 2), (2, 1), (3, 1), (1, 3)]); A1, A2 = (float((p * X[i] + q * Y[i]) * c / 2) for i in (ix, iy)); d.update(ix=ix, iy=iy, cross=float(wl[cross]), A1=A1, A2=A2, i1=float(X[ix] * c), i2=float(Y[ix] * c))
    u.text = u.text.replace("Absorbance A obeys", "In light, X slowly changes into Y, and one molecule of X gives one molecule of Y. Neither pigment changes in the dark. Absorbance A obeys")
    small = f"Y contributes little at {wl[ix]:.0f} nm" if Y[ix] < 0.1 * X[ix] else f"Y also absorbs at {wl[ix]:.0f} nm, so subtract its share"
    return asked([
        a.num("While a solution of X stands in the light, its absorbance stays almost constant at a wavelength closest to", "data['cross']", [(float(wl[ix]), "is the peak of X, where the absorbance falls"), (float(wl[iy]), "is the peak of Y, where the absorbance rises"), (float(wl[ix]) - 50, "X absorbs there but Y does not"), (float(wl[iy]) + 60, "Y absorbs there but X does not"), ((float(wl[iy]) + lam) / 2 + 5, "Y absorbs more strongly there"), (float(wl[ix]) - 25, "X absorbs more strongly there"), (float(wl[iy]) + 110, "is beyond both peaks")], 0, "nm",
              f"Losing one X and gaining one Y changes nothing where both absorb equally. The curves cross near {lam} nm.", "Equal ε means that swapping molecules has no effect.", skill="inference/assumption", gap=0.03, space=25),
        a.num(f"A mixture in the same cell has an absorbance of {A1:.2f} at {wl[ix]:.0f} nm and {A2:.2f} at {wl[iy]:.0f} nm. The ratio of the concentration of X to that of Y is closest to", "np.linalg.solve([[data['epsX'][data['ix']], data['epsY'][data['ix']]], [data['epsX'][data['iy']], data['epsY'][data['iy']]]], [data['A1'], data['A2']]) @ [1, 0] / (np.linalg.solve([[data['epsX'][data['ix']], data['epsY'][data['ix']]], [data['epsX'][data['iy']], data['epsY'][data['iy']]]], [data['A1'], data['A2']]) @ [0, 1])",
              [(A1 / A2, "divides the absorbances without allowing for the different values of ε"), (q / p, "gives the ratio of Y to X"), (A2 / A1, "divides the absorbances the wrong way round"), (1.0, "assumes equal concentrations"), (p / q * 2, "gains a factor of two"), (p / q / 2, "loses a factor of two"), (p / q * 4, "squares a factor of two"), (p / q / 4, "loses a factor of four")], 2, "",
              f"Compare each absorbance with Figure 1, where both are at 5.0 × 10⁻⁵ mol L⁻¹. X is at {p}/2 and Y at {q}/2 of that; {small}. The ratio is {p} : {q}.", "Scale each peak from the graph separately.", gap=0.35),
        a.num(f"A solution of X (5.0 × 10⁻⁵ mol L⁻¹) is left in the light until half of the X has changed into Y. Its absorbance at {wl[ix]:.0f} nm is then closest to", "(data['i1'] + data['i2']) / 2", [(d["i1"], "ignores the loss of X"), (d["i1"] / 4, "halves twice"), (d["i1"] + d["i2"], "adds a full solution of Y to a full solution of X"), (d["i1"] * 0.75, "loses only a quarter of X"), (d["i1"] * 1.5, "adds the new Y as if it absorbed like X"), (d["i2"] / 2 if d["i2"] > 0.02 else d["i1"] / 8, "counts Y only")], 2, "",
              f"Half of X is left ({d['i1'] / 2:.2f}), and the new Y adds {d['i2'] / 2:.2f}.", "Add half of each curve at this wavelength.", gap=0.12),
        a.num("The solution of X in Figure 1 is mixed with an equal volume of solvent and measured in a cell of length 0.50 cm. Its absorbance, divided by its value in Figure 1, is closest to", "0.25", [(0.5, "makes only one of the two changes"), (1.0, "assumes that the changes cancel"), (0.125, "halves once too often"), (2.0, "thinks that a shorter cell raises the absorbance"), (0.75, "takes away a quarter")], 3, "", "Both c and l are halved: ½ × ½ = ¼.", "A is proportional to c and to l.", skill="apply rule"),
        a.text("A sample that contains only X and Y in the solvent is measured twice, some hours apart. The clearest sign that it was left in the light would be that the absorbance", "fell at the peak of X and rose at the peak of Y.", [("fell by the same factor at both of the peaks.", "adding solvent would do this"), ("rose by the same factor at both of the peaks.", "loss of solvent would do this"), ("stayed the same at both of the peaks.", "this is expected in the dark")], "Only a change of X into Y lowers one peak and raises the other.", "Ask what else could cause each pattern."),
        a.text("A mixture is measured only at the wavelength at which X and Y have the same value of ε. This single reading is enough to find", "the total concentration of X and Y, but not the share of each.", [("the concentration of X, but not the concentration of Y.", "each molecule of X and Y adds the same amount, so they can't be told apart"), ("the share of X and of Y, but not their total concentration.", "each molecule of X and Y adds the same amount, so they can't be told apart"), ("neither the total concentration nor the share of X and Y.", "A = ε × (total concentration) × l at this wavelength")], "With equal ε, A = ε([X] + [Y])l.", "Factor ε out of the sum."),
        a.which("A mixture of X and Y is kept in the dark, and then in the light. Which of the following statements are correct?", [(f"In the light, the absorbance at {wl[iy]:.0f} nm rises.", True, "Y is formed and absorbs more strongly there than X"), ("In the dark, the ratio of the absorbances at the two peaks changes with time.", False, "neither pigment changes in the dark"),
                (f"After a long time in the light, the shape of the spectrum is that of Y.", True, "in the end all of the X has changed into Y"), ("In the light, the total concentration of pigment falls.", False, "each X gives one Y"), ("Diluting the mixture changes the ratio of the absorbances at the two peaks.", False, "both absorbances fall by the same factor")], "", "One X becomes one Y, so the total is fixed.")])


def titration(rng, u):
    a = Ask(rng, u); d = u.data; V, pk = d["Veq"], d["pKa"]; r = rng.choice([2, 3, 4]); acid = u.title.replace("Titration of ", "").removeprefix("a ").removeprefix("an ")
    u.more = f"In a second experiment, the same volume of a strong acid of the same concentration was titrated with the same NaOH."
    d["r"] = r
    return asked([
        a.num(f"[A⁻] is {r} times [HA] when the volume of NaOH added is closest to", "data['Veq'] * data['r'] / (data['r'] + 1)", [(V / (r + 1), "gives the volume at which [HA] is the larger"), (V / 2, "is the point at which they are equal"), (V, "is the equivalence point, where almost no HA is left"), (V / r, "divides by the ratio"), (V * (r + 2) / (r + 1), "passes the equivalence point"), (V * 1.6, "is far beyond the equivalence point"), (V * 2, "doubles the equivalence volume")], 1, "mL",
              f"{r} of every {r + 1} acid molecules must have reacted: {r}/{r + 1} × {V:.1f} = {V * r / (r + 1):.1f} mL.", "Turn the ratio into a fraction of the whole.", gap=0.08),
        a.num(f"The pH of the {acid} sample at the moment when [A⁻] is 10 times [HA] is closest to", "data['pKa'] + 1", [(pk, "is the value when they are equal"), (pk - 1, "has the ratio upside down"), (pk + 10, "adds the ratio, not its logarithm"), (pk + 2.3, "uses the natural logarithm"), (pk * 1.0 + 3.3, "counts factors of two"), (pk - 2.3, "uses the natural logarithm and the wrong sign")], 1, "",
              f"pH = pKa + log₁₀ 10 = {pk} + 1. The pKa is the pH at half of the equivalence volume.", "Each factor of 10 is one pH unit.", gap=0.06),
        a.which(f"The strong acid gives a second curve. Compared with the {acid} curve, which of the following statements are correct?", [("It reaches equivalence at the same volume.", True, "the amounts of acid are equal, and each molecule gives one H⁺"), ("It starts at a lower pH.", True, "a strong acid is fully ionised"), ("Its pH at equivalence is lower.", True, "A⁻ from the weak acid is a base, and a strong acid leaves none"),
                ("It needs less NaOH, because it is already ionised.", False, "the amount of NaOH depends on the total acid, ionised or not"), ("The two curves are far apart beyond the equivalence point.", False, "there both depend on the same excess of NaOH")], "", "Separate the amount of acid from its strength."),
        a.which(f"Before the titration, 25 mL of pure water is added to the {acid} sample. Which of the following stay almost the same?", [("the volume of NaOH at equivalence", True, "the amount of acid does not change"), ("the pH at half of the equivalence volume", True, "it equals the pKa"), ("the concentration of the acid in the flask before any NaOH is added", False, "the same amount is now in twice the volume"), ("the concentration of A⁻ at equivalence", False, "the same amount of A⁻ is in a larger volume")], "", "Amount stays; concentration falls.", skill="apply rule"),
        u.questions[0]])


def energy_profile(rng, u):
    a = Ask(rng, u); d = u.data; R, T1, I, T2, P = (d[k] for k in ("R", "TS1", "I", "TS2", "P")); f1, f2 = T1 - R, T2 - I; b1, b2 = T1 - I, T2 - P; first = f1 > f2; gap_ = abs(f1 - f2)
    u.more = "The reaction is reversible, and the reverse reaction passes through the same two transition states."
    big, small = ("first", "second") if first else ("second", "first"); neg = lambda x: f"(–{-x})" if x < 0 else f"{x}"
    out = [
        a.num("For the uncatalysed reverse reaction  Z → X + Y,  the activation energy of the rate-determining step is closest to", "max(data['TS1'] - data['I'], data['TS2'] - data['P'])", [(min(b1, b2), "gives the other step of the reverse reaction"), (max(f1, f2), "gives the forward reaction"), (max(T1, T2) - R, "measures from the reactants of the forward reaction"), (min(f1, f2), "gives the lower forward barrier"), (P - R if P > R else 10, "gives the enthalpy change"), (T1 - P, "measures the first peak from Z"), (max(b1, b2) + 20, "adds a gridline"), (max(b1, b2) - 20, "misses a gridline"), (max(b1, b2) + 40, "adds two gridlines")], 0, "kJ mol⁻¹",
              f"From Z the peaks are climbed in reverse: {T2} – {neg(P)} = {b2}, then {T1} – {neg(I)} = {b1}. The larger is {max(b1, b2)} kJ mol⁻¹.", "Read the profile from right to left.", skill="read-off", space=20),
        a.which("The catalyst is added to the uncatalysed mixture. Which of the following statements are correct?", [("The forward and the reverse reactions both become faster.", True, "the same peaks are lowered for both directions"), ("The enthalpy change of the reaction becomes smaller.", False, "the levels of the reactants and products do not move"), ("The mixture at equilibrium contains more Z.", False, "a catalyst does not change the equilibrium"),
                ("Equilibrium is reached sooner.", True, "both directions are faster"), ("The reactants gain extra energy from the catalyst.", False, "the catalyst offers a route with lower peaks")], "", "Peaks move; the levels at both ends do not.")]
    if gap_ >= 20:  # a smaller difference could not be read with certainty
        out.append(a.num(f"A different catalyst lowers only the transition state of the {big} step. The {small} step becomes rate-determining when the lowering is just more than", "abs((data['TS1'] - data['R']) - (data['TS2'] - data['I']))", [(max(f1, f2), "removes the whole barrier"), (min(f1, f2), "gives the barrier of the other step"), (abs(T1 - T2) or gap_ / 2, "compares the heights of the peaks"), (gap_ + 20, "adds a gridline"), (gap_ + 10, "goes too far"), (gap_ / 2, "goes half-way"), (gap_ * 2, "doubles the difference")], 0, "kJ mol⁻¹",
            f"The barriers are {f1} and {f2} kJ mol⁻¹. They become equal when the larger falls by {gap_}.", "Compare barriers, each measured from its own valley, not peak heights.", space=20))
    out += [a.text("Experiments detect a little of the intermediate during the reaction. The amount would be larger if", "the first barrier were lower and the second higher.", [("the first barrier were higher and the second lower.", "the intermediate would form slowly and go quickly"), ("the products had a lower energy than they have now.", "this does not change how fast the intermediate forms or reacts"), ("both of the barriers were lowered by the same amount.", "both formation and loss would speed up")],
                  "The intermediate builds up when it forms quickly and is used slowly.", "Think of a sink: fast tap, slow drain.")]
    return asked(out)


# ---- physics ----

def free_body(rng, u):
    a = Ask(rng, u); d = u.data; th, mu, m, g = (d[k] for k in ("th", "mu", "m", "g")); t = math.radians(th); s, c = math.sin(t), math.cos(t); frac = mu * c / s
    u.more = "The angle of the ramp can be changed. The crate can also be pulled by a rope that is parallel to the ramp."
    T = "math.radians(data['th'])"
    return asked([
        a.num("The angle of the ramp is reduced until the crate, once moving, slides down at constant speed. The tangent of this angle is closest to", "data['mu']", [(s / c, "is the tangent of the present angle"), (s - mu * c, "is the present acceleration divided by g"), (1 / mu / 10, "inverts the relation"), (mu * c, "is friction divided by the weight at the present angle"), (mu * 2, "doubles μ"), (1 - mu, "subtracts μ from 1"), (mu / 2, "halves μ")], 2, "",
              f"At constant speed mg sin θ = μ mg cos θ, so tan θ = μ = {mu}.", "The weight cancels, and only μ is left."),
        a.num("The rope pulls the crate up the ramp at constant speed. The tension in the rope is closest to", f"data['m'] * data['g'] * (math.sin({T}) + data['mu'] * math.cos({T}))", [(m * g * (s - mu * c), "makes friction help the rope"), (m * g * s, "leaves out friction"), (m * g * mu * c, "gives friction only"), (m * g, "gives the weight"), (m * g * (c + mu * s), "swaps sine and cosine"), (m * g * (s + mu), "uses the full weight for the friction")], 1, "N",
              f"Friction now acts down the ramp: T = mg(sin θ + μ cos θ) = {m * g:.1f} × ({s:.2f} + {mu * c:.2f}) = {m * g * (s + mu * c):.1f} N.", "Friction opposes the motion, so it changes direction."),
        a.num("As the crate slides down, the fraction of its lost potential energy that is turned into heat by friction is closest to", f"data['mu'] / math.tan({T})", [(mu, "gives μ"), (1 - frac, "gives the fraction that becomes kinetic energy"), (mu * s / c, "multiplies by the tangent"), (mu * c, "divides friction by the weight"), (0.5, "assumes equal shares"), (0.95, "leaves almost nothing for the motion")], 2, "",
              f"Friction × distance ÷ (mg × height) = μ cos θ / sin θ = {mu} / {s / c:.2f} = {frac:.2f}.", "The mass and the length of the ramp cancel.", top=1),
        a.num("With friction, the speed of the crate at the bottom of the ramp, divided by its speed there if the ramp were frictionless, is closest to", f"math.sqrt(1 - data['mu'] / math.tan({T}))", [(1 - frac, "forgets the square root"), (frac, "gives the fraction of energy that is lost"), (math.sqrt(frac), "takes the root of the lost fraction"), (1 - mu, "subtracts μ"), (1.0, "ignores friction"), ((1 - frac) ** 2, "squares instead of taking the root"), (1 / math.sqrt(1 - frac), "turns the ratio upside down"), (1.6, "makes friction speed the crate up")], 2, "",
              f"v² is proportional to the acceleration over the same distance: (sin θ – μ cos θ)/sin θ = {1 - frac:.2f}, and its square root is {math.sqrt(1 - frac):.2f}.", "Energy goes with v², so take a square root.", gap=0.1),
        a.text("The crate is given a push up the ramp and let go. While it slides up, its acceleration is", "greater than on the way down, because friction then acts down the ramp.", [("smaller than on the way down, because friction then acts up the ramp.", "friction opposes the motion, which is now upwards"), ("the same as on the way down, because the same three forces act on it.", "the forces are the same, but friction has changed direction"), ("the same as on the way down, because its mass has not changed at all.", "the resultant force has changed")], "Going up, the component of the weight and friction both act down the ramp. Going down, they are opposed.", "Draw friction against the motion."),
        a.text("A second crate of the same material has twice the mass and twice the area touching the ramp. Released from the same place, it reaches the bottom", "in the same time and at the same speed.", [("in a shorter time and at a higher speed.", "the weight and the friction both double, so the acceleration is the same"), ("in a longer time and at a lower speed.", "friction is μN and does not depend on the area"), ("in the same time but at a higher speed.", "the same acceleration over the same distance gives the same speed")], "a = g(sin θ – μ cos θ) contains neither the mass nor the area.", "Look for m and the area in the formula for a."),
        a.which("The whole experiment is moved to a place where g is half as large. Which of the following statements are correct?", [("The acceleration down the ramp is halved.", True, "every force is proportional to g"), ("The angle at which the crate slides at constant speed is smaller.", False, "tan θ = μ does not contain g"), ("The fraction of the potential energy that becomes heat is unchanged.", True, "it depends on μ and θ only"),
                ("Friction is unchanged, because μ is unchanged.", False, "friction is μN, and N is halved"), ("The speed at the bottom is halved.", False, "v² is proportional to g, so v falls by a factor of √2 only")], "", "Write each quantity as a formula and look for g.")])


def graph_options(rng, u):
    a = Ask(rng, u); d = u.data; g, vt = d["g"], d["vt"]; f = rng.choice([0.5, 0.6, 0.8]); k = rng.choice([4, 9]); d.update(f=f, kk=k); r = round(math.sqrt(k))
    u.more = "Later in its fall the pod can break open, which increases k but does not change the mass."
    return [u.questions[0]] + asked([
        a.num(f"When the speed of the pod is {f:g} of its terminal speed, its acceleration is closest to", "data['g'] * (1 - data['f']**2)", [(g * (1 - f), "treats the drag as proportional to the speed"), (g * f, "multiplies g by the fraction"), (g * f * f, "gives the drag divided by the mass"), (g, "ignores the drag"), (g * (1 - f ** 2) / 2, "halves the answer"), (g * (1 + f ** 2), "adds the drag to the weight"), (g * (1 - f) ** 2, "squares the wrong quantity")], 1, "m s⁻²",
              f"Drag is {f:g}² = {f * f:.2f} of the weight, so a = g(1 – {f * f:.2f}) = {g * (1 - f * f):.1f} m s⁻².", "At terminal speed the drag equals the weight. Scale it by the square of the speed."),
        a.num(f"The pod breaks open while it falls at its terminal speed, and k suddenly becomes {k} times as large. At that moment the size of its acceleration is closest to", "data['g'] * (data['kk'] - 1)", [(g * k, "forgets that the weight still acts"), (g, "ignores the drag"), (g * (r - 1), "takes the square root of the factor"), (g * (1 - 1 / k), "divides by the factor"), (g * (k + 1), "adds the weight to the drag"), (g * k * 2, "doubles the drag"), (g / k, "divides g by the factor")], 0, "m s⁻²",
              f"The drag was equal to mg and becomes {k}mg. The resultant is {k - 1}mg upwards.", "Before: drag = weight. After: subtract one weight."),
        a.text("Two identical pods fall side by side, joined by a light thread. Compared with one pod alone, their terminal speed is", "the same, because the weight and the drag both double.", [("greater by a factor of √2, because the weight doubles.", "k doubles too"), ("smaller by a factor of √2, because the drag doubles.", "the weight doubles too"), ("twice as great, because the weight and drag both double.", "doubling both forces keeps the balance at the same speed")], "2mg = 2kv² gives the same v.", "Ask whether m/k changes.", skill="apply rule"),
        a.which("The pod breaks open while it falls at its terminal speed. Which of the following statements are correct?", [("It slows down until it reaches a new, lower terminal speed.", True, "the drag is now larger than the weight, and it falls as the speed falls"), ("It moves upwards for a short time.", False, "the resultant force is upwards, but it only slows the fall"), ("At the new terminal speed the drag is the same as it was before.", True, "at any terminal speed the drag equals the weight"),
                (f"If k becomes {k} times as large, the terminal speed is divided by {k}.", False, f"v is proportional to 1/√k, so it is divided by {r}"), ("Its acceleration is greatest just after it opens.", True, "the drag is largest while the speed is still high")], "", "Compare the two forces at each stage.")])


def circuit(rng, u):
    a = Ask(rng, u); d = u.data; E, r, R1, R2, R3 = (d[k] for k in ("E", "r", "R1", "R2", "R3")); par = lambda x, y: x * y / (x + y); I = E / (r + R1 + par(R2, R3)); V = I * par(R2, R3)
    u.more = "A resistor can fail in two ways: it can break (no current passes through it) or it can short-circuit (its resistance becomes zero). Only one resistor fails at a time."
    faults = {"R₁ no longer conducts": 0.0, "R₂ no longer conducts": E * R3 / (r + R1 + R3), "R₃ no longer conducts": E * R2 / (r + R1 + R2), "R₁ has short-circuited": E * par(R2, R3) / (r + par(R2, R3)), "R₂ or R₃ has short-circuited": 0.0}
    single = [k for k, v in faults.items() if v and all(abs(v - w) > 0.06 * E for x, w in faults.items() if x != k)]; out = []
    if single:
        k = rng.choice(single); others = [x for x in faults if x != k]
        out.append(a.text(f"A voltmeter of very high resistance is connected across R₂ and R₃. It normally reads {V:.1f} V, but one day it reads {faults[k]:.1f} V. The most likely fault is that", k + ".", [(x + ".", f"would give {faults[x]:.1f} V") for x in rng.sample(others, 3)],
                          "Work out the reading for each fault: " + "; ".join(f"{x}: {v:.1f} V" for x, v in faults.items()) + ".", "Decide first whether the reading rose, fell or vanished.", skill="apply rule"))
    out += [
        a.num("The power released in R₁ divided by the power released in R₂ is closest to", "data['R1'] * (1 / data['R2'] + 1 / data['R3'])**2 * data['R2']", [(R1 / R2, "assumes equal currents"), (R2 / R1, "assumes equal potential differences"), (R1 / R2 * (R2 + R3) / R3, "forgets to square the current"), (R1 / par(R2, R3), "compares R₁ with both of the others together"), (2 * R1 * (1 / R2 + 1 / R3) ** 2 * R2, "doubles the ratio"), (0.5 * R1 * (1 / R2 + 1 / R3) ** 2 * R2, "halves the ratio"), (0.25 * R1 * (1 / R2 + 1 / R3) ** 2 * R2, "uses half of the current")], 1, "",
              f"All of the current passes through R₁ and {R3 / (R2 + R3):.2f} of it through R₂. P = I²R gives {R1:g} ÷ ({R3 / (R2 + R3):.2f}² × {R2:g}) = {R1 * (1 / R2 + 1 / R3) ** 2 * R2:.1f}.", "The current is squared, so the split matters twice."),
        a.which("R₃ breaks. Which of the following statements are correct?", [("The current through R₁ falls.", True, "the total resistance of the circuit rises"), ("The current through R₂ falls.", False, "less potential difference is lost in R₁ and in the cell, so R₂ has more"), ("The power released inside the cell falls.", True, "it is I²r, and I falls"), ("The potential difference between the terminals of the cell falls.", False, "V = E – Ir, and I falls, so V rises")], "", "Total resistance first, then current, then potential differences.", skill="apply rule"),
        a.num("A resistor in place of R₃ would make the potential difference across the pair half of the emf if the resistance of the pair were", "data['r'] + data['R1']", [(R1, "forgets the internal resistance"), (par(R2, R3), "gives the present resistance of the pair"), (R1 - r, "subtracts the internal resistance"), (2 * (R1 + r), "doubles the rest of the circuit"), ((R1 + r) / 2, "halves the rest of the circuit"), (R1 + 2 * r, "counts r twice"), (r, "considers the cell only")], 1, "Ω",
              f"Half of the emf is left for the rest of the circuit, so the pair must equal R₁ + r = {R1 + r:g} Ω.", "Equal shares of the emf mean equal resistances.")]
    return asked(out)


def ray_optics(rng, u):
    a = Ask(rng, u); d = u.data; f, x, v, M = (d[k] for k in ("f", "u", "v", "M"))
    u.more = "In the camera that uses this lens, a light-sensitive screen stands where the image forms. The lens, the object and the screen can all be moved."
    out = [
        a.num("The image is to have the same size as the object. The distance between the object and the screen must then be closest to", "4 * data['f']", [(2 * f, "gives the distance from the object to the lens"), (f, "gives the focal length"), (x + v, "gives the present distance, whatever the size of the image"), (3 * f, "adds only one focal length to 2f"), (6 * f, "adds a focal length on each side"), (8 * f, "doubles the answer")], 0, "cm",
              f"M = 1 needs v = u. Then 1/f = 2/u, so u = v = 2f = {2 * f:g} cm, and the total is {4 * f:g} cm.", "Same size means u = v = 2f.", gap=0.1),
        a.text("The upper half of the lens is covered with black card. The image on the screen", "is complete but not as bright as before.", [("shows only the upper half of the object.", "light from every point of the object still passes through the lower half"), ("shows only the lower half of the object.", "light from every point of the object still passes through the lower half"), ("is complete but only half as tall as before.", "the size depends on u and v only")], "Every part of the lens receives light from every point of the object, so half of the light forms the whole image.", "Covering a lens removes light, not parts of the picture."),
        a.which("The object is moved a little further from the lens. Which of the following statements are correct?", [("The screen must be moved closer to the lens to give a sharp image.", True, "1/v = 1/f – 1/u, so v falls as u rises"), ("The sharp image becomes smaller.", True, "M = v/u, where v falls and u rises"), ("The image changes from inverted to upright.", False, "that needs the object to be inside the focal length"), ("The focal length of the lens becomes shorter.", False, "f belongs to the lens and does not change")], "", "Use the lens formula to see which way v moves.", skill="apply rule"),
        u.questions[0]]
    if abs(M - 1) > 0.1:
        out.append(a.num("The object and the screen stay where they are, and only the lens is moved. There is a second position of the lens that gives a sharp image. Its magnification is closest to", "data['u'] / data['v']", [(M, "gives the magnification at the first position"), (1.0, "assumes that u = v"), (M * M, "squares the first magnification"), (1 / M / M, "squares the second magnification"), (2 / M, "doubles the answer"), (M / 2, "halves the first magnification"), (1 / M / 2, "halves the answer")], 2, "",
            f"The lens formula is unchanged when u and v change places, so the second position has u = {v:.0f} cm and v = {x:.0f} cm: M = {x / v:.2f}.", "Swap u and v.", skill="inference/assumption", gap=0.1))
        out.append(a.num("The object is moved so that the image on the screen becomes twice as tall as it is in Figure 1. The new distance from the object to the lens is closest to", "data['f'] * (1 + 1 / (2 * data['v'] / data['u']))", [(x / 2, "halves the object distance"), (x, "keeps the object distance"), (f * (1 + 2 * M), "gives the image distance"), (f, "puts the object at F, which gives no image"), (f * (1 + 1 / M) * 2, "doubles the distance"), (f / 2, "puts the object inside F"), (x * 1.5, "moves the object the wrong way")], 1, "cm",
            f"The magnification must be {2 * M:.2f}. With v = Mu, 1/f = (1 + 1/M)/u, so u = {f:g} × (1 + 1/{2 * M:.2f}) = {f * (1 + 1 / (2 * M)):.1f} cm.", "Write v as Mu and use the lens formula once.", gap=0.1))
    return asked(out)


def scatter_trend(rng, u):
    a = Ask(rng, u); d = u.data; s, i = float(d["slope"]), float(d["icpt"]); f = lambda x: i + s * x; x0 = rng.choice([5, 6]); y1 = round(f(15) * rng.choice([0.8, 1.2]), 1)
    u.more = ("For birds of the same shape, the weight is proportional to the cube of the length, and the wing area is proportional to the square of the length. A simple theory of flight predicts that the take-off speed is proportional to the square root of the wing loading.")
    d.update(x0=x0)
    return asked([
        a.num("One bird is the same shape as another but twice as long. The wing loading of the larger bird, divided by that of the smaller bird, is closest to", "2**3 / 2**2", [(4, "gives the ratio of the wing areas"), (8, "gives the ratio of the weights"), (1, "assumes that the same shape means the same loading"), (1.41, "takes the square root as well"), (0.5, "turns the ratio upside down"), (3, "subtracts nothing from the power"), (0.25, "divides area by weight squared")], 2, "", "Weight ×8, area ×4, so the loading is ×2.", "Cube divided by square leaves the length.", skill="apply rule"),
        a.num(f"A bird has a wing loading of {x0} N m⁻². A bird of the same shape is twice as long. According to the line in Figure 1, the take-off speed of the larger bird is closest to", "data['icpt'] + data['slope'] * 2 * data['x0']", [(f(x0), "gives the smaller bird"), (2 * f(x0), "doubles the speed instead of the loading"), (f(4 * x0), "uses the ratio of the wing areas"), (f(8 * x0), "uses the ratio of the weights"), (f(2 * x0) * 1.35, "reads the line one gridline too far right"), (f(x0) * 0.7, "divides by the square root of two"), (f(x0) * 0.45, "halves the speed")], 1, "m s⁻¹",
              f"The loading doubles to {2 * x0} N m⁻². The line gives {f(2 * x0):.1f} m s⁻¹.", "Scale the loading first, then read the line.", skill="interpolate/extrapolate", gap=0.15),
        a.num("Between wing loadings of 5 and 20 N m⁻², the line in Figure 1 predicts that the take-off speed increases by a factor closest to", "(data['icpt'] + 20 * data['slope']) / (data['icpt'] + 5 * data['slope'])", [(4.0, "ignores the intercept of the line"), (2.0, "gives the prediction of the simple theory"), (1.41, "takes the root of two"), (f(20) - f(5), "subtracts instead of dividing"), (f(5) / f(20), "turns the ratio upside down"), (f(20) / f(5) * 0.7, "reads the lower speed too high"), (8.0, "doubles the ratio of the loadings")], 1, "",
              f"{f(20):.1f} ÷ {f(5):.1f} = {f(20) / f(5):.1f}. The simple theory predicts √4 = 2.", "The line does not pass through the origin, so 4 times the loading is not 4 times the speed.", gap=0.3),
        a.text("A young bird grows larger without changing its shape. According to the text and Figure 1, the take-off speed that it needs", "rises, because its weight grows faster than its wing area.", [("falls, because its wing area grows faster than its weight.", "weight goes with the cube of the length, and area with the square"), ("rises, because its wing area grows faster than its weight.", "weight goes with the cube of the length, and area with the square"), ("stays the same, because the shape of its wings is the same.", "the same shape does not mean the same loading")], "Loading = weight ÷ area is proportional to length³ ÷ length² = length, and the line rises with loading.", "Cube over square."),
        a.text("The wing loadings are converted from N m⁻² to N cm⁻², and the graph is drawn again. The conversion changes", "the slope of the line, but not the correlation coefficient.", [("the correlation coefficient, but not the slope of the line.", "the points keep their pattern, but every x value is divided by 10 000"), ("both the slope of the line and the correlation coefficient.", "the scatter about the line is the same in any unit"), ("neither the slope of the line nor the correlation coefficient.", "the slope has a unit that contains the unit of loading")], "The slope is a speed divided by a loading, so its value depends on the unit. The closeness of the points to a line does not.", "Ask which quantity has a unit.", skill="unit conversion"),
        a.which(SUPPORTED, [("Over this range, take-off speed rises faster with wing loading than the simple theory predicts.", f(20) / f(5) > 2.05, f"from 5 to 20 N m⁻² the line rises by a factor of {f(20) / f(5):.1f}, and the theory predicts 2"), (f"A species with a loading of 15 N m⁻² and a take-off speed of {y1} m s⁻¹ takes off faster than its wing loading suggests.", y1 > f(15), f"the line gives {f(15):.1f} m s⁻¹ at 15 N m⁻²"),
                            ("Adding weight to a bird would raise its take-off speed by the amount that the line shows.", False, "the line compares species and does not show what happens to one bird"), ("A species with no wing loading would take off at the speed where the line meets the axis.", False, "this is far outside the data and has no meaning"), ("Among birds of one shape, longer birds are expected to need higher take-off speeds.", True, "their wing loading is higher, and the line rises")], "", "Compare each statement with the line, and ask what was measured.")])


# ---- biology ----

def multiseries_line(rng, u):
    a = Ask(rng, u); d = u.data; n, p50, temps = d["n"], d["p50"], d["temps"]; sat = lambda p, P: 100 * P ** n / (p ** n + P ** n); hi, lo = d["hi"], d["lo"]
    drop = [sat(p, hi) - sat(p, lo) for p in p50]; warm = drop[0] / drop[2]
    S = lambda i, P: f"(100 * {P}**data['n'] / (data['p50'][{i}]**data['n'] + {P}**data['n']))"
    u.more = ("The oxygen that the blood delivers each minute is proportional to the blood flow multiplied by the fall in percentage saturation between the gills and the tissues. The amount of haemocyanin in the blood does not change.")
    full = sorted(sat(p, 40) - sat(p, lo) for p in p50)
    return asked([
        a.text("Another species has a curve at 15 °C that is the same as the 5 °C curve in Figure 1. Compared with this animal at 15 °C, its haemocyanin", "holds oxygen more tightly, and suits water that contains less oxygen.", [("holds oxygen less tightly, and suits water that contains less oxygen.", "its curve lies to the left, so it is loaded at a lower pressure"), ("holds oxygen more tightly, and releases more at a high tissue pressure.", "a tightly held load is released only at a low pressure"), ("holds oxygen less tightly, and suits water that contains more oxygen.", "its curve lies to the left, so it is loaded at a lower pressure")], "A curve to the left reaches any saturation at a lower pressure.", "Left means loads easily and unloads late."),
        a.num(f"The animal's tissues need the same amount of oxygen per minute at 25 °C as at 5 °C. If the pressures of {hi} kPa and {lo} kPa do not change, the blood flow at 25 °C, divided by the flow at 5 °C, must be closest to", f"({S(0, hi)} - {S(0, lo)}) / ({S(2, hi)} - {S(2, lo)})", [(1 / warm, "turns the ratio upside down"), (sat(p50[0], hi) / sat(p50[2], hi), "compares the gills only"), (p50[2] / p50[0], "compares the pressures at half saturation"), (drop[1] / drop[2], "uses the 15 °C curve"), (5.0, "divides the temperatures"), (1.0, "assumes that temperature has no effect"), (warm * 1.5, "gains a factor of one and a half"), (warm * 2, "doubles the ratio")], 1, "",
              f"The falls in saturation are {drop[0]:.0f} % at 5 °C and {drop[2]:.0f} % at 25 °C, so the flow must rise by {drop[0]:.0f}/{drop[2]:.0f} = {warm:.1f}.", "Less released per litre means more litres.", gap=0.3),
        a.text("A pollutant stops half of the haemocyanin from binding any oxygen and does not affect the rest. If saturation is given as a percentage of the haemocyanin that still works, the curves would", "not change, although the blood would carry half as much oxygen.", [("not change, and the blood would carry the same amount of oxygen.", "half of the carriers no longer work"), ("be half as high, and the blood would carry half as much oxygen.", "each working molecule still fills at the same pressures, up to 100 %"), ("move to the right, and the blood would carry half as much oxygen.", "the tightness of binding has not changed")], "Percentage saturation describes how full the working haemocyanin is. The amount carried also depends on how much of it there is.", "Separate a percentage from an amount."),
        a.which(SUPPORTED, [(f"At {hi} kPa, warming from 5 °C to 25 °C lowers the saturation more than it does at 40 kPa.", True, "the curves come together at high pressure"), ("At any given temperature, the amount released depends on the pressure in the tissues as well as in the gills.", True, "the fall in saturation needs both pressures"), ("Warming lowers the total amount of oxygen that the haemocyanin can hold when it is full.", False, "all three curves approach 100 %, and the amount of haemocyanin is constant"),
                            *([(f"If the pressure in the gills were 40 kPa, the blood would release most oxygen at {temps[int(np.argmax([sat(p, 40) - sat(p, lo) for p in p50]))]} °C.", True, "the falls in saturation between 40 kPa and the tissues are " + ", ".join(f"{sat(p, 40) - sat(p, lo):.0f} %" for p in p50))] if full[2] - full[1] > 5 else []), *([(f"At 25 °C the blood leaves the gills more than half saturated.", sat(p50[2], hi) > 50, f"at {hi} kPa the 25 °C curve gives {sat(p50[2], hi):.0f} %")] if abs(sat(p50[2], hi) - 50) > 6 else [])], "", "Read both pressures on the same curve."),
        a.num("In cold water the animal can live where the pressure in its gills is much lower. At 5 °C, the pressure in the gills that gives the same saturation as 25 °C blood has at " + f"{hi} kPa is closest to", f"{hi} * data['p50'][0] / data['p50'][2]", [(hi, "assumes that the pressure does not matter"), (hi * p50[0] / p50[1], "uses the 15 °C curve"), (hi * p50[2] / p50[0], "goes the wrong way"), (p50[0], "gives the pressure for half saturation"), (hi / 5, "divides by the ratio of the temperatures"), (hi * p50[0] / p50[2] * 0.6, "reads the curve too far left"), (hi * 1.5, "moves to a higher pressure"), (hi * 0.25, "reads the foot of the curve")], 1, "kPa",
              f"The 25 °C curve gives {sat(p50[2], hi):.0f} % at {hi} kPa. The 5 °C curve reaches {sat(p50[2], hi):.0f} % at about {hi * p50[0] / p50[2]:.1f} kPa.", "Go across, not up: same saturation on another curve.", skill="read-off", gap=0.35)])


def two_panel(rng, u):
    a = Ask(rng, u); d = u.data; mp, gfr, uo = d["map"], d["gfr"], d["uo"]; i, j = mp.index(100), mp.index(rng.choice([160, 180])); re = lambda k: gfr[k] - uo[k]; base = gfr[mp.index(100)]; ratio = mp[j] / 100
    d.update(i=i, j=j)
    u.more = "All of the filtrate that is not excreted is reabsorbed by the kidney. The kidney has no nerves or hormones reaching it, because it has been taken out of the body and only an artificial fluid flows through it."
    new = base * ratio - re(j)
    return asked([
        a.text("That GFR stays almost constant above about 90 mm Hg shows that this control", "arises inside the kidney itself.", [("depends on nerves from the brain.", "no nerves reach this kidney"), ("depends on hormones in the blood.", "only an artificial fluid flows through it"), ("depends on the heart slowing down.", "the kidney is isolated from the heart")], "The kidney was isolated, so whatever keeps GFR constant must be part of it.", "Ask what the method has removed."),
        a.text(f"Between 100 and {mp[j]} mm Hg urine flow rises about {uo[j] / uo[i]:.0f} times. Over the same range, the volume of fluid reabsorbed per minute", "changes by less than a tenth.", [("rises in step with urine flow.", "reabsorption is more than 100 mL min⁻¹ and could not rise several times while GFR is almost constant"), ("falls to about half its value.", "urine flow would then be more than 50 mL min⁻¹"), ("rises in step with the pressure.", "it cannot be larger than GFR, which hardly changes")],
               f"Reabsorbed = GFR – urine flow: about {re(i):.0f} and {re(j):.0f} mL min⁻¹.", "A small change in a large flow is a large change in a small one."),
        a.num(f"A drug removes the control of GFR, so that above 100 mm Hg GFR rises in proportion to pressure. The volume reabsorbed per minute stays as it is in Figure 1. At {mp[j]} mm Hg, urine flow would be closest to", f"data['gfr'][data['i']] * {ratio} - (data['gfr'][data['j']] - data['uo'][data['j']])", [(uo[j], "assumes that urine flow does not change"), (uo[j] * ratio, "multiplies urine flow by the ratio of pressures"), (base * ratio, "gives the new GFR"), (re(j), "gives the volume reabsorbed"), (new / 4, "loses a factor of four"), (new / 2, "adds only half of the extra filtrate"), (new * 1.5, "adds the old urine flow several times")], 0, "mL min⁻¹",
              f"GFR would be {base:.0f} × {ratio:g} = {base * ratio:.0f}, and {re(j):.0f} is still reabsorbed: about {new:.0f} mL min⁻¹ is left.", "Filtered minus reabsorbed.", gap=0.2),
        a.which(SUPPORTED, [("Most of the filtrate is reabsorbed at every pressure above 90 mm Hg.", True, "urine flow is a few mL min⁻¹ and GFR is more than 100"), ("Above 100 mm Hg, a rise in urine flow needs a similar rise in GFR.", False, "GFR hardly changes while urine flow rises several times"), (f"At {mp[j]} mm Hg, if reabsorption rose by only 5 %, urine flow would stop.", 0.05 * re(j) > uo[j], f"5 % of {re(j):.0f} is {0.05 * re(j):.1f}, and urine flow is {uo[j]:.1f} mL min⁻¹"), ("Below 80 mm Hg the kidney still keeps GFR constant.", False, "panel (a) falls steeply there"), ("The experiment leaves open whether nerves and hormones can change the curves.", True, "they were absent here, so their effect was not tested")], "", "Compare the scales of the two panels.")])


def bar_errors(rng, u):
    a = Ask(rng, u); d = u.data; m, se = d["means"], d["se"]; n = 8; k = rng.choice([2, 3]); d["k"] = k
    clear = lambda p, q: abs(m[p[0]][p[1]] - m[q[0]][q[1]]) > 2 * math.hypot(se[p[0]][p[1]], se[q[0]][q[1]]); diff = (m[0][1] - m[2][1]) - (m[0][0] - m[2][0])
    u.more = ("The standard error is inversely proportional to the square root of the number of rats in the group. Two means are called different only if the gap between them is more than twice √(a² + b²), where a and b are their standard errors.")
    u.tables = [("Table 1", ["treatment", "normal diet: mean (standard error)", "high-salt diet: mean (standard error)"], [[g, *(f"{m[i][j]:.0f} ({se[i][j]:.1f})" for j in (0, 1))] for i, g in enumerate(d["groups"])], "Pressures in mm Hg.")]
    group = lambda i, j: f"{'no drug' if i == 0 else 'the low dose' if i == 1 else 'the high dose'} on the {'high-salt' if j else 'normal'} diet"
    def compare(p, q):
        big = 2 * math.hypot(se[p[0]][p[1]], se[q[0]][q[1]]); return (f"The means for {group(*p)} and {group(*q)} are different.", clear(p, q), f"the gap is about {abs(m[p[0]][p[1]] - m[q[0]][q[1]]):.0f} and the limit is about {big:.0f} mm Hg")
    pool = [compare(p, q) for p, q in (((0, 1), (1, 1)), ((0, 0), (1, 0)), ((0, 1), (2, 1)), ((0, 0), (2, 0)), ((0, 0), (0, 1)), ((1, 1), (2, 1))) if abs(abs(m[p[0]][p[1]] - m[q[0]][q[1]]) - 2 * math.hypot(se[p[0]][p[1]], se[q[0]][q[1]])) > 1.5]
    return asked([
        a.num(f"The experiment is to be repeated with error bars 1/{k} as long. If the rats vary as much as before, the number of rats needed in each group is closest to", "8 * data['k']**2", [(n * k, "uses the factor without squaring it"), (n * math.sqrt(k), "takes the root of the factor"), (n * k ** 3, "cubes the factor"), (n, "assumes that the number has no effect"), (n / k, "uses fewer rats"), (n * k * k * 2, "doubles the answer"), (n * k * k / 2 + 1, "halves the answer")], 0, "",
              f"SE is proportional to 1/√n, so n must rise by {k}²: 8 × {k * k} = {8 * k * k}.", "To shrink the error k times, square k.", gap=0.12),
        a.which("According to the rule in the text, which of the following statements are correct?", pool, "", "Estimate √(a² + b²): it is a little larger than the longer bar.", skill="apply rule") if len(pool) >= 3 and any(ok for _, ok, _ in pool) else None,
        a.text("Rats that were given the drug also ate less food. To find out whether this explains their lower pressure, the most useful extra group would be rats given", "no drug, but as little food as the drugged rats.", [("no drug, and as much food as they wanted to eat.", "this is the control group that already exists"), ("the high dose, and the same small amount of food.", "eating less and the drug would still occur together"), ("a higher dose, and as much food as they wanted.", "eating less and the drug would still occur together")], "The new group must differ from the controls in food only. If its pressure falls as much, the food explains the effect.", "Change one thing at a time."),
        a.which(SUPPORTED, [("The drug has no effect in rats that eat a normal diet.", False, "the mean pressure falls with dose on the normal diet too"), ("The mechanism of the drug must act on the kidneys.", False, "only pressure was measured"), ("Salt raised the mean pressure in every treatment group.", all(r[1] > r[0] for r in m), "the high-salt bar is higher in all three groups"), ("A dose that brings high-salt rats down to the normal control level was not found.", m[2][1] > m[0][0], "even the high dose leaves the mean above the normal-diet control"),
                            *([("In these rats, the high dose lowered the mean pressure by more on the normal diet than on the high-salt diet.", diff < 0, f"the falls are about {m[0][0] - m[2][0]:.0f} and {m[0][1] - m[2][1]:.0f} mm Hg")] if abs(diff) > 3 else [])], "", "Separate what was measured from what might explain it.")])


def semilog_growth(rng, u):
    a = Ask(rng, u); d = u.data; tp, tq, lp, lq = d["td"]["strain P"], d["td"]["strain Q"], d["lag"]["strain P"], d["lag"]["strain Q"]; meet = (lp / tp - lq / tq) / (1 / tp - 1 / tq); T = rng.choice([180, 210]); d["T"] = T
    P, Q = (T - lp) / tp, (T - lq) / tq
    u.more = "Before growth begins there is a lag, when the number of cells does not change. Afterwards the cells divide steadily until the broth is used up. The two strains do not affect each other."
    return asked([
        a.num("Once growth has started, the two strains have equal numbers of cells again at a time closest to", "(data['lag']['strain P']/data['td']['strain P'] - data['lag']['strain Q']/data['td']['strain Q']) / (1/data['td']['strain P'] - 1/data['td']['strain Q'])", [(lp, "is the time when strain P starts to grow"), (lp + lq, "adds the two lags"), (meet - lp / 2, "forgets part of the lag"), (meet * 1.6, "reads a point where P is already well ahead"), (meet * 2, "doubles the time"), (lp / 2, "is the end of the lag of strain Q"), (meet * 3, "is near the end of growth")], 0, "min",
              f"Each has made the same number of doublings: (t – {lp})/{tp} = (t – {lq})/{tq}, which gives t = {meet:.0f} min.", "Two straight lines: start from each lag, and count doublings.", skill="read-off", gap=0.25),
        a.num("Strain Q is started with 8 times as many cells. While it is growing, it then reaches any given number of cells earlier than before, by a time closest to", "3 * data['td']['strain Q']", [(tq, "gives one doubling time"), (8 * tq, "multiplies the doubling time by 8"), (2 * tq, "counts two doublings"), (4 * tq, "counts four doublings"), (3 * tp, "uses strain P"), (lq, "gives the lag"), (tq / 2, "halves the doubling time"), (6 * tq, "doubles the answer")], 0, "min",
              f"8 = 2³, so three doublings of {tq} min are saved. The lag is the same in both cases.", "A head start is worth its number of doublings.", skill="log scale", gap=0.12),
        a.num(f"Equal numbers of the two strains are put into one flask at time 0. After {T} min, the share of strain P in the flask is closest to", "2**((data['T']-data['lag']['strain P'])/data['td']['strain P']) / (2**((data['T']-data['lag']['strain P'])/data['td']['strain P']) + 2**((data['T']-data['lag']['strain Q'])/data['td']['strain Q']))", [(0.5, "ignores the growth"), (P / (P + Q), "compares numbers of doublings instead of cells"), (2 ** Q / (2 ** P + 2 ** Q), "gives the share of strain Q"), (tq / (tp + tq), "compares doubling times"), (0.33, "gives P one part in three"), (0.99, "leaves almost no strain Q"), (0.25, "gives P one part in four"), (0.8, "stops the count of doublings too early")], 2, "",
              f"P has made {P:.1f} doublings and Q {Q:.1f}, so P : Q is 2^{P - Q:.1f} : 1 and the share of P is {2 ** P / (2 ** P + 2 ** Q):.2f}.", "Use the difference in doublings.", skill="log scale", top=1, gap=0.25),
        a.text("A drug makes the lag of strain Q longer but does not change its doubling time. In Figure 1, the rising part of the line for strain Q would", "start further to the right and keep the same slope.", [("start at the same place and have a smaller slope.", "the slope is set by the doubling time"), ("start further to the right and have a smaller slope.", "the slope is set by the doubling time"), ("start at the same place and have a larger slope.", "a longer lag delays the start of growth")], "The lag sets where growth starts, and the doubling time sets the slope.", "One property for the start, one for the slope.", skill="log scale"),
        a.which(SUPPORTED, [("If both strains are moved to fresh broth every 60 min, strain Q may grow better than strain P.", True, "strain P could spend all of its time in the lag, if each move starts a new lag"), ("At the end of its lag, strain P has fewer cells than strain Q.", True, f"strain Q has been growing since {lq} min"), ("Strain P adds the same number of cells in each hour of steady growth.", False, "it multiplies by the same factor, so it adds more each hour"),
                            ("A straight line on these axes shows a constant doubling time.", True, "equal steps up the log axis are equal factors"), ("Between 120 and 180 min, strain Q divides more often than strain P.", False, f"their doubling times are {tq} and {tp} min")], "", "On a log axis, slope means division rate.")])


def loglog_allometry(rng, u):
    a = Ask(rng, u); d = u.data; b = d["b"]; f, g = rng.choice([(16, 1000), (10, 100), (100, 1000)]); d.update(F=f, G=g)
    u.more = "Across mammals, the length of life L is proportional to M raised to the power (1 – b). A drug that is broken down in proportion to metabolic rate should be given in doses proportional to B."; e = 1 - b
    return asked([
        a.num(f"One mammal has {f} times the mass of another. The metabolic rate of the larger, divided by that of the smaller, is closest to", "data['F']**data['b']", [(f, "assumes that the rate is proportional to mass"), (f * b, "multiplies by the exponent"), (f ** (1 - b), "uses the exponent 1 – b"), (f ** 0.5, "takes the square root"), (f ** b * 1.8, "reads the line too high"), (f ** (1 + b), "uses the exponent 1 + b"), (1 / f ** b, "turns the ratio upside down"), (f ** b / 2.5, "reads the line too low")], 1, "",
              f"{f}^{b:g} = {f ** b:.1f}.", "Move along the line and count decades.", skill="log scale", gap=0.12),
        a.num(f"A dose of 1 mg per kilogram suits an animal of mass M. For an animal of mass {g}M, the dose per kilogram should be closest to", "data['G']**(data['b'] - 1)", [(1.0, "keeps the dose per kilogram the same"), (g ** -b, "uses b instead of b – 1"), (g ** (1 - b), "raises the dose instead of lowering it"), (1 / g, "divides by the ratio of the masses"), (g ** b / 100, "gives the ratio of the whole doses, wrongly scaled"), (b, "gives the exponent"), (g ** (b - 1) / 2.5, "divides once too often")], 3, "mg",
              f"The whole dose scales with M^{b:g}, so the dose per kilogram scales with M^(–{1 - b:.2f}): {g}^(–{1 - b:.2f}) = {g ** (b - 1):.2f} mg.", "Divide B by M before scaling.", skill="log scale", gap=0.12),
        a.text("The energy that each kilogram of a mammal's body uses at the resting rate during its whole life", "is about the same for all mammals, whatever their mass.", [("is greater for large mammals, because they live longer.", "their rate per kilogram is lower by the same factor"), ("is greater for small mammals, because they use energy faster.", "their lives are shorter by the same factor"), ("cannot be compared unless the value of a is known for each mammal.", "a is the same for all points on the line")], "Rate per kilogram scales with M^(b – 1) and life with M^(1 – b). The two factors cancel.", "Multiply the powers: the exponents add up to zero."),
        a.which(SUPPORTED, [("A species that lies above the line has a higher metabolic rate than expected for its mass.", True, "the line gives the expected rate"), ("Ten mammals of 1 kg together use more energy at rest than one mammal of 10 kg.", True, f"10 × a is more than a × 10^{b:g}"), ("On these axes, a line with twice the slope would mean twice the metabolic rate.", False, "the slope is the exponent b, and the height of the line sets the rate"), (f"If b were 1, the dose per kilogram would be the same for all mammals.", True, "B/M would not depend on M"), ("The line shows that a large body causes a low metabolic rate.", False, "the whole rate rises with mass, and the graph compares species")], "", "Work with B/M as well as with B.", skill="log scale")])


def dual_axis(rng, u):
    a = Ask(rng, u); d = u.data; O, T = d["O2"], d["T"]; full = lambda t: 468 / (31.6 + t); pct = [100 * o / full(t) for o, t in zip(O, T)]; h = rng.choice([4, 5, 6]) ; p, q = rng.choice([(20, 24), (21, 24), (20, 23)])
    night = (O[p] - O[q]) / (q - p); i, j = 9, 12; rise = (O[j] - O[i]) / (j - i); d.update(h_=h, p=p, q=q, i=i, j=j)
    u.more = "Water in contact with air holds a fixed amount of oxygen when it is saturated. This amount, S (mg L⁻¹), falls as the temperature T (°C) rises. When water holds more oxygen than S, oxygen passes from the water to the air. Sunset is at 19:00. The plants and animals in the pond respire at the same rate all day."; u.formulas = ["S = 468 / (31.6 + T)"]
    over = lambda k: pct[k] > 100; best = int(np.argmax(O)); hot = int(np.argmax(T)); clock = lambda x: f"{x:02d}:00"
    return asked([
        a.num(f"At {clock(h)}, the oxygen in the water, as a percentage of the saturated amount S, is closest to", f"100 * data['O2'][{h}] * (31.6 + data['T'][{h}]) / 468", [(100 * O[h] / full(T[best]), "uses the temperature of the afternoon"), (100 * O[best] / full(T[h]), "uses the oxygen of the afternoon"), (100 * O[h] / full(0), "ignores the temperature"), (100 * full(T[h]) / O[h], "turns the fraction upside down"), (100.0, "assumes that the water is saturated"), (O[h] * 4, "multiplies the reading by four"), (pct[h] * 1.6, "misreads the left axis")], 0, "%",
              f"T ≈ {T[h]:.1f} °C gives S = {full(T[h]):.1f} mg L⁻¹. The water holds {O[h]:.1f}, which is {pct[h]:.0f} %.", "Two readings and one formula.", skill="read-off", gap=0.12),
        a.num(f"Oxygen fell between {clock(p)} and {clock(q)} mainly because of respiration. The rate of respiration in the pond is closest to", f"(data['O2'][{p}] - data['O2'][{q}]) / {q - p}", [(O[p] - O[q], "forgets to divide by the time"), (O[q] / (q - p), "divides the final value by the time"), ((O[p] - O[q]) * (q - p), "multiplies by the time"), (night / 2.5, "divides by too long a time"), (night * 2, "reads the scale of temperature"), (night / 6, "divides by the whole night"), (night * 6, "adds up the whole night")], 2, "mg L⁻¹ h⁻¹",
              f"({O[p]:.1f} – {O[q]:.1f}) ÷ {q - p} = {night:.2f} mg L⁻¹ h⁻¹.", "Take the slope in the dark, when there is no photosynthesis.", skill="gradient/area", gap=0.45) if night > 0.1 else None,
        a.which(SUPPORTED, [("In the morning, photosynthesis makes oxygen faster than the measured rise in oxygen.", True, "respiration uses some of it at the same time"), (f"At {clock(best)}, oxygen passes from the water to the air.", over(best), f"the water holds {O[best]:.1f} mg L⁻¹, and S is {full(T[best]):.1f}"), ("Warming alone would make the oxygen content rise during the morning.", False, "warm water holds less oxygen when it is saturated"),
                            (f"At 05:00, oxygen passes from the air to the water.", not over(5), f"at 05:00 the water holds {O[5]:.1f} mg L⁻¹, and S is {full(T[5]):.1f}"), ("When the oxygen content is highest, photosynthesis is at its fastest.", False, "at the highest point the oxygen content is steady, so gains and losses are equal")], "", "Compare the reading with S at the same hour."),
        a.text("At the moment when the oxygen content reaches its highest value, the rate at which photosynthesis makes oxygen is", "equal to the rate at which respiration and the air remove it.", [("greater than the rate at which respiration and the air remove it.", "the oxygen content would still be rising"), ("smaller than the rate at which respiration and the air remove it.", "the oxygen content would already be falling"), ("zero, because the light has become too weak for photosynthesis.", "respiration would then make the oxygen content fall")], "At a maximum the curve is flat, so gain and loss are equal.", "Flat curve: what comes in equals what goes out.", skill="gradient/area")])


def dose_response(rng, u):
    a = Ask(rng, u); d = u.data; s, e, A, B = d["shift"], d["effB"], d["ec50A"], d["ec50B"]; k = rng.choice([4, 5]); d["k"] = k; up = B > 10 * A
    u.more = "C competes with A for the same receptors. In this situation the EC₅₀ of A is multiplied by the factor 1 + [C]/K, where K is a constant for C. B acts on the same receptors as A."
    r = lambda x: x / (1 + x)
    return asked([
        a.num(f"If the concentration of C were {k} times as large, the EC₅₀ of A would be multiplied, compared with A alone, by a factor closest to", "1 + data['k'] * (data['shift'] - 1)", [(s, "assumes that C has already had its full effect"), (s * k * k, "multiplies once too often"), (s / k, "divides by the increase in [C]"), (s * k ** 3, "multiplies twice too often"), (k, "gives the increase in [C] only"), (s * k * 100, "reads the shift two decades too large")], 0, "",
              f"1 + [C]/K = {s}, so [C]/K = {s - 1}. With {k} times as much C the factor is 1 + {k} × {s - 1} = {1 + k * (s - 1)}.", "Take away the 1 before scaling.", gap=0.6),
        a.num("The concentration of A is 9 times its EC₅₀, and C is absent. The response, as a percentage of the maximum, is closest to", "100 * 9 / (1 + 9)", [(50, "is the response at the EC₅₀"), (100, "assumes that the response is complete"), (75, "is the response at 3 times the EC₅₀"), (11, "takes one part in nine"), (33, "divides by three"), (10, "gives the share of receptors that are free"), (99, "treats 9 as 99")], 0, "%",
              "In Figure 1, moving about one decade to the right of the EC₅₀ takes A from 50 % to about 90 %.", "Response = x/(1 + x), where x is the number of EC₅₀ units.", skill="log scale", gap=0.08),
        a.which("A strip that already gives a full response to A is treated with more and more B, while A stays constant. Which of the following statements are correct?", [(f"With a very large amount of B, the response settles near {100 * e:.0f} %.", True, "B then holds nearly all of the receptors, and its own maximum is lower"), ("The response rises above 100 %, because two agonists are present.", False, "they share the same receptors"), ("B can act like an antagonist of A.", True, "it takes receptors from A and gives a smaller response"), ("The response falls to zero, as it would with a very large amount of C.", False, "B still produces a response of its own")], "", "Ask which drug holds the receptors in the end."),
        a.which(SUPPORTED, [("A large enough dose of A can overcome the effect of C.", True, "with C the curve still reaches 100 %"), ("C produces a contraction of its own at high concentrations.", False, "C was never given alone"), ("B needs a higher concentration than A to reach half of its own maximum.", B > A, "its curve has its middle further to the right"), ("A drug with a lower EC₅₀ always has a higher maximum response.", False, "position along the axis and height are independent"), (f"No concentration of B gives the response that A gives at 10 times its EC₅₀.", True, f"B never rises above {100 * e:.0f} %, and A gives about 91 %")], "", "Height is one property and position is another.")])


def lineweaver_burk(rng, u):
    a = Ask(rng, u); d = u.data; V, K, Vi, Ki = (d[k] for k in ("Vmax", "Km", "Vi", "Ki")); comp = d["type"] == "competitive"; p = rng.choice([80, 90, 75]); x = p / (100 - p); s = rng.choice([1, 3]); d.update(x=x, s=s)
    rate = lambda V, K, S: V * S / (K + S); rel = rate(Vi, Ki, s * K) / rate(V, K, s * K)
    u.more = "Vmax is proportional to the amount of enzyme in the mixture. Km does not depend on it."
    return asked([
        a.num(f"Without inhibitor, the reaction runs at {p} % of Vmax when [S] is closest to", "data['Km'] * data['x']", [(K, "gives 50 % of Vmax"), (K * p / 100, "multiplies Km by the percentage"), (K / x, "turns the ratio upside down"), (K * (x + 1), "adds one Km too many"), (K * (x - 1) if x > 1.5 else K / 2, "takes away one Km too many"), (K * x * 2, "doubles the answer"), (K * x * 4, "goes far beyond the value")], 1, "mmol L⁻¹",
              f"v/Vmax = [S]/(Km + [S]) = {p / 100}, so [S] = {x:g} Km = {x * K:.1f} mmol L⁻¹.", "Read v/Vmax as a share: S parts out of S + Km.", gap=0.45),
        a.num(f"[S] is {'equal to' if s == 1 else '3 times'} the Km measured without inhibitor. The rate with inhibitor, divided by the rate without it, is closest to", "(data['Vi'] / (data['Ki'] + data['s'] * data['Km'])) / (data['Vmax'] / (data['Km'] + data['s'] * data['Km']))", [(1.0, "assumes that the inhibitor has no effect"), (K / Ki, "compares only the values of Km"), (0.25, "divides by four"), (1 - rel, "gives the fraction of the rate that is lost"), (rel / 2, "halves the ratio"), (0.9, "makes the effect too small"), (0.15, "makes the effect too large")], 2, "",
              f"The rates are {rate(Vi, Ki, s * K):.0f} and {rate(V, K, s * K):.0f} µmol min⁻¹, so the ratio is {rel:.2f}.", "Read the lines at the same 1/[S] and divide.", gap=0.3, top=1),
        a.text("The amount of enzyme is doubled and the experiment without inhibitor is repeated. In a graph like Figure 1, the new line has", "half the slope and half the intercept at 1/[S] = 0.", [("the same slope and half the intercept at 1/[S] = 0.", "the slope is Km/Vmax, and Vmax has doubled"), ("half the slope and the same intercept at 1/[S] = 0.", "the intercept is 1/Vmax, and Vmax has doubled"), ("twice the slope and twice the intercept at 1/[S] = 0.", "a larger Vmax makes both smaller")], "Vmax doubles and Km stays, so Km/Vmax and 1/Vmax are both halved.", "Both terms contain 1/Vmax.", skill="apply rule"),
        a.which("The concentration of substrate is made very large. Which of the following statements are correct?", [("The rate without inhibitor comes close to Vmax.", True, "almost every enzyme molecule is then in use"), ("The effect of compound I almost disappears.", comp, "I " + ("competes with the substrate, so a large excess of substrate removes its effect" if comp else "lowers Vmax itself, so more substrate does not help")), ("The points lie close to the line 1/[S] = 0 in a graph like Figure 1.", True, "1/[S] is close to zero"), ("The Km of the enzyme becomes larger.", False, "Km is a property of the enzyme and does not depend on [S]")], "", "Large [S] means small 1/[S], so look at the intercepts.")])


EXAM = {f.__name__: f for f in (table_kinetics, structures, decay_points, spectrum, titration, energy_profile, free_body, graph_options, circuit, ray_optics, scatter_trend, multiseries_line, two_panel, bar_errors, semilog_growth, loglog_allometry, dual_axis, dose_response, lineweaver_burk)}
