"""Independent answers for the questions that pedigrees, Punnett squares and eutectic diagrams come with. Nothing here uses the generators' own formulas.
answers(unit, variant) returns [(question number, expected answer)] and raises AssertionError if the stimulus itself is inconsistent."""
import itertools, re

# ---- Punnett squares: textbook results. Patterns are searched for in "question § stimulus"; the first match counts ----
TEXTBOOK = {
    "complete_dominance": {"it is heterozygous": 2 / 3, "first (\\d) offspring are all": lambda s: 0.75 ** int(re.search(r"first (\d)", s).group(1))},
    "incomplete_dominance": {"first (\\d) offspring are all": lambda s: 0.5 ** int(re.search(r"first (\d)", s).group(1))},
    "multiple_alleles": {"be the father": lambda s: _father(s)},
    "x_linked": {"is a carrier is closest.*§.*with an affected man": 1.0, "is a carrier is closest.*§.*with an unaffected man": 1 / 2},
    "sex_influenced": {"unknown sex.*§.*an hh ram": 1 / 4, "unknown sex.*§.*an Hh ram": 1 / 2},
    "imprinting": {"Later, this son": 1 / 4, "Later, this daughter": 0.0},
    "incomplete_penetrance": {"carries A is closest": lambda s: (lambda sick: (1 - sick) / (2 - sick))(int(re.search(r"Only (\d+) %", s).group(1)) / 100)},
    "independent_assortment": {f"number expected.*§.*one of genotype ({g})": lambda s, f=f: f * int(re.search(r"Of (\d+) offspring", s).group(1)) for g, f in (("Tthh|Rrgg", 3 / 8), ("TtHh|RrGg", 3 / 16), ("tthh|rrgg", 1 / 4))},
    "lethal_allele": {"ratio of": "2 : 1", "mean litter": lambda s: int(re.search(r"give (\d+) young", s).group(1)) * 3 / 4},
    "recessive_epistasis": {"would be §": "1 : 1 : 2", "can have white young": 2 / 3}, "dominant_epistasis": {"would be §": "2 : 1 : 1", "would breed true": 1 / 3},
    "complementary_genes": {"would be §": "1 : 3"}, "duplicate_genes": {"would be §": "3 : 1", "chosen at random": 4 / 15},
    "polygenic": {"number of different heights": lambda s: 2 * int(re.search(r"has (\d+) such", s).group(1)) + 1},
}


def _father(s):
    """The one blood group that could, or could not, give this mother's child."""
    alleles = {"A": ("AA", "AO"), "B": ("BB", "BO"), "AB": ("AB",), "O": ("OO",)}; group = {"".join(sorted(g)): k for k, v in alleles.items() for g in v}
    mother, child, no = re.search(r"group (\w+) mother has a group (\w+) child\. Which man could( not)?", s).groups()
    can = {f for f in alleles for x in alleles[f] for y in alleles[mother] for a in x for b in y if group["".join(sorted(a + b))] == child}
    answer = set(alleles) - can if no else can
    assert len(answer) == 1, f"fathers: {answer}"
    return f"a man of group {answer.pop()}"


def punnett(u, variant):
    if variant == "linkage":
        counts = sorted(u["data"]["counts"].values()); percent = 100 * sum(counts[:2]) / sum(counts)
        return [(1, percent), (2, sum(counts) / 4), (3, percent / 2)]
    out = []
    for i, q in enumerate(u["questions"], 1):
        s = q["stem"] + " § " + u["text"]
        out += [(i, v(s) if callable(v) else v) for k, v in TEXTBOOK[variant].items() if re.search(k, s)][:1]
    return out


# ---- pedigrees: add up every possible set of genotypes (number of disorder alleles each person has) ----
def _states(mode, sex):
    return (0, 1, 2) if mode.startswith("autosomal") or mode.startswith("x") and sex == "F" else (0,) if mode == "y_linked" and sex == "F" else (0, 1)


def _shows(mode, sex, n):
    return n == 2 or n == 1 and sex == "M" and mode.startswith("x") if mode.endswith("recessive") else n > 0


