"""Genetics generators: Punnett squares (one function per mode of inheritance) and pedigrees simulated under six modes.
Every key is counted from the cells of the square, or follows from genotypes that the pedigree forces."""
import itertools, math, os, re
import matplotlib.patches as mp
from gamsat_style import setup, save
from s3_diagrams import _blank
from unit import Unit, numeric_q, text_q

TOPIC = "biology – genetics"
P = "sum({} for g, p in data['{}']) / sum({} for g, p in data['{}'])"


def share(of, given="True", cells="cells"):
    """Expression for the share of a cross's cells that satisfy `of` (g = genotype, p = phenotype) among those that satisfy `given`."""
    return P.format(f"bool(({of}) and ({given}))", cells, f"bool({given})", cells)


def ratio(classes, cells="cells"):
    """Expression for the phenotype ratio in lowest terms, in the order of classes."""
    return f"(lambda n: ' : '.join(str(x // math.gcd(*n)) for x in n))([sum(p == c for g, p in data['{cells}']) for c in {classes!r}])"


def cross(mother, father, phenotype, ordered=False):
    """Gametes of each parent and [genotype, phenotype] for every cell, row by row. Parents are lists of allele pairs."""
    rows, cols = (list(dict.fromkeys(itertools.product(*parent))) for parent in (mother, father))
    join = (lambda a, b: a + b) if ordered else (lambda a, b: "".join(sorted((a, b))))
    genotypes = ["".join(join(a, b) for a, b in zip(r, c)) for r in rows for c in cols]
    return rows, cols, [[g, phenotype(g)] for g in genotypes]


