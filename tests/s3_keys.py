"""Independent answers for the Section 3 types that have versions. Nothing here uses the generators' own formulas.
answers(unit, variant) returns [(question number, expected answer)] and raises AssertionError if the stimulus itself is inconsistent."""
import itertools, math, re

# ---- Punnett squares: textbook results. Patterns are searched for in "question § stimulus"; the first match counts ----
TEXTBOOK = {
    "complete_dominance": {"it is heterozygous": 2 / 3, "first (\\d) offspring are all": lambda s: 0.75 ** int(re.search(r"first (\d)", s).group(1))},
    "incomplete_dominance": {"ratio.*§.*crossed with a white": "0 : 1 : 1", "ratio.*§.*crossed with another": "1 : 2 : 1", "first (\\d) offspring are all": lambda s: 0.5 ** int(re.search(r"first (\d)", s).group(1))},
    "multiple_alleles": {"has blood group AB.*§.*(IᴬIᴮ and a man with genotype Iᴮi|Iᴬi and a man with genotype Iᴮi|Iᴮi and a man with genotype Iᴬi)": 1 / 4, "has blood group [AB] .*§.*(IᴬIᴮ and a man with genotype ii|ii and a man with genotype IᴬIᴮ)": 1 / 2, "be the father": lambda s: _father(s)},
    "x_linked": {"affected boy": 1 / 4, "is a carrier is closest.*§.*with an affected man": 1.0, "is a carrier is closest.*§.*with an unaffected man": 1 / 2},
    "sex_influenced": {"unknown sex.*§.*an hh ram": 1 / 4, "unknown sex.*§.*an Hh ram": 1 / 2, "ewe lamb.*§.*an hh ram": 0.0, "ewe lamb.*§.*an Hh ram": 1 / 4},
    "imprinting": {"child of this couple.*§.*father is GG": 0.0, "child of this couple.*§.*father is Gg": 1 / 2, "Later, this son": 1 / 4, "Later, this daughter": 0.0},
    "incomplete_penetrance": {"develops the disorder is": lambda s: int(re.search(r"Only (\d+) %", s).group(1)) / 200, "carries A is closest": lambda s: (lambda sick: (1 - sick) / (2 - sick))(int(re.search(r"Only (\d+) %", s).group(1)) / 100)},
    "independent_assortment": {"ratio.*§.*genotype (Tthh|Rrgg)": "3 : 3 : 1 : 1", "ratio.*§.*of genotype (TtHh|RrGg)": "9 : 3 : 3 : 1", "ratio.*§.*genotype (tthh|rrgg)": "1 : 1 : 1 : 1"},
    "lethal_allele": {"ratio of": "2 : 1", "mean litter": lambda s: int(re.search(r"give (\d+) young", s).group(1)) * 3 / 4},
    "recessive_epistasis": {"in Figure 1 is §": "9 : 3 : 4", "can have white young": 2 / 3}, "dominant_epistasis": {"in Figure 1 is §": "12 : 3 : 1", "would breed true": 1 / 3},
    "complementary_genes": {"in Figure 1 is §": "9 : 7"}, "duplicate_genes": {"in Figure 1 is §": "15 : 1", "chosen at random": 4 / 15},
    "polygenic": {"same height as the parents": 3 / 8, "number of different heights": lambda s: 2 * int(re.search(r"has (\d+) such", s).group(1)) + 1},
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
    assert out, "no textbook question was recognised"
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
    d, qs = u["data"], u["questions"]; mode, people, names = d["mode"], d["people"], {"autosomal recessive": "autosomal_recessive", "autosomal dominant": "autosomal_dominant", "X-linked recessive": "x_linked_recessive", "X-linked dominant": "x_linked_dominant", "Y-linked": "y_linked", "mitochondrial": "mitochondrial"}
    possible = [name for name, m in names.items() if name in qs[0]["options"] and any(True for _ in _families(m, people, d["clear"], 0.3))]
    luck = mode in ("x_linked_dominant", "y_linked", "mitochondrial")
    assert set(possible) - ({"autosomal dominant"} if luck else set()) == {n for n, m in names.items() if m == mode}, f"modes that fit: {possible}"
    out = [(1, next(n for n, m in names.items() if m == mode))]
    for i, q in enumerate(qs[1:], 2):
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


# ---- networks: step a non-linear model through time and compare the levels before and after ----
def _settle(edges, clamp, cut=None):
    nodes = {n for a, b, _ in edges for n in (a, b)}; x = {n: 1.0 for n in nodes} | clamp
    for _ in range(6000):
        new = {}
        for n in nodes - set(clamp):
            rate = 2.0
            for a, b, s in edges:
                if b == n:
                    level = 0 if cut and (a, b) == tuple(cut) else x[a]
                    rate *= 0.2 + level / (1 + level) if s > 0 else 1 / (1 + level)
            new[n] = x[n] + 0.02 * (rate - x[n])
        x |= new
    return x


def _steps(e2=1, e3=1, e4=1, drug=0, supply=0, sensitive=True):
    A = B = P = Q = 0.5; dt = 0.02
    for _ in range(20000):
        v1 = 1 / (1 + (P if sensitive else 0) + drug); v2, v4, v3 = e2 * A / (1 + A), e4 * A / (1 + A), e3 * B / (1 + B)
        A += dt * (v1 - v2 - v4 - 0.1 * A); B += dt * (v2 - v3 - 0.1 * B); P += dt * (v3 + supply - 0.5 * P); Q += dt * (v4 - 0.5 * Q)
    return A, B, P, Q


def flow_feedback(u, variant):
    d, out = u["data"], []
    for i, e in enumerate(d["events"], 1):
        if "change" in e:
            before, after = (dict(zip(d["names"], _steps(**c))) for c in ({}, e["change"]))
        else:
            before = _settle(d["edges"], {}); after = _settle(d["edges"], {k: 0.0 if v < 0 else 5 * before[k] for k, v in e["clamp"].items()}, e["cut"])
        sign = lambda n: "no change" if abs(after[n] - before[n]) < 1e-4 else "↑" if after[n] > before[n] else "↓"
        out.append((i, ", ".join(f"{n} {sign(n)}" for n in e["measured"])))
    return out


# ---- rule systems: build the object that the code describes ----
def _molecule(code):
    n = int(re.match(r"C(\d+)", code).group(1)); links = [(i, i + 1) for i in range(1, n)]; new = n
    for at, size in re.findall(r"(\d+):(\d+)", code):
        last = int(at)
        for _ in range(int(size)):
            new += 1; links.append((last, new)); last = new
    near = {a: [y if x == a else x for x, y in links if a in (x, y)] for a in range(1, new + 1)}
    def far(a, b=None):
        return 1 + max((far(c, a) for c in near[a] if c != b), default=0)
    shape = lambda a, b=None: "(" + "".join(sorted(shape(c, a) for c in near[a] if c != b)) + ")"
    return new, sum(4 - len(v) for v in near.values()), max(map(far, near)), sorted(map(shape, near))


def rule_system(u, variant):
    d, qs, out = u["data"], u["questions"], []; stem = [q["stem"] for q in qs]
    if variant == "alkane_code":
        code = lambda s: re.search(r"C\d+\([\d:,]+\)", s).group(0)
        assert _molecule("C4(2:1)")[:2] == (5, 12)
        same = [o for o in qs[2]["options"] if _molecule(o)[3] == _molecule(code(stem[2]))[3]]
        assert len(same) == 1, f"same molecule: {same}"
        return [(1, _molecule(code(stem[0]))[1]), (2, f"the longest chain has {_molecule(code(stem[1]))[2]} carbon atoms, not {re.match('C([0-9]+)', code(stem[1])).group(1)}."), (3, same[0])]
    if variant == "restriction_map":
        def cut(sites):
            pieces, size = [], 0
            for kb in range(d["L"]):
                if kb in sites:
                    pieces.append(size); size = 0
                size += 1
            return pieces + [size]
        ring = cut(d["P"]); ring = sorted([ring[0] + ring[-1]] + ring[1:-1], reverse=True)
        return [(1, len(cut(d["P"] + d["Q"]))), (2, max(cut(d["P"] + d["Q"]))), (3, ", ".join(map(str, ring)) + " kb")]
    if variant == "shell_rules":
        allowed = [(n, l, m) for n in range(1, 4) for l in range(0, n + d["extra"]) for m in range(-l, l + 1)]; room = lambda n: d["spins"] * sum(x[0] == n for x in allowed)
        ok = [o for o in qs[1]["options"] if tuple(int(x.replace("–", "-")) for x in re.findall(r"–?\d+", o)) in allowed]
        assert len(ok) == 1, f"allowed: {ok}"
        return [(1, room(d["n"])), (2, ok[0]), (3, room(1) + room(2))]
    chain = [2 if i in d["at"] else 1 for i in range(1, d["C"])]; valence = lambda i: (chain[i - 1] if i <= len(chain) else 0) + (chain[i - 2] if i > 1 else 0)
    hydrogens = sum(4 - valence(i) for i in range(2, d["C"] + 1)) + 1  # carbon 1 is COOH
    omega = lambda o: int(re.match(r"C(\d+)", o).group(1)) - int(re.findall(r"\d+", o)[-1])
    for i, (s, q) in enumerate(zip(stem, qs), 1):
        if "hydrogen atoms" in s:
            out.append((i, hydrogens))
        elif "Which of these" in s:
            hit = [o for o in q["options"] if f"ω-{omega(o)} " in s]
            assert len(hit) == 1, f"omega: {hit}"
            out.append((i, hit[0]))
        elif "lengthens" in s:
            longer = [1, 1] + chain; at = [k for k, bond in enumerate(longer, 1) if bond == 2]
            out.append((i, f"C{len(longer) + 1}:{len(at)}({','.join(map(str, at))})"))
        else:
            out.append((i, float(re.search(r"with ([\d.]+) mol", s).group(1)) * chain.count(2) * 254))
    return out


# ---- phase changes ----
def phase_diagram(u, variant):
    d, out = u["data"], []
    for i, q in enumerate(u["questions"], 1):
        s = q["stem"]; n = [float(x) for x in re.findall(r"\d+(?:\.\d+)?", s)]
        if variant == "pressure_temperature":
            melt = lambda P: d["Tt"] + d["lean"] * (P - d["Pt"]) / 1e5
            def phase(T, P):
                if T >= d["Tc"] and P >= d["Pc"]:
                    return "a supercritical fluid."
                edge = d["Pt"] * (d["Pc"] / d["Pt"]) ** ((T - d["Tt"]) / (d["Tc"] - d["Tt"])) if T > d["Tt"] else d["Pt"] * math.exp(4.5 * (T - d["Tt"]) / 45)
                return "gas" if P < edge or T > d["Tc"] else "solid" if T < melt(P) else "liquid"
            path = lambda points: [k for k, _ in itertools.groupby(phase(*p) for p in points)]
            if "warmed slowly" in s:
                out.append((i, {("solid", "gas"): "sublime directly to a gas.", ("solid", "liquid", "gas"): "melt and then boil."}[tuple(path((T / 4, n[0]) for T in range(4 * d["Tt"] - 180, 4 * d["Tc"] + 200)))]))
            elif "melting temperature" in s:
                out.append((i, "increases slightly." if melt(5e4) > melt(5e3) else "decreases slightly."))
            elif "denser" in s:
                side = d["Tt"] + d["lean"] / 2
                out.append((i, f"The {path((side, 10 ** (k / 20)) for k in range(61, 101))[-1]} is denser."))
            elif "compressed" in s:
                assert path((n[0], 10 ** (k / 20)) for k in range(0, 100))[:2] == ["gas", "liquid"]
            elif "supercritical" in " ".join(q["options"]):
                out.append((i, phase(n[1], n[0])))
        elif variant == "heating_curve":
            energy = lambda a, b: d["power"] * 60 * (d["t"][b] - d["t"][a]) / 1000
            if "latent heat" in s:
                out.append((i, energy(1, 2) / d["mass"]))
            elif "specific heat capacity" in s:
                out.append((i, energy(2, 3) / d["mass"] / (d["Tb"] - d["Tm"])))
        else:
            def liquid(T):  # composition on the left liquidus, by bisection
                lo, hi = 0.0, float(d["xe"])
                for _ in range(60):
                    mid = (lo + hi) / 2
                    lo, hi = (mid, hi) if d["Ta"] * (1 - mid / d["xe"]) + d["Te"] * mid / d["xe"] > T else (lo, mid)
                return lo
            if "Solid first appears" in s:
                T = next(T / 4 for T in range(4 * d["Ta"], 4 * d["Te"], -1) if liquid(T / 4) >= n[0])
                out.append((i, T))
            elif "remains contains" in s:
                out.append((i, liquid(n[1])))
            elif "total mass that is liquid" in s:
                out.append((i, 100 * n[0] / liquid(n[1])))
    return out


def answers(u, variant):
    return globals()[u["type"]](u, variant)