def _passes(mode, dad, mum, sex):
    """{number of alleles in a child of this sex: probability}"""
    if mode == "y_linked":
        return {dad if sex == "M" else 0: 1.0}
    if mode == "mitochondrial":
        return {mum: 1.0}
    f = (float(dad) if sex == "F" else 0.0) if mode.startswith("x") else dad / 2
    return {0: (1 - f) * (1 - mum / 2), 1: f * (1 - mum / 2) + (1 - f) * mum / 2, 2: f * mum / 2}


def _families(mode, people, clear, rare):
    """Every genotype set for the people with children, with its weight, given what the pedigree shows."""
    parents = sorted({x for p in people.values() if p["father"] for x in (p["father"], p["mother"])})
    for combo in itertools.product(*(_states(mode, people[k]["sex"]) for k in parents)):
        g, w = dict(zip(parents, combo)), 1.0
        for k, p in people.items():
            chances = _passes(mode, g[p["father"]], g[p["mother"]], p["sex"]) if p["father"] else {n: rare ** n for n in _states(mode, p["sex"])}
            fits = {n: c for n, c in chances.items() if _shows(mode, p["sex"], n) == p["aff"] and not (k in clear and n) and (k not in g or g[k] == n)}
            w *= sum(fits.values())
            if not w:
                break
        if w:
            yield g, w


def pedigree(u, variant):
    d, qs = u["data"], u["questions"]; mode, people = d["mode"], d["people"]
    out = []
    for i, q in enumerate(qs, 1):
        found = []
        for rare in (0.01, 0.6):  # the answer must not depend on how common the allele is
            fam = list(_families(mode, people, d["clear"], rare)); total = sum(w for _, w in fam); mean = lambda f: sum(w * f(g) for g, w in fam) / total
            stem = q["stem"]; ids = re.findall(r"I+-\d+", stem); aff = lambda g, s: sum(c for n, c in _passes(mode, g[ids[0]], g[ids[1]], s).items() if _shows(mode, s, n))
            def copies(k, n):
                def f(g):
                    p = people[k]
                    if k in g:
                        return g[k] == n
                    c = {m: x for m, x in _passes(mode, g[p["father"]], g[p["mother"]], p["sex"]).items() if _shows(mode, p["sex"], m) == p["aff"]}
                    return c.get(n, 0) / sum(c.values())
                return mean(f)
            if "affected girl" in stem:
                found.append(mean(lambda g: aff(g, "F") / 2))
            elif "next son" in stem or "next daughter" in stem:
                found.append(mean(lambda g: aff(g, "M" if "next son" in stem else "F")))
            elif "next child" in stem:
                found.append(mean(lambda g: (aff(g, "M") + aff(g, "F")) / 2))
            elif "carrier is closest" in stem:
                found.append(copies(ids[0], 1))
            elif "is homozygous" in stem:
                found.append(mean(lambda g: _passes(mode, g[ids[0]], g[ids[1]], "F")[2] / aff(g, "F")))
            elif "has a child with an unaffected partner" in stem:
                found.append(copies(ids[0], 1) / 2 + copies(ids[0], 2))
            elif stem.startswith("Which individual must"):
                certain = [o for o in q["options"] if abs(copies(o, 1) - 1) < 1e-9 and (mode.startswith("autosomal") or people[o]["sex"] == "F")]  # a male with one X-linked allele is not a carrier
                assert len(certain) == 1, f"forced genotypes: {certain}"
                found.append(certain[0])
        if found:
            assert isinstance(found[0], str) and found[0] == found[1] or not isinstance(found[0], str) and abs(found[0] - found[1]) < 1e-6, f"Q{i} depends on the allele frequency: {found}"
            out.append((i, found[0]))
    return out


# ---- phase changes ----
def phase_diagram(u, variant):
    d, out = u["data"], []
    def liquid(T):  # composition on the left liquidus, by bisection
        lo, hi = 0.0, float(d["xe"])
        for _ in range(60):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if d["Ta"] * (1 - mid / d["xe"]) + d["Te"] * mid / d["xe"] > T else (lo, mid)
        return lo
    for i, q in enumerate(u["questions"], 1):
        x0, T = map(float, re.findall(r"\d+(?:\.\d+)?", q["stem"])[:2])
        out.append((i, liquid(T) if "remains contains" in q["stem"] else 100 * x0 / liquid(T)))
    return out


def answers(u, variant):
    return globals()[u["type"]](u, variant)