def _square(out, rows, cols, labels, sides):
    n, m = len(rows), len(cols)
    fig, ax = _blank(max(2.7, 0.55 * m + 1), max(1.7, 0.55 * n + 0.9))
    for i in range(m + 1):
        ax.plot([i, i], [0, n], color="black", lw=0.8)
    for i in range(n + 1):
        ax.plot([0, m], [i, i], color="black", lw=0.8)
    for r, g in enumerate(rows):
        ax.text(-0.12, n - r - 0.5, "".join(g), ha="right", va="center", fontsize=9)
    for c, g in enumerate(cols):
        ax.text(c + 0.5, n + 0.1, "".join(g), ha="center", va="bottom", fontsize=9)
    ax.text(m / 2, n + 0.5, sides[1], ha="center", va="bottom", fontsize=8.5)
    ax.text(-0.75, n / 2, sides[0], ha="right", va="center", fontsize=8.5, rotation=90)
    for k, text in enumerate(labels):
        if text:
            ax.text(k % m + 0.5, n - k // m - 0.5, text, ha="center", va="center", fontsize=8 if m < 4 or len(text) < 5 else 7.5)
    ax.set_xlim(-1.2, m + 0.2); ax.set_ylim(-0.15, n + 0.9)
    path = os.path.join(out, "figure1.png")
    return path, save(fig, path, "Figure 1", kind="diagram")


def _start(out, style, title, text, mother, father, phenotype, sides=("eggs", "sperm"), ordered=False):
    """A unit with a partly completed square; the empty cells are for the reader to fill in."""
    setup(style)
    rows, cols, cells = cross(mother, father, phenotype, ordered)
    labels = [g if (k // len(cols) + k % len(cols)) % 3 == 0 else "" for k, (g, _) in enumerate(cells)]
    path, issues = _square(out, rows, cols, labels, sides)
    return Unit("punnett", title, TOPIC, text + " Figure 1 is a partly completed Punnett square for this cross.", figures=[(path, "Figure 1")],
                data={"cells": cells}, render_issues=issues, style=style)


def _num(u, stem, expr, wrongs, solution, shortcut, dp=2, unit="", skill="apply rule"):
    value = eval(expr, {"data": u.data, "math": math})
    return numeric_q(stem, value, wrongs, dp, unit, skill=skill, topic=TOPIC, solution=solution, shortcut=shortcut, recompute=expr)


def _ratio(rng, u, stem, classes, wrongs, solution, shortcut, cells="cells"):
    expr = ratio(classes, cells)
    return text_q(rng, stem, eval(expr, {"data": u.data, "math": math}), wrongs, skill="apply rule", topic=TOPIC, solution=solution, shortcut=shortcut, recompute=expr)


def _text(rng, stem, key, wrongs, solution, shortcut, skill="inference/assumption"):
    return text_q(rng, stem, key, wrongs, skill=skill, topic=TOPIC, solution=solution, shortcut=shortcut)


# ---- one gene ----

def complete_dominance(rng, out, style):
    who, dom, rec, a = rng.choice([("guinea pigs", "short-haired", "long-haired", "H"), ("fruit flies", "grey-bodied", "black-bodied", "G"), ("rabbits", "black", "brown", "B"), ("cattle", "hornless", "horned", "D")])
    het, n, k = a + a.lower(), rng.choice([2, 3]), rng.choice([4, 5, 6])
    u = _start(out, style, "Complete dominance", f"In {who}, allele {a} ({dom}) is completely dominant to allele {a.lower()} ({rec}). Two {het} animals are crossed.",
               [het], [het], lambda g: dom if a in g else rec)
    u.questions = [
        _num(u, f"One of the {dom} offspring is chosen at random. The probability that it is heterozygous is closest to", share(f"g == '{het}'", f"p == '{dom}'"),
             [(0.5, f"counts the {rec} cell, which has already been ruled out"), (0.75, f"gives the fraction of all offspring that are {dom}"), (0.25, "gives the fraction that are homozygous dominant"),
             (1.0, "assumes that all of them carry the recessive allele"), (1 / 3, "gives the fraction that are homozygous")],
             f"Three of the four cells are {dom}: one {a}{a} and two {het}. So 2 of 3 are heterozygous.", "Cross out the recessive cell first, then count."),
        _num(u, f"The probability that the first {n} offspring are all {dom} is closest to", f"({share(f'p == {dom!r}')}) ** {n}",
             [(0.75, "gives the chance for one offspring"), (0.25 ** n, f"gives the chance that all are {rec}"), (1 - 0.25 ** n, f"gives the chance that at least one is {dom}"),
             (0.5 ** n, "uses the chance for a heterozygote"), (1 - 0.75 ** n, f"gives the chance that at least one is {rec}")],
             f"Each offspring is independent: (3/4)^{n} = {0.75 ** n:.3f}.", "'All' means multiply the separate chances.", 3),
        _text(rng, f"A {dom} animal of unknown genotype is mated with a {rec} animal and produces {k} offspring, all {dom}. Which conclusion is best supported?",
              f"The parent is probably {a}{a}, but it could still be {het}.",
              [(f"The parent must be {a}{a}, because {het} always gives some {rec} young.", f"{het} gives {rec} young half of the time, not in every litter"),
               (f"The parent must be {het}, because all its young carry {a.lower()}.", f"the {a.lower()} in the young comes from the {rec} parent"),
               (f"Nothing can be said, because {a} hides the genotype.", f"the result is unlikely for {het}, so it does tell us something")],
              f"A {het} parent would give {k} {dom} young in a row with probability (1/2)^{k} = {0.5 ** k:.3f}: unlikely, not impossible.", "A run of one phenotype makes a genotype likely, never certain.")]
    return u


def incomplete_dominance(rng, out, style):
    who, red, pink, white = rng.choice([("snapdragons", "red", "pink", "white"), ("four-o'clock plants", "crimson", "rose", "white"), ("an ornamental poppy", "purple", "lilac", "white")])
    look = lambda g: {"RR": red, "RW": pink, "WW": white}[g]
    other = rng.choice(["RW", "WW"]); n = rng.choice([2, 3])
    u = _start(out, style, "Incomplete dominance", f"Flower colour in {who} is controlled by one gene with two alleles, R and W. RR plants are {red}, WW plants are {white} and RW plants are {pink}. "
               f"A {pink} plant is crossed with {'another ' + pink if other == 'RW' else 'a ' + white} plant.", ["RW"], [other], look, ("ovules", "pollen"))
    u.data["selfed"] = cross(["RW"], ["RW"], look)[2]
    pool = [("1 : 2 : 1", f"is the result of {pink} × {pink}"), ("0 : 1 : 1", f"is the result of {pink} × {white}"), ("3 : 0 : 1", "treats R as completely dominant"), ("1 : 1 : 1", "gives each colour one share without counting cells")]
    key = "1 : 2 : 1" if other == "RW" else "0 : 1 : 1"
    u.questions = [
        _ratio(rng, u, f"The expected ratio of {red} : {pink} : {white} offspring from the cross in Figure 1 is", [red, pink, white], [w for w in pool if w[0] != key],
               f"Fill in the cells: RW × {other} gives {', '.join(g for g, _ in u.data['cells'])}, which is {key}.", "With incomplete dominance the genotype ratio is the phenotype ratio."),
        _num(u, f"Two {pink} plants are crossed. The probability that the first {n} offspring are all {pink} is closest to", f"({share(f'p == {pink!r}', cells='selfed')}) ** {n}",
             [(0.5, "gives the chance for one offspring"), (0.25 ** n, "uses the chance of a homozygote"), (0.75 ** n, "uses the 3 : 1 ratio of complete dominance"),
             (1 - 0.5 ** n, f"gives the chance that at least one is not {pink}")],
             f"Half of the offspring of RW × RW are RW, so the chance is (1/2)^{n} = {0.5 ** n:.3f}.", "Multiply one half by itself.", 3),
        _text(rng, "Which observation is the best evidence that the alleles stay separate and do not blend permanently?", f"Two {pink} plants can have both {red} and {white} offspring.",
              [(f"Crossing {red} with {white} gives only {pink} offspring.", "permanent blending predicts this as well"), (f"Crossing two {white} plants gives only {white} offspring.", "both ideas predict this"),
               (f"{pink.capitalize()} plants contain less of the pigment than {red} plants do.", "describes the colour and says nothing about the alleles")],
              f"If the alleles had blended, {pink} plants could give only {pink} offspring. The return of {red} and {white} shows that R and W are intact.", "Look for the result that only one idea predicts.")]
    return u


def lethal_allele(rng, out, style):
    who, odd, usual, a = rng.choice([("cats", "tailless", "tailed", "M"), ("mice", "yellow", "grey", "A"), ("chickens", "short-legged", "long-legged", "D")])
    het, litter = a + a.lower(), rng.choice([4.0, 6.0, 8.0])
    young = "clutch" if who == "chickens" else "litter"; born = "hatch" if who == "chickens" else "are born"
    u = _start(out, style, "A recessive lethal allele", f"In a strain of {who}, animals with genotype {het} are {odd} and {a.lower()}{a.lower()} animals are {usual}. Embryos with genotype {a}{a} die early in development. Two {odd} animals are crossed.",
               [het], [het], lambda g: "dies" if g == a * 2 else odd if a in g else usual)
    u.data["litter"] = litter
    u.questions = [
        _ratio(rng, u, f"Among the young that {born}, the expected ratio of {odd} : {usual} is", [odd, usual],
               [("3 : 1", f"counts the {a}{a} embryos, which die"), ("1 : 1", f"is the ratio for {odd} × {usual}"), ("1 : 2", "reverses the two groups")],
               f"Of the four cells, {a}{a} is lost. The survivors are 2 {het} : 1 {a.lower()}{a.lower()}.", "Delete the lethal cell, then read the ratio."),
        _num(u, f"Crosses between {usual} animals give {litter:g} young per {young} on average. If nothing else affects survival, the mean {young} from {odd} × {odd} crosses is closest to", f"data['litter'] * {share('p != %r' % 'dies')}",
             [(litter, "forgets the embryos that die"), (litter / 2, f"removes the {het} embryos instead"), (litter / 4, "keeps only the lethal class"),
             (litter * 2 / 3, "uses the 2 : 1 ratio as the share that survives"), (litter * 1.25, "adds the lost quarter instead of removing it"), (litter * 4 / 3, "divides by 3/4 instead of multiplying")],
             f"One quarter of the embryos die, so {litter:g} × 3/4 = {litter * .75:g}.", "A 2 : 1 ratio and a litter one quarter smaller go together.", dp=1),
        _text(rng, f"A breeder cannot produce a true-breeding {odd} strain. The best explanation is that", f"every living {odd} animal is heterozygous.",
              [(f"the {odd} allele mutates back in each generation.", "the ordinary 2 : 1 ratio needs no mutation"), (f"{odd} animals are infertile.", "they produced the offspring in this cross"),
               (f"the {odd} phenotype is caused by the environment.", "it follows a fixed genetic ratio")],
              f"{a}{a} animals do not survive, so {odd} animals are always {het} and always produce some {usual} young.", "True-breeding needs a homozygote that can live.")]
    return u


ABO = {"A": [("Iᴬ", "Iᴬ"), ("Iᴬ", "i")], "B": [("Iᴮ", "Iᴮ"), ("Iᴮ", "i")], "AB": [("Iᴬ", "Iᴮ")], "O": [("i", "i")]}


def _abo(g):
    return "AB" if "ᴬ" in g and "ᴮ" in g else "A" if "ᴬ" in g else "B" if "ᴮ" in g else "O"


def multiple_alleles(rng, out, style):
    mother, father = rng.sample(rng.choice([[("Iᴬ", "i"), ("Iᴮ", "i")], [("Iᴬ", "Iᴮ"), ("i", "i")], [("Iᴬ", "i"), ("Iᴬ", "Iᴮ")], [("Iᴮ", "i"), ("Iᴬ", "Iᴮ")], [("Iᴬ", "Iᴮ"), ("Iᴬ", "Iᴮ")]]), 2)
    u = _start(out, style, "Multiple alleles and codominance", "Human ABO blood groups depend on one gene with three alleles. Iᴬ and Iᴮ are codominant, and both are dominant to i. "
               f"A woman with genotype {''.join(mother)} and a man with genotype {''.join(father)} are expecting a child.", [mother], [father], _abo)
    group = rng.choice(sorted({p for _, p in u.data["cells"]})); n = sum(p == group for _, p in u.data["cells"]); each = n / 4
    # father's groups that could, or could not, give this child: keep a mother and child for which exactly one group stands out
    fits = {(m, c): [f for f in ABO if any(_abo("".join(sorted((a, b)))) == c for gm in ABO[m] for a in gm for gf in ABO[f] for b in gf)] for m in ABO for c in ABO}
    m, c = rng.choice([k for k, v in fits.items() if len(v) in (1, 3)]); could = len(fits[m, c]) == 1
    answer = (fits[m, c] if could else [f for f in ABO if f not in fits[m, c]])[0]
    u.questions = [
        _num(u, f"The probability that the child has blood group {group} is closest to", share(f"p == '{group}'"), [(k / 4, f"would need {k} of the 4 cells, but {n} give group {group}") for k in (1, 2, 3, 0, 4) if k != n],
             f"The four cells are {', '.join(f'{g} ({p})' for g, p in u.data['cells'])}: {n} of 4 are group {group}.", "Write the blood group in each cell, then count."),
        _num(u, f"The probability that the couple's first two children both have group {group} is closest to", f"({share(f'p == {group!r}')}) ** 2",
             [(each, "gives the chance for one child"), (2 * each, "adds the chances instead of multiplying"), (each / 2, "halves the chance for one child"), (each ** 3, "gives the chance for three children")],
             f"The children are independent: {each:g} × {each:g} = {each ** 2:g}.", "Two independent events: multiply.", dp=3),
        _text(rng, f"In another family, a group {m} mother has a group {c} child. Which man {'could' if could else 'could not'} be the father?", f"a man of group {answer}",
              [(f"a man of group {f}", f"he {'cannot' if could else 'can'} pass on an allele that gives group {c} with this mother") for f in ABO if f != answer],
              f"Write the alleles each man can pass on and combine them with a gamete from a group {m} woman. {'Only' if could else 'All but'} group {answer} can give group {c}.", "Start from the child: which allele must come from the father?", "apply rule")]
    return u


def x_linked(rng, out, style):
    what, a = rng.choice([("red–green colour blindness", "ᴰ"), ("a form of haemophilia", "ᴴ"), ("a form of muscular dystrophy", "ᴹ")])
    D, d = "X" + a, "X" + {"ᴰ": "ᵈ", "ᴴ": "ʰ", "ᴹ": "ᵐ"}[a]
    father = rng.choice([D, d]); hit = lambda g: ("affected " if D not in g else "unaffected ") + ("son" if "Y" in g else "daughter")
    u = _start(out, style, "X-linked recessive inheritance", f"In humans, {what} is caused by a recessive allele {d} on the X chromosome; {D} is the normal allele. "
               f"A woman who is a carrier ({D}{d}) has children with {'an affected' if father == d else 'an unaffected'} man ({father}Y).", [(D, d)], [(father, "Y")], hit)
    all_carry = father == d
    u.questions = [
        _num(u, "The probability that the couple's next child is an affected boy is closest to", share("p == 'affected son'"),
             [(0.5, "gives the chance once the child is known to be a boy"), (0.125, "halves once more for sex, which the Y chromosome has already decided"), (0.75, "counts every cell except this one"),
             (0.0, "assumes that a boy cannot inherit the allele")],
             f"One of the four cells is {d}Y.", "The four cells already include sex.", dp=3),
        _num(u, "The probability that an unaffected daughter of this couple is a carrier is closest to", share(f"'{d}' in g", "p == 'unaffected daughter'"),
             [(2 / 3, "applies the 2 in 3 rule for an autosomal gene"), (0.25, "counts sons as well as daughters"), (0.5 if all_carry else 1.0, "uses the wrong X chromosome from the father"), (0.75, "uses a 3 : 1 ratio"),
             (1 / 3, "counts the unaffected son as well"), (0.0, "assumes that only sons can receive the allele")],
             f"Unaffected daughters are {'always ' + D + d + ', because the father gives every daughter ' + d if all_carry else D + D + ' or ' + D + d + ' in equal numbers'}.", "Look only at the unaffected daughters' cells."),
        _text(rng, "An affected woman has children with an unaffected man. Which outcome is expected?", "All sons are affected and all daughters are carriers.",
              [("Half of the sons and half of the daughters are affected.", "is the result for a carrier woman and an affected man"), ("All children are unaffected carriers.", "sons have one X, so they cannot be unaffected carriers"),
               ("All daughters are affected and no sons are.", "is the pattern of an X-linked dominant allele from the father")],
              f"{d}{d} × {D}Y: every son receives {d} from his mother, and every daughter receives {D} from her father and {d} from her mother.", "Sons get their only X from their mother.", "apply rule")]
    return u


def sex_influenced(rng, out, style):
    father = rng.choice(["Hh", "hh"])
    u = _start(out, style, "Sex-influenced inheritance", "In a breed of sheep, one autosomal gene controls horns. HH animals have horns and hh animals do not. Hh rams have horns, but Hh ewes do not. "
               f"An Hh ewe is crossed with an {father} ram.", ["Hh"], [father], lambda g: g)
    horned = lambda g, sex: g == "HH" or g == "Hh" and sex == "ram"
    u.data["cells"] = [[g, ("horned " if horned(g, sex) else "hornless ") + sex] for g, _ in u.data["cells"] for sex in ("ram", "ewe")]
    self_ = father == "Hh"
    u.questions = [
        _num(u, "The probability that a lamb of unknown sex will grow horns is closest to", share("p.startswith('horned')"),
             [(0.75, "treats H as dominant in both sexes"), (0.25, "treats H as recessive in both sexes"), (1.0, "assumes that every lamb inherits H")] if self_ else
             [(0.5, "treats H as dominant in both sexes"), (0.0, "treats H as recessive in both sexes"), (0.75, "gives the chance of being hornless")],
             "Rams: 3 of 4 have horns. Ewes: 1 of 4. Average: 1/2." if self_ else "Rams: Hh have horns, 2 of 4. Ewes: none are HH. Average: 1/4.", "Work out each sex separately, then average."),
        _num(u, "The probability that a ewe lamb from this cross will grow horns is closest to", share("p == 'horned ewe'", "p.endswith('ewe')"),
             [(0.75, "applies the rule for rams"), (0.5, "averages the two sexes"), (1.0, "assumes that every lamb inherits H")] if self_ else
             [(0.5, "applies the rule for rams"), (0.25, "averages the two sexes"), (0.75, "uses a 3 : 1 ratio")],
             f"A ewe needs HH. {'One of the four cells is HH.' if self_ else 'No cell is HH, because the ram has no H allele.'}", "The sex is given, so do not halve for it."),
        _text(rng, "A hornless ram is mated with a horned ewe. Which offspring are expected?", "All rams horned and all ewes hornless",
              [("All rams hornless and all ewes horned", "assumes sons copy the father and daughters the mother"), ("Half of each sex horned", "would need a heterozygous parent"), ("All lambs horned", "Hh ewes have no horns")],
              "A hornless ram must be hh and a horned ewe must be HH, so every lamb is Hh: horned if male, hornless if female.", "Turn each parent into a genotype first.", "apply rule")]
    return u


def imprinting(rng, out, style):
    mother, father = rng.choice([("Gg", "Gg"), ("Gg", "GG"), ("GG", "Gg")]); via = rng.choice(["son", "daughter"])
    u = _start(out, style, "Genomic imprinting", "For a certain growth gene, the copy inherited from the mother is always switched off, whatever its sequence, and only the copy from the father is expressed. "
               "Allele G works and allele g does not. A person who expresses no working copy has a growth disorder. "
               f"In Figure 1 the mother's allele is written first. The mother is {mother} and the father is {father}.", [mother], [father], lambda g: "affected" if g[1] == "g" else "unaffected", ordered=True)
    hit = father == "Gg"
    u.questions = [
        _num(u, "The probability that a child of this couple is affected is closest to", share("p == 'affected'"),
             [(0.25, "treats g as an ordinary recessive allele"), (0.75, "treats g as a dominant allele"), (0.0 if hit else 0.5, "switches off the father's copy instead of the mother's"), (1.0, "assumes that every child inherits g")],
             f"Only the father's allele counts. He is {father}, so {'half' if hit else 'none'} of the children receive g from him.", "Ignore the mother's alleles completely."),
        _num(u, f"An unaffected Gg woman has a {via} with a GG man. Later, this {via} has a child with a GG partner. The probability that this grandchild is affected is closest to", "0.5 * 0.5 * 1" if via == "son" else "0.5 * 0.5 * 0",
             [(0.5, "forgets one of the two transmissions"), (0.125, "adds a third transmission"), (0.0 if via == "son" else 0.25, f"uses the rule for a {'daughter' if via == 'son' else 'son'}"), (0.75, "gives the chance of not inheriting g twice")],
             (f"The son inherits g with probability 1/2 and passes it on with probability 1/2. From a father it is expressed: 1/4." if via == "son" else "Whatever the daughter passes on comes from a mother, so it is switched off. The GG father supplies the working copy: 0."),
             "Ask who passes the allele to the last child: a man or a woman?", dp=3),
        _text(rng, "Which observation would best distinguish this pattern from ordinary recessive inheritance?", "Gg people are affected only if g came from their father.",
              [("Affected people can have two parents who are both unaffected.", "is true of both patterns"), ("Men and women are affected in roughly equal numbers.", "is true of both patterns"), ("Two gg parents have children who are all affected.", "is true of both patterns")],
              "With an ordinary recessive allele, every Gg person is unaffected, whichever parent g came from. Here the parent of origin matters.", "Imprinting shows up as a difference between reciprocal crosses.")]
    return u


def incomplete_penetrance(rng, out, style):
    pen = rng.choice([0.6, 0.7, 0.8])
    u = _start(out, style, "Incomplete penetrance", f"A rare disorder is caused by a dominant allele A. Only {pen * 100:.0f} % of people who have the genotype Aa ever develop the disorder; the rest stay healthy. "
               "People with genotype aa never develop it. A woman with genotype Aa has children with an aa man.", ["Aa"], ["aa"], lambda g: "at risk" if "A" in g else "safe")
    u.data["penetrance"] = pen; at_risk = share("p == 'at risk'")
    u.questions = [
        _num(u, "The probability that a child of this couple develops the disorder is closest to", f"{at_risk} * data['penetrance']",
             [(0.5, "gives the chance of inheriting A, not of being affected"), (pen, "assumes that every child inherits A"), ((1 - pen) / 2, "gives the chance of having A and staying healthy"),
             (pen / 4, "treats the allele as recessive"), (1 - pen / 2, "gives the chance of staying healthy")],
             f"Inherit A: 1/2. Then develop the disorder: {pen:g}. Together {pen / 2:.2f}.", "Two steps, so multiply."),
        _num(u, "One of their adult children is healthy and is past the age at which the disorder appears. The probability that this person carries A is closest to",
             f"{at_risk} * (1 - data['penetrance']) / (1 - {at_risk} * data['penetrance'])",
             [(0.5, "ignores the information that the person is healthy"), ((1 - pen) / 2, "forgets to divide by the chance of being healthy"), (1 - pen, "assumes that the person has A"), (pen / 2, "gives the chance of being affected"),
             ((1 - pen) * pen / 2, "multiplies by the chance of being affected as well"), ((1 - pen) / 4, "halves twice for inheritance")],
             f"Healthy with A: 1/2 × {1 - pen:.1f} = {(1 - pen) / 2:.2f}. Healthy in total: {(1 - pen) / 2:.2f} + 0.50 = {1 - pen / 2:.2f}. Divide: {(1 - pen) / 2 / (1 - pen / 2):.2f}.", "Imagine 100 children: count the healthy ones, then the carriers among them."),
        _text(rng, "A healthy man has an affected mother and an affected daughter. His partner has no family history. The best explanation is that he", "carries A but does not show its effect.",
              [("has a new mutation that only his daughter shows.", "his affected mother already explains where the allele came from"), ("is homozygous for a recessive allele.", "the disorder is caused by a dominant allele"), ("inherited the disorder on his Y chromosome.", "his mother and daughter have no Y chromosome")],
              "The allele passed from the mother through him to his daughter, so he must carry it. Incomplete penetrance lets a generation look skipped.", "A dominant disorder that skips a generation: think of penetrance.")]
    return u


# ---- two or more genes ----

def independent_assortment(rng, out, style):
    who, (a, dom1, rec1), (b, dom2, rec2) = rng.choice([("pea plants", ("R", "round", "wrinkled"), ("G", "yellow", "green")), ("tomato plants", ("T", "tall", "dwarf"), ("H", "hairy", "smooth"))])
    het1, het2 = a + a.lower(), b + b.lower(); rr = b.lower() * 2
    other, key = rng.choice([([het1, het2], "9 : 3 : 3 : 1"), ([a.lower() * 2, rr], "1 : 1 : 1 : 1"), ([het1, rr], "3 : 3 : 1 : 1")])
    look = lambda g: f"{dom1 if a in g else rec1} {dom2 if b in g else rec2}"; total = rng.choice([160, 320, 480])
    u = _start(out, style, "Independent assortment of two genes", f"In {who}, {dom1} (allele {a}) is dominant to {rec1} ({a.lower()}), and {dom2} (allele {b}) is dominant to {rec2} ({b.lower()}). The two genes are on different chromosomes. "
               f"A plant with genotype {het1}{het2} is crossed with one of genotype {''.join(other)}.", [het1, het2], other, look, ("ovules", "pollen"))
    u.data["total"] = total; classes = [f"{x} {y}" for x in (dom1, rec1) for y in (dom2, rec2)]
    frac = sum(p == classes[1] for _, p in u.data["cells"]) / len(u.data["cells"])
    why = {"9 : 3 : 3 : 1": f"is the ratio when both plants are {het1}{het2}", "1 : 1 : 1 : 1": f"is the ratio for a cross with {a.lower() * 2}{rr}", "3 : 3 : 1 : 1": f"is the ratio for a cross with {het1}{rr}", "3 : 1 : 3 : 1": f"is the ratio for a cross with {a.lower() * 2}{het2}"}
    u.questions = [
        _ratio(rng, u, f"The expected ratio of {' : '.join(classes)} offspring is", classes, [w for w in why.items() if w[0] != key],
               f"Take one gene at a time and multiply. The answer is {key}.", "Two one-gene ratios multiplied together give the two-gene ratio."),
        _num(u, f"Of {total} offspring, the number expected to be {dom1} and {rec2} is closest to", f"data['total'] * {share(f'p == {classes[1]!r}')}",
             [(total * f, w) for f, w in ((9 / 16, f"is the number with both dominant traits when both plants are {het1}{het2}"), (1 / 16, "is the smallest class of a 9 : 3 : 3 : 1 ratio"), (3 / 16, "uses the 9 : 3 : 3 : 1 ratio"), (1 / 4, "shares the offspring equally between the four classes"), (3 / 4, f"counts every {dom1} plant"), (3 / 8, "uses the wrong second parent")) if abs(f - frac) > 0.01],
             f"P({dom1}) × P({rec2}) = {frac:g}, and {frac:g} × {total} = {frac * total:g}.", "Multiply the two one-gene chances, then multiply by the total.", dp=0),
        _text(rng, f"In a different species, a cross between a plant heterozygous for two genes and a double recessive plant gives 410, 402, 91 and 97 offspring in the four classes. This suggests that the two genes", "are close together on one chromosome.",
              [("are on different chromosomes.", "would give four equal classes"), ("control the same trait.", "four separate classes are seen, so both traits are visible"), ("each have a lethal recessive allele.", "a lethal allele would remove classes, not make two of them common")],
              "Independent genes would give about 250 in each class. Two common parental classes and two rare recombinant classes mean linkage.", "Two large classes and two small ones: linked genes.")]
    return u


def linkage(rng, out, style):
    setup(style)
    where, who, sides, a, b, one, two = rng.choice([("fly", "female", ("sperm", "eggs"), "B", "G", "grey body", "normal wings"), ("pea", "plant", ("pollen", "ovules"), "A", "E", "purple flowers", "long pollen"),
                                                    ("beetle", "female", ("sperm", "eggs"), "R", "T", "red eyes", "smooth bristles")])
    total, r = rng.choice([800, 1000, 1200]), rng.choice([8, 12, 16, 20, 24]); al, bl = a.lower(), b.lower()
    rec, wobble = round(total * r / 200), rng.choice([2, 4, 6]); parental = total // 2 - rec
    counts = {a + b: parental + wobble, al + bl: parental - wobble, a + bl: rec + wobble // 2, al + b: rec - wobble // 2}
    labels = [f"{g[0]}{al}{g[1]}{bl}\n{n}" for g, n in counts.items()]
    path, issues = _square(out, [(al + bl,)], [(g,) for g in counts], labels, sides)
    u = Unit("punnett", "Linked genes and recombination", TOPIC, f"In a species of {where}, allele {a} ({one}) is dominant to {al}, and allele {b} ({two}) is dominant to {bl}. A {who} with genotype {a}{al}{b}{bl} received {a}{b} from one parent and {al}{bl} from the other. "
             f"This individual is crossed with one that is {al}{al}{bl}{bl}. Figure 1 shows the offspring genotypes and the number of each among {total} offspring. The recombination frequency is the percentage of offspring that received a new combination of alleles from the double heterozygote.",
             figures=[(path, "Figure 1")], data={"counts": counts, "total": total}, render_issues=issues, style=style)
    rf = 100 * 2 * rec / total; new = f"(data['counts']['{a + bl}'] + data['counts']['{al + b}'])"
    u.questions = [
        _num(u, "The recombination frequency between the two genes is closest to", f"100 * {new} / data['total']",
             [(rf / 2, "counts only one of the two recombinant classes"), (100 - rf, "counts the parental classes"), (rf * 2, "doubles the recombinant classes"), (50, "is the value for unlinked genes"),
             (100 * rf / (100 - rf), "divides by the parental classes only"), (rf / 4, "halves once too often")],
             f"The new combinations are {a + bl} and {al + b}: ({counts[a + bl]} + {counts[al + b]}) / {total} = {rf:.0f} %.", "The two smallest classes are the recombinants.", dp=0, unit="%", skill="read-off"),
        _num(u, "If the genes were on different chromosomes, the number of offspring expected in each class would be closest to", "data['total'] / 4",
             [(total / 2, "allows for two classes only"), (total / 16, "uses the 16 cells of a cross between two double heterozygotes"), (total * 3 / 4, "uses a 3 : 1 ratio"),
             (min(counts.values()), "gives the smallest number in Figure 1"), (total * 3 / 16, "uses the 9 : 3 : 3 : 1 ratio"), (max(counts.values()), "gives the largest number in Figure 1")],
             f"Independent genes give the four kinds of gamete in equal numbers: {total} / 4 = {total // 4}.", "Four equally likely gametes.", dp=0),
        _num(u, f"Another {a}{al}{b}{bl} individual received {a}{bl} from one parent and {al}{b} from the other. The percentage of its gametes that are {a}{b} is closest to", f"100 * {new} / data['total'] / 2",
             [((100 - rf) / 2, f"treats {a}{b} as a parental combination"), (rf, f"counts both recombinant classes, {a}{b} and {al}{bl}"), (25, "assumes independent assortment"), (50, "treats all gametes as either {} or {}".format(a + b, al + bl)),
             (rf / 4, "halves once too often")],
             f"Now {a}{b} is a recombinant. Recombinants make up {rf:.0f} % of gametes, shared equally by {a}{b} and {al}{bl}: {rf / 2:.0f} %.", "First decide which gametes are parental in this individual.", dp=0, unit="%")]
    return u


def _two_genes(rng, out, style, title, text, loci, look, classes, ratios, tests, extra, sides=("eggs", "sperm")):
    """Both genes affect one trait. ratios / tests: wrong ratios for the cross shown and for a cross with the double recessive."""
    both = [x + x.lower() for x in loci]; low = [x.lower() * 2 for x in loci]
    u = _start(out, style, title, f"{text} The two genes are on different chromosomes. Two individuals with genotype {''.join(both)} are crossed.", both, both, look, sides)
    u.data["test"] = cross(both, low, look)[2]
    names, count = " : ".join(classes), lambda cells: ", ".join(f"{sum(p == c for _, p in cells)} {c}" for c in classes)
    more = [_ratio(rng, u, f"If an individual with genotype {''.join(both)} were crossed with one with genotype {''.join(low)}, the expected ratio of {names} would be", classes, tests,
                   f"The four equally likely offspring are {', '.join(dict.fromkeys(g for g, _ in u.data['test']))}: {count(u.data['test'])}.", "Only one parent varies, so there are four cells.", "test"), *extra(u)]
    u.questions = [_ratio(rng, u, f"The expected ratio of {names} offspring from the cross in Figure 1 is", classes, ratios, f"Count the 16 cells: {count(u.data['cells'])}.", "Start from 9 : 3 : 3 : 1 and merge the classes that look the same."), *rng.sample(more, 2)]
    return u


def recessive_epistasis(rng, out, style):
    who, black, brown, pale = rng.choice([("retriever dogs", "black", "brown", "golden"), ("mice", "black", "brown", "white")])
    look = lambda g: pale if "E" not in g else black if "B" in g else brown
    return _two_genes(rng, out, style, "Recessive epistasis", f"Coat colour in {who} depends on two genes. Allele B ({black} pigment) is dominant to b ({brown}). At least one E allele is needed for any pigment to reach the hair, so ee animals are {pale} whatever their B genotype.",
        "BE", look, [black, brown, pale], [("9 : 3 : 3", "leaves out the bbee animals"), ("12 : 3 : 1", "lets a dominant allele do the masking"), ("9 : 6 : 1", f"merges the two single-dominant classes instead of the two {pale} ones")],
        [("1 : 1 : 1", "leaves out one of the ee classes"), ("2 : 1 : 1", f"merges the wrong pair: {pale}, not {black}, has two genotypes"), ("9 : 3 : 4", "is the ratio when both parents are heterozygous")],
        lambda u: [_num(u, f"The fraction of the {pale} offspring in Figure 1 that carry at least one B allele is closest to", share("'B' in g", f"p == '{pale}'"),
                        [(0.25, "gives the fraction that are bb"), (0.5, "assumes that B and b are equally common phenotypes"), (3 / 16, f"divides by all offspring, not by the {pale} ones")],
                        f"The {pale} cells are 1 BBee, 2 Bbee and 1 bbee: 3 of 4 carry B.", "Within ee, B_ : bb is 3 : 1."),
                   _num(u, f"The fraction of the {brown} offspring in Figure 1 that can have {pale} young when mated with an ee animal is closest to", share("'Ee' in g", f"p == '{brown}'"),
                        [(1 / 3, "gives the fraction that are EE"), (3 / 16, f"gives the fraction of all offspring that are {brown}"), (1.0, f"assumes that every {brown} animal carries e")],
                        f"The {brown} cells are 1 bbEE and 2 bbEe. Only bbEe carries e: 2 of 3.", "Among the dominant phenotype, two in three are heterozygous."),
                   _text(rng, f"A {pale} animal is mated with a {brown} animal. All of the many offspring are {black}. The {pale} parent is most likely", "BBee",
                         [("bbee", f"would supply no B allele, so no {black} young"), ("Bbee", f"would give some {brown} young"), ("BbEe", f"would not be {pale}")],
                         f"The {brown} parent is bb, so every B comes from the {pale} parent, which must be BBee.", "If all young show a dominant trait, one parent supplies the allele every time.")])


def dominant_epistasis(rng, out, style):
    who, one, two = rng.choice([("summer squash", "yellow", "green"), ("a species of gourd", "orange", "green")])
    look = lambda g: "white" if "A" in g else one if "B" in g else two
    return _two_genes(rng, out, style, "Dominant epistasis", f"Fruit colour in {who} depends on two genes. One dominant A allele blocks pigment production, so the fruit is white whatever the other gene is. In aa plants, allele B gives {one} fruit and bb gives {two} fruit.",
        "AB", look, ["white", one, two], [("9 : 3 : 4", "lets a recessive genotype do the masking"), ("9 : 6 : 1", "merges the two single-dominant classes"), ("3 : 12 : 1", f"swaps white and {one}")],
        [("1 : 2 : 1", f"merges the wrong pair: white, not {one}, has two genotypes"), ("1 : 1 : 1", "leaves out one of the white genotypes"), ("12 : 3 : 1", "is the ratio when both parents are heterozygous")],
        lambda u: [_num(u, f"The fraction of the {one} plants in Figure 1 that would breed true for {one} fruit when self-pollinated is closest to", share("g == 'aaBB'", f"p == '{one}'"),
                        [(2 / 3, "gives the fraction that are Bb"), (3 / 16, f"gives the fraction of all plants that are {one}"), (1 / 16, "divides by all 16 cells"), (0.5, "assumes that BB and Bb are equally common")],
                        f"The {one} cells are 1 aaBB and 2 aaBb. Only aaBB breeds true: 1 of 3.", "One in three of the dominant phenotype is homozygous."),
                   _num(u, "The fraction of the white plants in Figure 1 that carry at least one B allele is closest to", share("'B' in g", "p == 'white'"),
                        [(0.25, "gives the fraction that are bb"), (9 / 16, "divides by all 16 cells"), (0.5, "assumes that B is present in half of the plants")],
                        "Of the 12 white cells, 9 are A_B_ and 3 are A_bb: 9/12.", "The second gene still assorts 3 : 1 inside the white class."),
                   _text(rng, f"Two white plants are crossed and some offspring have {two} fruit. Both parents must", "be Aa and carry a b allele.",
                         [("be AA and carry a b allele.", "AA parents would give only white fruit"), ("be aa and carry a b allele.", "aa plants are not white"), ("be Aa and have no b allele.", f"{two} fruit needs bb")],
                         f"{two.capitalize()} fruit is aabb, so each parent gave a and b. Being white, each parent also has A.", "Write the offspring genotype and split it between the parents.")], ("ovules", "pollen"))


def complementary_genes(rng, out, style):
    who, colour = rng.choice([("sweet peas", "purple"), ("a species of clover", "red"), ("a species of lupin", "blue")])
    look = lambda g: colour if "A" in g and "B" in g else "white"
    return _two_genes(rng, out, style, "Complementary genes", f"The {colour} flower pigment of {who} is made in two steps. Allele A is needed for the enzyme of the first step and allele B for the enzyme of the second. Alleles a and b make no enzyme. Flowers without pigment are white.",
        "AB", look, [colour, "white"], [("15 : 1", "assumes that either gene alone is enough"), ("3 : 1", "considers one gene only"), ("13 : 3", "lets one gene suppress the other")],
        [("3 : 1", "assumes that either gene alone is enough"), ("1 : 1", "considers one gene only"), ("9 : 7", "is the ratio when both parents are heterozygous")],
        lambda u: [_num(u, "The fraction of the white plants in Figure 1 that are homozygous for both genes is closest to", share("g in ('AAbb', 'aaBB', 'aabb')", "p == 'white'"),
                        [(1 / 7, "counts aabb only"), (3 / 16, "divides by all 16 cells"), (4 / 7, "gives the fraction that are not homozygous")],
                        "The 7 white cells are 1 AAbb, 2 Aabb, 1 aaBB, 2 aaBb and 1 aabb. Three are homozygous for both genes: 3/7.", "List the white genotypes before you count."),
                   _num(u, f"The fraction of the {colour} plants in Figure 1 that would breed true is closest to", share("g == 'AABB'", f"p == '{colour}'"),
                        [(1 / 16, "divides by all 16 cells"), (4 / 9, "gives the fraction that are AaBb"), (1 / 3, "considers one gene only")],
                        f"Nine cells are {colour} and only AABB breeds true: 1/9.", "One in three for each gene: 1/3 × 1/3."),
                   _text(rng, f"Two true-breeding white lines are crossed and all the offspring are {colour}. The best explanation is that", "each line lacks a different enzyme.",
                         [("both lines lack the same enzyme.", "all offspring would lack it too"), (f"the {colour} allele is recessive.", "the offspring are heterozygous and still show the colour"), ("a new mutation occurred in each offspring.", "far too unlikely to happen in all of them")],
                         "AAbb × aaBB gives AaBb: each parent supplies the working allele that the other lacks.", "Two mutants that restore each other have faults in different genes.")], ("ovules", "pollen"))


def duplicate_genes(rng, out, style):
    who, usual, rare = rng.choice([("shepherd's purse, a small weed,", "triangular", "oval"), ("a species of cress", "winged", "wingless")])
    look = lambda g: usual if "A" in g or "D" in g else rare
    return _two_genes(rng, out, style, "Duplicate dominant genes", f"The seed capsules of {who} are {usual} or {rare}. Two genes make the same enzyme. One working allele of either gene (A or D) is enough for a {usual} capsule. Alleles a and d do not work.",
        "AD", look, [usual, rare], [("9 : 7", "assumes that both genes are needed"), ("3 : 1", "considers one gene only"), ("13 : 3", "lets one gene suppress the other")],
        [("1 : 3", "assumes that both genes are needed"), ("1 : 1", "considers one gene only"), ("15 : 1", "is the ratio when both parents are heterozygous")],
        lambda u: [_num(u, f"The fraction of the {usual} plants in Figure 1 that have a working allele of both genes is closest to", share("'A' in g and 'D' in g", f"p == '{usual}'"),
                        [(3 / 4, "considers one gene only"), (6 / 15, "gives the fraction with only one working gene"), (1.0, "assumes that both genes are needed")],
                        f"Of the 15 {usual} cells, 9 are A_D_: 9/15.", f"Drop the {rare} cell from the total."),
                   _num(u, f"Two AaDd plants are crossed and one {usual} offspring is chosen at random. The probability that it is AaDd is closest to", share("g == 'AaDd'", f"p == '{usual}'"),
                        [(1 / 15, "counts one cell only"), (9 / 15, "counts every plant with both working genes"), (0.5, "considers one gene only")],
                        f"Four of the 15 {usual} cells are AaDd: 4/15.", "The double heterozygote fills 4 of 16 cells."),
                   _text(rng, f"A gene is knocked out in a true-breeding {usual} plant, but its capsules remain {usual}. The best explanation is that", "the second gene still makes the enzyme.",
                         [("the enzyme is not needed for the shape.", f"aadd plants are {rare}, so it is needed"), ("the knocked-out gene was recessive.", "the allele removed was a working one"), ("both genes must be active together.", "one gene was enough here")],
                         "The genes duplicate each other, so losing one has no visible effect.", "No effect from one loss, an effect from two: a backup gene.")], ("ovules", "pollen"))


def polygenic(rng, out, style):
    base, step, genes = rng.choice([10, 12, 15]), rng.choice([4, 5, 6]), rng.choice([3, 4])
    caps = "sum(x.isupper() for x in g)"
    u = _start(out, style, "Polygenic inheritance", f"Stem height in a grass depends on two genes on different chromosomes. An aabb plant is {base} cm tall. Each A or B allele adds {step} cm, and a and b add nothing. Two AaBb plants are crossed.",
               ["Aa", "Bb"], ["Aa", "Bb"], lambda g: f"{base + step * sum(x.isupper() for x in g)} cm", ("ovules", "pollen"))
    u.data |= {"base": base, "step": step}
    u.questions = [
        _num(u, "The fraction of offspring that are the same height as the parents is closest to", share(f"{caps} == 2"),
             [(0.25, "counts AaBb only and misses AAbb and aaBB"), (0.5, "assumes that half of the offspring match the parents"), (9 / 16, "counts plants with both dominant phenotypes"),
             (3 / 16, "counts only half of the matching cells"), (1 / 16, "counts one cell only"), (3 / 4, "uses the 3 : 1 ratio for one gene")],
             f"The parents have two adding alleles ({base + 2 * step} cm). Six of 16 cells have two: 4 AaBb, 1 AAbb and 1 aaBB.", "Count capital letters, not genotypes."),
        _num(u, "The height of an AABb plant is closest to", "data['base'] + 3 * data['step']",
             [(base + 2 * step, "treats each gene as completely dominant"), (base + 4 * step, "counts four adding alleles"), (3 * step, f"forgets the {base} cm that every plant has"), (base + step, "counts one adding allele"),
             (base + 6 * step, "counts each adding allele twice"), (3 * (base + step), f"adds the {base} cm three times")],
             f"{base} + 3 × {step} = {base + 3 * step} cm.", "Base plus the number of capitals times the step.", dp=0, unit="cm"),
        _num(u, f"A related grass has {genes} such genes with equal effects. A plant heterozygous for all of them is self-pollinated. The number of different heights expected among the offspring is", f"2 * {genes} + 1",
             [(2 ** genes, "gives the number of kinds of gamete"), (3 ** genes, "gives the number of genotypes, many of which are equally tall"), (2 * genes, "forgets the plant with no adding alleles"), (4 ** genes, "gives the number of cells in the square"),
             (genes + 1, "allows for the dominant phenotypes only"), (genes, "allows for one height for each gene")],
             f"The offspring have from 0 to {2 * genes} adding alleles: {2 * genes + 1} heights.", "Count from zero to twice the number of genes.", dp=0)]
    return u


PUNNETT = {f.__name__: f for f in (complete_dominance, incomplete_dominance, multiple_alleles, x_linked, lethal_allele, sex_influenced, imprinting, incomplete_penetrance,
                                   independent_assortment, linkage, recessive_epistasis, dominant_epistasis, complementary_genes, duplicate_genes, polygenic)}


def gen_punnett(rng, out, style, variant=None):
    return PUNNETT[variant or rng.choice(list(PUNNETT))](rng, out, style)


# ---- pedigrees ----
# A person is a dict: sex, aff (affected), father, mother (None for people who married in), gen, x. Genotypes are pairs (from the mother, from the father);
# 1 = the disorder allele, and None stands for the Y chromosome or, for Y-linked and mitochondrial genes, for "no copy from this parent".

MODES = {"autosomal_recessive": "autosomal recessive", "autosomal_dominant": "autosomal dominant", "x_linked_recessive": "X-linked recessive",
         "x_linked_dominant": "X-linked dominant", "y_linked": "Y-linked", "mitochondrial": "mitochondrial"}
BY_CHANCE = ("x_linked_dominant", "y_linked", "mitochondrial")  # autosomal dominant can imitate these, but only by luck
FOUNDERS = {  # father, mother, then possible people who marry in (men, women)
    "autosomal_recessive": ((0, 1), (1, 0), [(0, 0), (0, 1)], [(0, 0), (0, 1)]), "autosomal_dominant": ((0, 1), (0, 0), [(0, 1), (0, 0)], [(0, 1), (0, 0)]),
    "x_linked_recessive": ((0, None), (0, 1), [(0, None)], [(0, 0)]), "x_linked_dominant": ((1, None), (0, 0), [(0, None)], [(0, 0)]),
    "y_linked": ((None, 1), (None, None), [(None, 0)], [(None, None)]), "mitochondrial": ((0, None), (1, None), [(0, None)], [(0, None)])}


def _child(rng, mode, sex, father, mother):
    if mode == "y_linked":
        return (None, father[1] if sex == "M" else None)
    if mode == "mitochondrial":
        return (mother[0], None)
    if mode.startswith("x"):
        return (rng.choice(mother), father[0] if sex == "F" else None)
    return (rng.choice(mother), rng.choice(father))


def _affected(mode, g):
    copies = [a for a in g if a is not None]
    return bool(copies) and (all(copies) if mode.endswith("recessive") else any(copies))


def _family(rng, mode):
    """Two founders, their children, two of whom marry, and the grandchildren. Returns {id: person} with genotypes in g."""
    dad, mum, men, women = FOUNDERS[mode]
    people, row = {}, []
    sexes = [rng.choice("MF") for _ in range(rng.choice([5, 6] if mode in BY_CHANCE else [4, 5]))]
    married = sorted(rng.sample(range(len(sexes)), 2))
    first = {"sex": "M", "g": dad, "father": None, "mother": None}, {"sex": "F", "g": mum, "father": None, "mother": None}
    people["I-1"], people["I-2"] = first
    for i, sex in enumerate(sexes):
        child = {"sex": sex, "g": _child(rng, mode, sex, dad, mum), "father": "I-1", "mother": "I-2"}
        row.append(child)
        if i in married:
            row.append({"sex": "F" if sex == "M" else "M", "g": rng.choice(women if sex == "M" else men), "father": None, "mother": None, "partner": True})
    for i, p in enumerate(row, 1):
        people[f"II-{i}"] = p | {"gen": 2, "x": 1.0 * i}
    ids, n, at = list(people)[2:], 0, None
    for i, p in enumerate(row):
        if not p.get("partner"):
            continue
        a, b = ids[i - 1], ids[i]
        father, mother = (a, b) if people[a]["sex"] == "M" else (b, a)
        k = rng.choice([2, 3, 4]); middle = (people[a]["x"] + people[b]["x"]) / 2
        left = middle - 0.75 * (k - 1) / 2
        left = left if at is None else max(left, at + 1.05)
        for j in range(k):
            n += 1; sex = rng.choice("MF"); at = left + 0.75 * j
            people[f"III-{n}"] = {"sex": sex, "g": _child(rng, mode, sex, people[father]["g"], people[mother]["g"]), "father": father, "mother": mother, "gen": 3, "x": at}
    children = [p["x"] for p in people.values() if p.get("father") == "I-1"]
    middle = (min(children) + max(children)) / 2
    for k, x in (("I-1", middle - 0.5), ("I-2", middle + 0.5)):
        people[k] |= {"gen": 1, "x": x}
    for p in people.values():
        p["aff"] = _affected(mode, p["g"])
    return people


def against(mode, people, clear=()):
    """The first parent–child group that this mode cannot explain, in words, or None. clear: people tested and found to have no disorder allele."""
    for k, p in people.items():
        if mode == "y_linked" and p["aff"] and p["sex"] == "F":
            return f"{k} is an affected female, and females have no Y chromosome"
        if not p["father"]:
            continue
        f, m = p["father"], p["mother"]; fa, ma, son = people[f]["aff"], people[m]["aff"], p["sex"] == "M"
        if mode == "autosomal_recessive":
            if fa and ma and not p["aff"]:
                return f"{f} and {m} are both affected, so all of their children would be, but {k} is not"
            if p["aff"] and {f, m} & set(clear):
                return f"{k} would need a copy of the allele from each parent, but {f} has none"
        if mode in ("autosomal_dominant", "x_linked_dominant") and p["aff"] and not fa and not ma:
            return f"{k} is affected but neither parent is"
        if mode == "x_linked_recessive":
            if not son and p["aff"] and not fa:
                return f"{k} is an affected daughter, but her father {f} is unaffected"
            if son and ma and not p["aff"]:
                return f"{m} is affected, so all of her sons would be, but {k} is not"
            if not son and fa and ma and not p["aff"]:
                return f"{f} and {m} are both affected, so all of their children would be, but {k} is not"
        if mode == "x_linked_dominant":
            if fa and not son and not p["aff"]:
                return f"{f} is affected, so all of his daughters would be, but {k} is not"
            if son and p["aff"] and not ma:
                return f"{k} is an affected son, but his mother {m} is unaffected"
        if mode == "y_linked" and son and p["aff"] != fa:
            return f"{k} and his father {f} would have the same phenotype"
        if mode == "mitochondrial" and p["aff"] != ma:
            return f"{k} would have the same phenotype as the mother, {m}"
    return None


def _pedigree_questions(rng, mode, people):
    """Every follow-up question this family supports. Genotypes are used only where the pedigree forces them."""
    kids = {}
    for k, p in people.items():
        if p["father"]:
            kids.setdefault((p["father"], p["mother"]), []).append(k)
    A = lambda k: people[k]["aff"]
    parent = {k for pair in kids for k in pair}; sex = lambda k: people[k]["sex"]; out = []
    num = lambda stem, value, wrongs, solution, shortcut, dp=2: numeric_q(stem, value, wrongs, dp, "", skill="apply rule", topic=TOPIC, solution=solution, shortcut=shortcut)
    def must(stem, forced, others, solution, shortcut):
        if forced and len(others) >= 3:
            out.append(_text(rng, stem, rng.choice(forced), rng.sample(others, 3), solution, shortcut, "apply rule"))
    rule_out = lambda key, wrongs, solution: _text(rng, "Which new observation in this family would be the strongest evidence against the pattern of inheritance that best explains Figure 1?", key, wrongs, solution, "Find the one event that the rule forbids.")
    hets = [(f, m) for (f, m), c in kids.items() if A(f) == A(m) and any(A(k) != A(f) for k in c)]
    if mode == "autosomal_recessive":
        for f, m in hets:
            out.append(num(f"The probability that the next child of {f} and {m} is an affected girl is closest to", 1 / 8, [(1 / 4, "leaves out the chance that the child is a girl"), (1 / 2, "gives the chance of a girl only"), (3 / 8, "gives the chance of an unaffected girl"),
             (1 / 16, "allows for the sex of the child twice")],
                           f"{f} and {m} are both Aa because they are unaffected and have an affected child. P(aa) × P(girl) = 1/4 × 1/2.", "An affected child fixes both parents as carriers.", 3))
            for k in kids[f, m]:
                if not A(k) and k not in parent:
                    out.append(num(f"The probability that {k} is a heterozygous carrier is closest to", 2 / 3, [(1 / 2, f"ignores that {k} is known to be unaffected"), (1 / 4, "gives the chance of being affected"), (1.0, "assumes certainty"),
             (3 / 4, "gives the chance of being unaffected"), (1 / 3, "gives the chance of having two normal alleles")],
                                   f"{f} and {m} are both Aa. Among their unaffected children AA : Aa is 1 : 2, so the chance is 2/3.", "The unaffected brother or sister of an affected person: 2/3."))
        forced = [k for k, p in people.items() if not A(k) and (any(A(c) for pair, cs in kids.items() if k in pair for c in cs) or p["father"] and (A(p["father"]) or A(p["mother"])))]
        must("Which individual must be heterozygous?", forced, [(k, "is affected, so homozygous recessive" if A(k) else "is unaffected and could have two normal alleles") for k in people if k not in forced],
             "An unaffected person with an affected child or an affected parent must carry one copy of the allele.", "Look next to the affected symbols, one generation up or down.")
    elif mode == "autosomal_dominant":
        forced = [k for k, p in people.items() if A(k) and (any(not A(c) for pair, cs in kids.items() if k in pair for c in cs) or p["father"] and not (A(p["father"]) and A(p["mother"])))]
        for k in forced:
            if k not in parent:
                out.append(num(f"If {k} has a child with an unaffected partner, the probability that the child is affected is closest to", 1 / 2, [(1 / 4, "treats the allele as recessive"), (3 / 4, "assumes that both parents are heterozygous"), (1.0, f"assumes that {k} is homozygous"),
             (0.0, "assumes that the child needs a copy from each parent"), (2 / 3, f"applies the 2 in 3 rule, but {k} is certain to be heterozygous")],
                               f"{k} has an unaffected parent, so must be Aa. Aa × aa gives 1/2.", "An affected person with an unaffected parent is heterozygous."))
        for f, m in hets:
            if A(f):
                out.append(num(f"The probability that an affected child of {f} and {m} is homozygous is closest to", 1 / 3, [(1 / 4, "counts the unaffected children as well"), (1 / 2, "assumes that AA and Aa are equally common"), (2 / 3, "gives the chance of being heterozygous"),
             (3 / 4, "gives the chance of being affected"), (0.0, "assumes that affected people always have one normal allele")],
                               f"{f} and {m} have an unaffected child, so both are Aa. Among affected children AA : Aa is 1 : 2.", "Cross out aa, then count."))
        must("Which individual must be heterozygous?", forced, [(k, "is affected, but both parents are too, so could be homozygous" if A(k) and people[k]["father"] else "is affected but nothing rules out two copies" if A(k) else "is unaffected, so homozygous recessive") for k in people if k not in forced],
             "An affected person with an unaffected parent or an unaffected child must have one normal allele.", "Unaffected relatives reveal the hidden normal allele.")
    elif mode == "x_linked_recessive":
        for (f, m), c in kids.items():
            if not A(f) and not A(m) and any(A(k) for k in c):
                out.append(num(f"The probability that the next son of {f} and {m} is affected is closest to", 1 / 2, [(1 / 4, "gives the chance before the sex is known"), (3 / 4, "gives the chance that a child is unaffected"), (1.0, "assumes that every son receives the allele"),
             (0.0, "assumes that a healthy father protects his sons"), (2 / 3, "applies the 2 in 3 rule for an autosomal gene")],
                               f"{m} has an affected son, so she is a carrier. Half of her sons receive the allele.", "The sex is given, so do not halve for it."))
                out += [num(f"The probability that {k} is a carrier is closest to", 1 / 2, [(2 / 3, "applies the 2 in 3 rule for an autosomal gene"), (1 / 4, "counts sons as well as daughters"), (1.0, "assumes certainty"),
             (0.0, "assumes that a healthy girl cannot carry the allele"), (3 / 4, "gives the chance that a child of this couple is unaffected")],
                            f"{k} receives a normal X from her father and either X from her carrier mother {m}: 1/2.", "A daughter's phenotype tells us nothing here, because her father's X is normal.") for k in c if sex(k) == "F" and k not in parent]
        forced = [k for k, p in people.items() if sex(k) == "F" and not A(k) and (any(A(c) for pair, cs in kids.items() if k in pair for c in cs) or p["father"] and A(p["father"]))]
        must("Which individual must be a carrier?", forced, [(k, "is a male, and a male with the allele would be affected" if sex(k) == "M" and not A(k) else "is affected, not a carrier" if A(k) else "could have two normal alleles") for k in people if k not in forced],
             "An unaffected woman with an affected son or an affected father must carry the allele.", "Check the mothers of affected sons and the daughters of affected men.")
    elif mode == "x_linked_dominant":
        for (f, m), c in kids.items():
            if A(f) and not A(m):
                who, value = rng.choice([("daughter", 1.0), ("son", 0.0)])
                out.append(num(f"The probability that the next {who} of {f} and {m} is affected is closest to", value, [(1 / 2, "treats the gene as autosomal"), (1 / 4, "treats the allele as recessive"), (1 - value, f"gives the answer for a {'son' if who == 'daughter' else 'daughter'}")],
                               f"{f} gives his only X, with the allele, to every daughter and his Y to every son.", "Father's X goes to daughters only."))
            if A(m) and not A(f):
                out.append(num(f"The probability that the next child of {f} and {m} is affected is closest to", 1 / 2, [(1.0, f"assumes that {m} has two copies"), (1 / 4, "treats the allele as recessive"), (3 / 4, "assumes that both parents carry the allele"), (0.0, "assumes that only affected men pass the allele on")],
                               f"{m} has an unaffected mother, so she has one copy and passes it to half of her children of either sex.", "An affected mother with one copy: half of all children."))
        out.append(rule_out("An affected man has an unaffected daughter.", [("An affected woman has an unaffected son.", "is expected if she is heterozygous"), ("An affected man has an unaffected son.", "is expected, because sons receive his Y chromosome"), ("An affected woman has an affected daughter.", "is expected for half of her daughters")],
                            "An affected man has one X, and every daughter receives it."))
    elif mode == "y_linked":
        for (f, m), c in kids.items():
            if A(f):
                out.append(num(f"The probability that the next child of {f} and {m} is affected is closest to", 1 / 2, [(1.0, "gives the chance once the child is known to be a boy"), (1 / 4, "treats the allele as recessive"), (0.0, "gives the chance for a girl"), (3 / 4, "uses a 3 : 1 ratio")],
                               f"{f} passes his Y chromosome to every son and to no daughter. Half of all children are sons.", "Affected means male, so the chance is the chance of a boy."))
        out += [_text(rng, "The daughter of an affected man has sons with an unaffected man. Which outcome is expected?", "None of the sons is affected.", [("Half of the sons are affected.", "is the pattern when a woman carries an X-linked allele"), ("All of the sons are affected.", "would need an affected father"), ("Only the first son is affected.", "birth order does not matter")],
                      "She received no Y chromosome from her father, and her sons receive theirs from an unaffected man.", "Follow the Y chromosome: father to son only."),
                rule_out("An affected man has an unaffected son.", [("An affected man has an unaffected daughter.", "is expected, because she has no Y chromosome"), ("An unaffected man has an unaffected son.", "is expected"), ("An affected man has three affected sons.", "is expected")], "Every son receives his father's only Y chromosome.")]
    else:
        for (f, m), c in kids.items():
            if A(f) or A(m):
                value = float(A(m))
                out.append(num(f"The probability that the next child of {f} and {m} is affected is closest to", value, [(1 / 2, "treats the gene as autosomal dominant"), (1 / 4, "treats the gene as autosomal recessive"), (1 - value, "uses the father's mitochondria instead of the mother's")],
                               f"All mitochondria come from the egg. {m} is {'' if A(m) else 'un'}affected, so {'every' if A(m) else 'no'} child is affected.", "Look at the mother only."))
        out += [rule_out("An affected man has an affected child with an unaffected woman.", [("An affected woman has an affected son with an unaffected man.", "is expected, because all of her children are affected"), ("An affected man has an unaffected daughter with an unaffected woman.", "is expected, because he passes on no mitochondria"), ("An unaffected woman has an unaffected son with an unaffected man.", "is expected")],
                         "Children receive their mitochondria from their mother, so an affected father cannot pass the disorder on."),
                _text(rng, "The best explanation for this pattern of inheritance is that", "the embryo's mitochondria come from the egg.", [("the affected gene is on the X chromosome.", "affected fathers would then have affected daughters if the allele were dominant"), ("the allele is active only in females.", "males in the family are affected"), ("sperm contain no genes.", "sperm carry a full set of nuclear genes")],
                      "Mitochondria have their own DNA, and the egg supplies practically all of them.", "Affected mothers pass it to all, affected fathers to none.")]
    return out


def _draw_pedigree(out, people):
    width = max(p["x"] for p in people.values()) - min(p["x"] for p in people.values())
    fig, ax = _blank(max(3.6, 0.5 * width + 1.2), 2.4)
    at = lambda k: (people[k]["x"], -1.15 * people[k]["gen"])
    line = lambda xs, ys: ax.plot(xs, ys, color="black", lw=0.8)
    couples = {}
    for k, p in people.items():
        if p["father"]:
            couples.setdefault((p["father"], p["mother"]), []).append(k)
    for (f, m), kids in couples.items():
        (xf, y), (xm, _) = at(f), at(m); middle, xs = (xf + xm) / 2, [at(k)[0] for k in kids]; bar = y - 0.62
        line([xf, xm], [y, y]); line([middle, middle], [y, bar]); line([min(xs + [middle]), max(xs + [middle])], [bar, bar])
        for k in kids:
            line([at(k)[0]] * 2, [bar, at(k)[1]])
    for k, p in people.items():
        x, y = at(k); fill = "black" if p["aff"] else "white"
        ax.add_patch(mp.Rectangle((x - 0.17, y - 0.17), 0.34, 0.34, fc=fill, ec="black", lw=0.9, zorder=3) if p["sex"] == "M" else mp.Circle((x, y), 0.19, fc=fill, ec="black", lw=0.9, zorder=3))
        ax.text(x, y - 0.24, k.split("-")[1], ha="center", va="top", fontsize=7.5)
    left = min(p["x"] for p in people.values()) - 0.6
    for gen, name in enumerate(("I", "II", "III"), 1):
        ax.text(left, -1.15 * gen, name, ha="right", va="center", fontsize=8.5)
    ax.set_xlim(left - 0.4, max(p["x"] for p in people.values()) + 0.4); ax.set_ylim(-4.0, -0.8)
    path = os.path.join(out, "figure1.png")
    return path, save(fig, path, "Figure 1", kind="diagram")


def gen_pedigree(rng, out, style, variant=None):
    setup(style)
    mode = variant or rng.choice(list(MODES)); clear = ("I-1",) if mode == "x_linked_recessive" else ()
    while True:  # draw families until one rules out the other modes and supports two more questions
        people = _family(rng, mode)
        reasons = {o: r for o in MODES if o != mode and (r := against(o, people, clear))}
        if mode in BY_CHANCE:
            A = lambda k: people[k]["aff"]
            decided = [k for k, p in people.items() if p["father"] and A(p["father"]) != A(p["mother"]) and (mode == "mitochondrial" or A(p["father"]))]
            groups = {(A(people[k]["father"]), people[k]["sex"]) for k in decided}
            if len(decided) < 5 or len(groups) < (4 if mode == "mitochondrial" else 2):
                continue
            reasons["autosomal_dominant"] = f"is possible, but {len(decided)} children with one affected parent would all have to match this pattern by luck: (1/2)^{len(decided)}"
        elif len(reasons) < 5:
            continue
        kinds = {}
        for q in _pedigree_questions(rng, mode, people):
            kinds.setdefault(re.sub(r"I+-\d+", "", q.stem), []).append(q)
        if len(reasons) >= 3 and len(kinds) >= 2 and sum(p["aff"] for p in people.values()) >= 3:
            break
    path, issues = _draw_pedigree(out, people)
    u = Unit("pedigree", f"A family tree: {MODES[mode]} inheritance", TOPIC, "Figure 1 shows three generations of a family in which some members have an inherited disorder (shaded symbols; squares are males and circles are females). "
             "The disorder is caused by one gene and always appears in people with the relevant genotype. No new mutations have occurred."
             + (" A DNA test shows that individual I-1 has no copy of the disorder allele." if clear else "") + (" The disorder is very rare in the general population." if mode in BY_CHANCE else ""),
             figures=[(path, "Figure 1")], data={"mode": mode, "clear": list(clear), "people": {k: {x: p[x] for x in ("sex", "aff", "father", "mother")} for k, p in people.items()}}, render_issues=issues, style=style)
    strict = [o for o in reasons if o != "autosomal_dominant"]
    chosen = rng.sample(strict, 2) + ["autosomal_dominant"] if "autosomal_dominant" in reasons else rng.sample(strict, 3)
    fits = {"autosomal_recessive": f"Unaffected parents have an affected child, so the allele is recessive. It is not on the X chromosome, because {reasons.get('x_linked_recessive')}.",
            "autosomal_dominant": f"Two affected parents have an unaffected child, so the allele is dominant. It is not on the X chromosome, because {reasons.get('x_linked_dominant')}.",
            "x_linked_recessive": "Affected sons have unaffected parents, and the father has no copy of the allele. A son's X comes from his mother alone.", "x_linked_dominant": "Every daughter of an affected man is affected and none of his sons is.",
            "y_linked": "Every son of an affected man is affected, and no female is.", "mitochondrial": "Every child of an affected woman is affected, and no child of an affected man is."}
    u.questions.append(_text(rng, "The pattern of inheritance in Figure 1 is best explained by an allele that is", MODES[mode], [(MODES[o], reasons[o]) for o in chosen], fits[mode], "Test each option against one parent–child group at a time."))
    u.questions += [rng.choice(kinds[k]) for k in rng.sample(sorted(kinds), 2)]
    return u
