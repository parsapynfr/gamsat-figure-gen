"""Exam-level questions for the types that have versions: networks, rule systems, phase changes, pedigrees and Punnett squares.
Same idea as s3_exam.py. Here most keys come from trying every possibility: every single fault in a network, every pair of
parents, every fragment pattern, every mode of inheritance."""
import itertools, math, re
from collections import Counter
import s3_systems as net
from s3_exam import Ask, SUPPORTED, asked, fits
from s3_genetics import MODES, against

ARROW = {1: "↑", -1: "↓", 0: "no change"}
cap = lambda s: s[0].upper() + s[1:]


# ---- networks: every key is found by solving the model for each possible single change ----

def _changes(u, variant):
    """{change in words: {node: direction}} for every single change whose effect the model settles."""
    if variant == "enzyme_pathway":
        A, B, P, Q = u.data["names"]; base = net.pathway()
        options = {"enzyme E2 is missing": dict(e2=0), "enzyme E3 is missing": dict(e3=0), "enzyme E4 is missing": dict(e4=0), f"{P} no longer inhibits E1": dict(sensitive=False), "a drug inhibits E1": dict(drug=4), f"{P} is supplied in the medium": dict(supply=4)}
        sign = lambda x, y: 0 if abs(x / max(y, 1e-9) - 1) < 0.02 else 1 if x > y else -1
        return {k: dict(zip((A, B, P, Q), map(sign, net.pathway(**v), base))) for k, v in options.items()}
    edges = u.data["edges"]; inner = {b for _, b, _ in edges}; nodes = list(dict.fromkeys(n for a, b, _ in edges for n in (a, b))); out = {}
    for n in nodes:
        words = {-1: f"a disease keeps {n} rare", 1: f"extra {n} are released every week"} if variant == "food_web" else {-1: f"no {n} is produced", 1: f"the amount of {n} stays high all the time"} if n in inner else {-1: f"less {n} is present", 1: f"more {n} is present"}
        if variant == "food_web" and not any(b == n and s > 0 for _, b, s in edges):
            words = {-1: f"something keeps {n} scarce", 1: f"extra {n} is added every week"}
        for v, w in words.items():
            out[w] = net.respond(edges, {n: v})
    if variant != "food_web":
        for a, b, _ in edges:
            out[f"{b} no longer responds to {a}"] = net.respond(edges, {}, (a, b))
    return {k: v for k, v in out.items() if v}


def flow_feedback(rng, u, variant):
    a = Ask(rng, u); world = _changes(u, variant); nodes = list(next(iter(world.values()))); go = {1: "rise", -1: "fall", 0: "stay the same"}; out = []
    u.more = ("Compare levels only after they have settled at new, steady values. In each question one thing has changed, and everything else in the model works as before." if variant != "food_web" else
              "Compare numbers only after they have settled at new, steady values. In each question one thing has changed, and every other link works as before.")
    thing = "numbers" if variant == "food_web" else "levels"
    shown = lambda m, ns: ", ".join(f"{n} {ARROW[m[n]]}" for n in ns)
    def differs(c, m, ns):
        n = next(n for n in ns if world[c][n] != m[n]); return f"{n} would {go[world[c][n]]}"
    pairs = []
    for c in world:  # which single change explains the readings?
        for ns in itertools.combinations(nodes, 3):
            others = [k for k in world if any(world[k][n] != world[c][n] for n in ns)]
            if len(others) >= 3 and not any(n in c for n in ns) and any(world[c][n] for n in ns):
                near = sorted(others, key=lambda k: (sum(world[k][n] != world[c][n] for n in ns), rng.random())); pairs.append((c, ns, near[:3]))
    pairs = [p for p in pairs if fits(p[0], p[2])]
    if pairs:
        c, ns, near = rng.choice(pairs)
        out.append(a.text(f"Measurements give these changes: {shown(world[c], ns)}. (↑ = rises, ↓ = falls) Which single change could explain them?", cap(c) + ".", [(cap(k) + ".", differs(k, world[c], ns)) for k in near], f"If {c}, the model gives {shown(world[c], ns)}.", "Test each option on one reading at a time, and stop at the first mismatch."))
    word = "number of " if variant == "food_web" else "level of "
    pairs = [(c, k, n, same) for c, k in itertools.combinations(world, 2) for n in nodes if world[c][n] != world[k][n] for same in [[m for m in nodes if world[c][m] == world[k][m]]] if len(same) >= 3 and n not in c + k and fits(f"{word}{n}.", [f"{word}{m}." for m in same])]
    if pairs:  # which measurement separates two explanations?
        c, k, n, same = rng.choice(pairs)
        out.append(a.text(f"Two explanations of an observation are suggested: (1) {c}; (2) {k}. Measurements can show only whether something rises or falls. To decide between the two, it would be most useful to measure the", word + n + ".", [(word + m + ".", f"would {go[world[c][m]]} in both cases") for m in sorted(same, key=len)[-3:]],
                          f"{cap(n)} would {go[world[c][n]]} under (1) and {go[world[k][n]]} under (2). The others would change in the same direction in both cases.", "Look for the quantity that the two explanations predict differently."))
    pool = [(f"If {c}: {n} {ARROW[s]}", s == world[c][n], f"{n} would {go[world[c][n]]}") for c in rng.sample(list(world), min(6, len(world))) for n in rng.sample(nodes, 2) for s in [rng.choice([1, -1])] if n not in c]
    if len(pool) >= 3 and any(ok for _, ok, _ in pool):
        out.append(a.which("According to the model, which of the following predictions are correct? (↑ = rises, ↓ = falls)", pool, "", "Follow the arrows from the change, then go once round each loop.", skill="apply rule"))
    if variant not in ("food_web", "enzyme_pathway"):  # one arrow is reversed
        edges = [tuple(e) for e in u.data["edges"]]; found = []
        for i, (x, y, s) in enumerate(edges):
            changed = edges[:i] + [(x, y, -s)] + edges[i + 1:]
            for n in nodes:
                for v in (1, -1):
                    old, new = net.respond(edges, {n: v}), net.respond(changed, {n: v}); ns = [m for m in nodes if m != n and any(b == m for _, b, _ in edges)]
                    if old and new and n != y and len(ns) >= 2 and any(old[m] != new[m] for m in ns[:3]):
                        found.append((x, y, s, n, v, old, new, ns[:3]))
        rng.shuffle(found)
        for x, y, s, n, v, old, new, ns in found:
            key, usual = (tuple(r[m] for m in ns) for r in (new, old)); options = [usual]
            for i in rng.sample(range(len(ns)), len(ns)):
                for w in (-key[i], 1 if key[i] == 0 else 0):
                    c = key[:i] + (w,) + key[i + 1:]
                    if c != key and c not in options:
                        options.append(c)
            text = lambda c: ", ".join(f"{m} {ARROW[w]}" for m, w in zip(ns, c)); bad = lambda c: next(f"{m} would {go[k]}" for m, w, k in zip(ns, c, key) if w != k)
            if len(options) < 3 or not fits(text(key), [text(c) for c in options[:3]]):
                continue
            out.append(a.text(f"In a mutant, {x} {'inhibits' if s > 0 else 'stimulates'} {y} instead of {'stimulating' if s > 0 else 'inhibiting'} it. The level of {n} in the mutant is then {'raised' if v > 0 else 'lowered'} and held there. Which changes follow? (↑ = rises, ↓ = falls)", text(key), [(text(c), ("is the result without the mutation: " if c == usual else "") + bad(c)) for c in options[:3]],
                              f"With the arrow from {x} to {y} reversed, the model gives {text(key)}.", "Redraw the one arrow, then start again from the change.", skill="apply rule"))
            break
    return asked(out)


# ---- rule systems ----

def alkane_code(rng, u):
    a = Ask(rng, u); mirror = lambda n, br: sorted((n + 1 - p, b) for p, b in br); first = lambda n, br: min(sorted(br), mirror(n, br)); code = net._code
    valid = lambda n, br: net.longest_chain(n, br) == n and sorted(br) == first(n, br); carbons = lambda n, br: n + sum(b for _, b in br)
    u.text = u.text.replace(", C₅H₁₂. Every alkane has formula CₓH₂ₓ₊₂.", "."); u.more = "Two codes that obey both rules describe the same molecule only if they are identical. Isomers are different molecules with the same number of carbon atoms."
    every = [(n, br) for n in range(5, 9) for br in itertools.combinations_with_replacement([(p, b) for p in range(2, n) for b in (1, 2, 3)], 2) if br[0][0] != br[1][0]]
    n, br = rng.choice([x for x in every if valid(*x)]); why = lambda n, br: f"the longest chain has {net.longest_chain(n, br)} carbon atoms" if net.longest_chain(n, br) != n else f"numbering from the other end gives {code(n, first(n, br))}"
    longer = rng.sample([x for x in every if net.longest_chain(*x) > x[0]], 2); turned = rng.choice([x for x in every if net.longest_chain(*x) == x[0] and not valid(*x)]); k = rng.choice([7, 8, 9, 10]); u.data["k"] = k
    def cut(n, br):  # the last carbon of the main chain is removed
        return (n - 1, first(n - 1, br)) if all(p < n - 1 for p, _ in br) and net.longest_chain(n - 1, br) == n - 1 else None
    start = rng.choice([x for x in every if valid(*x) and cut(*x) and list(cut(*x)[1]) != sorted(x[1])]); m, new = cut(*start)
    wrong = [(m, sorted(start[1]), "keeps the old numbers, although the other end now gives lower ones"), (start[0], sorted(start[1]), "is the original molecule"), (m, sorted((p - 1, b) for p, b in start[1]), "moves every branch instead of renumbering"), (m, sorted((min(p + 1, m - 1), b) for p, b in new), "numbers one place too far")]
    seen, near = {code(m, new)}, []
    for x, y, w in wrong:
        if code(x, y) not in seen and all(p >= 1 for p, _ in y):
            seen.add(code(x, y)); near.append((code(x, y), w))
    iso = [x for x in every if valid(*x) and carbons(*x) == carbons(n, br) and x != (n, br)]; twin = code(n, mirror(n, br)); other = [x for x in every if valid(*x) and carbons(*x) != carbons(n, br)]
    out = [
        a.text("Which of the following codes obeys both rules?", code(n, br), [(code(*x), why(*x)) for x in (*longer, turned)], "Check the longest chain first, and then the numbering from both ends.", "A branch of length b on carbon a is too long if a – 1 or n – a is smaller than b.", skill="apply rule"),
        a.num(f"How many different molecules have a code of the form C{k}(a:1) that obeys both rules?", "(data['k'] + 1) // 2 - 1", [(k - 2, "counts each molecule from both ends"), (k, "allows a branch on every carbon atom"), (k // 2 + 1, "allows a branch on the first carbon atom"), ((k + 1) // 2 - 2, "leaves out one position"), (k - 1, "allows a branch at one end")], 0, "",
              f"a can be 2 to {k - 1}, but a and {k + 1} – a are the same molecule. The different ones are a = 2 to {(k + 1) // 2}.", "Positions pair up from the two ends.", skill="apply rule"),
        a.which("Which of the following statements about codes of this kind are correct?", [("No code that obeys both rules has a branch on carbon 1.", True, "such a branch would make the main chain longer"), ("Two codes that both obey the rules can have the same number of carbon atoms.", True, "they then describe isomers"), ("In a code C8(a:b) that obeys rule 1, b can be 4.", False, "a branch on carbon 4 or 5 can have 3 carbon atoms at most without making a longer chain"),
                ("A code that breaks rule 2 leaves it unclear which molecule is meant.", False, "the molecule can still be drawn from the code"), ("If the only branch is on the middle carbon of an odd main chain, numbering from either end gives the same code.", True, "the middle carbon has the same number from both ends")], "", "Test each statement on a small example.", skill="apply rule")]
    if len(near) >= 3:
        out.append(a.text(f"A reaction removes the last carbon atom (carbon {start[0]}) of the main chain of {code(*start)}. The correct code for the product is", code(m, new), near[:3], f"The main chain now has {m} carbon atoms. Counted from the other end, the branches have lower numbers: {code(m, new)}.", "After any change, test both rules again.", skill="apply rule"))
    if iso:
        out.append(a.text(f"Which of the following is an isomer of {code(n, br)}?", code(*rng.choice(iso)), [(twin, "is the same molecule, numbered from the wrong end")] * (twin != code(n, br)) + [(code(*x), f"has {carbons(*x)} carbon atoms, not {carbons(n, br)}") for x in rng.sample(other, 3)], f"An isomer has {carbons(n, br)} carbon atoms and is a different molecule.", "Count carbon atoms, then make sure that it is not the same molecule.", skill="apply rule"))
    return asked(out)


def restriction_map(rng, u):
    a = Ask(rng, u); L, P, Q = u.data["L"], u.data["P"], u.data["Q"]; sites = sorted(P + Q); f = net.fragments; join = lambda x: ", ".join(map(str, x)); show = lambda L, P, Q: f"L{L}[P: {join(sorted(P))}; Q: {join(sorted(Q))}]"
    u.more = "The pieces are separated by length on a gel, which shows how long the pieces are but not their order. Two pieces of equal length give one band."
    name = lambda s: f"{'P' if s in P else 'Q'} at {s} kb"; lost = {s: f(L, [x for x in sites if x != s]) for s in sites}; out = []
    one = [s for s in sites if sum(v == lost[s] for v in lost.values()) == 1]
    if one:
        s = rng.choice(one); wrong = [(name(x) + ".", f"would give {join(lost[x])} kb") for x in sites if x != s]
        if len(wrong) == 2:
            wrong.append(("none of the three.", f"would give {join(f(L, sites))} kb"))
        out.append(a.text(f"In a mutant of the sample, one site has been destroyed. Cutting it with both enzymes gives pieces of {join(lost[s])} kb. The site that has been destroyed is", name(s) + ".", wrong, f"Without the site at {s} kb, the pieces on either side of it stay joined.", "Find the new length that is the sum of two old ones.", skill="apply rule"))
    for _ in range(300):  # an unknown map is worked out from three gels
        M = rng.choice([20, 25, 30]); p = sorted(rng.sample(range(2, M - 1), 2)); q = [rng.choice([x for x in range(2, M - 1) if x not in p])]; gel = lambda P, Q: (f(M, P), f(M, Q), f(M, P + Q)); true = gel(p, q)
        if min(true[2]) < 2 or len(set(true[2])) < 4 or len(set(true[0])) < 3 or len(set(true[1])) < 2:
            continue
        orders = {tuple(sorted((x, x + y))) for x, y, _ in itertools.permutations(true[0])}
        rivals = [(P2, [q2]) for P2 in orders for q2 in (q[0], M - q[0]) if gel(list(P2), [q2])[2] != true[2] and q2 not in P2]
        rivals = rng.sample(rivals, 3) if len(rivals) >= 3 else []
        if rivals and fits(show(M, p, q), [show(M, *r) for r in rivals]):
            out.append(a.text(f"Another linear molecule, {M} kb long, is cut in three ways. P alone gives {join(true[0])} kb, Q alone gives {join(true[1])} kb, and both together give {join(true[2])} kb. Which code fits all three results?", show(M, p, q), [(show(M, *r), f"gives {join(gel(list(r[0]), r[1])[2])} kb with both enzymes") for r in rivals],
                              "All four codes agree with P alone and with Q alone. Only one agrees with both together.", "Go straight to the double cut, because it separates the options.", skill="apply rule")); break
    k = len(sites); u.data["k"] = k
    out.append(a.num("The sample is cut with both enzymes for so short a time that each molecule is cut at some of its sites, at all of them or at none. The number of different pieces that can be found, counting pieces from different places as different, is", "(data['k'] + 1) * (data['k'] + 2) // 2", [(k + 1, "counts only the pieces of a complete cut"), (2 ** k, "counts the ways of choosing sites"), (2 * (k + 1), "counts pieces that start at an end only, twice"), ((k + 1) * k // 2, "leaves out the pieces between neighbouring sites"), ((k + 1) * (k + 2), "counts each piece twice"), ((k + 1) ** 2, "multiplies starts by ends without ordering them"), (k + 2, "adds the uncut molecule only")], 0, "",
                     f"A piece runs between any two of the {k + 2} points: {k} sites and 2 ends. That gives {k + 2} × {k + 1} ÷ 2 = {(k + 1) * (k + 2) // 2}.", "Choose two points out of all sites and ends.", skill="apply rule"))
    ring = f(L, sites, True); out.append(a.which("The two ends of the sample are joined to make a circle. Which of the following statements are correct?", [("Cutting the circle with both enzymes gives one piece fewer than cutting the linear molecule.", True, "the two end pieces are now joined"), ("When both enzymes are used, the circle gives a longer longest piece than the linear molecule.", ring[0] > f(L, sites)[0], f"the circle gives {join(ring)} kb and the linear molecule {join(f(L, sites))} kb"),
        ("One cut anywhere in the circle gives a linear molecule of full length.", True, "one cut opens the circle"), ("Cutting the circle with P alone gives as many pieces as cutting the linear molecule with P alone.", False, "two cuts give two pieces in a circle and three in a linear molecule")], "", "Only the two end pieces are affected.", skill="apply rule"))
    return asked(out)


def shell_rules(rng, u):
    a = Ask(rng, u); e, s = u.data["extra"], u.data["spins"]; room = lambda n: s * (n + e) ** 2; full = room(1) + room(2); give, get = rng.choice([(1, 2), (2, 1), (3, 1), (1, 3)]); u.data.update(full=full)
    u.more = "An atom has as many electrons as protons. Atoms form ions by losing or gaining the smallest number of electrons that leaves them with full shells only."
    M, X = full + give, full - get; low = str.maketrans("23", "₂₃"); formula = lambda m, x: f"M{str(m).translate(low) if m > 1 else ''}X{str(x).translate(low) if x > 1 else ''}"; key = formula(get, give)
    return asked([
        a.num("An ion with a charge of 2+ has the same number of electrons as the second unreactive element. The number of protons in its nucleus is", "data['full'] + 2", [(full, "gives the number of electrons"), (full - 2, "adds electrons instead of removing them"), (room(2) + 2, "forgets the first shell"), (12, "is the value in our universe"), (full + 1, "removes one electron only"), (2 * full + 2, "counts the electrons twice"), (full + 4, "doubles the charge")], 0, "",
              f"The second unreactive element has {room(1)} + {room(2)} = {full} electrons. The ion has lost 2, so it has {full + 2} protons.", "Protons = electrons + charge.", skill="apply rule", gap=0.03),
        a.num("How many elements have their outermost electrons in the third shell?", "data['spins'] * (3 + data['extra'])**2", [(full + room(3), "gives the atomic number of the last of them"), (room(2), "uses the second shell"), (18, "is the capacity in our universe"), (s * (2 * (2 + e) + 1), "counts one value of l only"), ((3 + e) ** 2, "counts orbitals"), (room(4), "uses the fourth shell"), (2 * room(3), "doubles the answer")], 0, "",
              f"One element for each electron that the shell can hold: {s} × {(3 + e) ** 2} = {room(3)}.", "Shells fill in order, so the number of elements equals the capacity.", skill="apply rule"),
        a.text(f"Element M has the atomic number {M}, and element X has the atomic number {X}. The formula of the compound of M and X is most likely", key, [(w, r) for w, r in ((formula(give, get), "puts each charge next to its own ion"), ("MX", "leaves a net charge"), (formula(1, give + get), "adds the two charges"), (formula(give + get, 1), "adds the two charges on the wrong ion")) if w != key][:3],
               f"Full shells need {full} electrons. M loses {give} and X gains {get}, so {get} M and {give} X give no net charge.", "Find the distance of each element from the nearest full shell.", skill="apply rule"),
        a.which("Suppose that one orbital could hold twice as many electrons, and that nothing else changed. Which of the following statements would be correct?", [("The number of orbitals in each shell would double.", False, "the rules for n, l and m do not change"), ("The atomic number of the second unreactive element would double.", True, "the capacity of both shells doubles"), ("The ratio of the capacity of shell 3 to that of shell 2 would be the same.", True, "both capacities double"), ("More values of m would be allowed in each shell.", False, "m depends on l only"), ("Twice as many elements would have their outermost electrons in the second shell.", True, "this number equals the capacity of the shell")], "", "Capacity = orbitals × electrons per orbital, and only the second factor changes.", skill="apply rule")])


def fatty_acid_code(rng, u):
    a = Ask(rng, u); code = lambda c, at: f"C{c}:{len(at)}({','.join(map(str, at))})"; C0, at0 = rng.choice([(18, (9, 12)), (18, (9, 12, 15)), (16, (9,)), (18, (9,))])
    u.more = (f"Animal cells can change a fatty acid in only two ways: (1) they add two carbon atoms at the COOH end; (2) they add one new C=C bond, three carbons closer to the COOH group than the existing C=C bond that is nearest to it. The new bond must start at carbon 4 or higher.")
    def grow(x):
        c, at = x; return [(c + 2, tuple(p + 2 for p in at))] + ([(c, (at[0] - 3, *at))] if at[0] >= 7 else [])
    depth = {(C0, at0): 0}; line = [(C0, at0)]
    while line:
        x = line.pop(0)
        if depth[x] < 4:
            for y in grow(x):
                if y not in depth:
                    depth[y] = depth[x] + 1; line.append(y)
    made = [x for x in depth if depth[x] in (2, 3) and len(x[1]) > len(at0)]; key = rng.choice(made); c, at = key; wrong = []
    for w, r in (((c, tuple(p + 3 for p in at)), "its last double bond is at a different distance from the CH₃ end, and neither change can alter that"), ((c, tuple(p - 1 for p in at)), "its last double bond is at a different distance from the CH₃ end, and neither change can alter that"), ((c, at[1:] + (at[-1] + 3,)), "it has a new bond on the CH₃ side of the old ones"), ((c - 2, at), "its last double bond is closer to the CH₃ end than in the starting acid"), ((c + 1, tuple(p + 1 for p in at)), "carbon atoms are added in twos")):
        if w not in depth and max(w[1]) < w[0] - 1 and min(w[1]) >= 4 and w != key:
            wrong.append((code(*w), r))
    omega = lambda x: x[0] - x[1][-1]; D = rng.choice([2, 3, 4]); om = rng.choice([3, 6]); C = rng.choice([18, 20, 22]); mol = rng.choice([0.05, 0.10]); pos = lambda C, D, om: tuple(C - om - 3 * i for i in range(D))[::-1]; true = pos(C, D, om); u.data.update(steps=depth[key]); out = []
    if len(dict(wrong)) >= 3:
        out.append(a.text(f"Which of the following can an animal cell make from {code(C0, at0)}?", code(*key), rng.sample([(w, x) for w, x in dict(wrong).items()], 3), f"Both changes leave the CH₃ end alone, so the product is also ω-{omega((C0, at0))}. {code(*key)} needs {depth[key]} changes.", "Compare the ω numbers first.", skill="apply rule"))
    out += [a.num(f"The smallest number of changes needed to turn {code(C0, at0)} into {code(*key)} in an animal cell is", "data['steps']", [(depth[key] + 1, "counts the starting acid as well"), (depth[key] - 1, "misses one change"), (len(at) + (c - C0) // 2, "counts all double bonds as new"), (depth[key] + 2, "adds carbon atoms one at a time"), (depth[key] + 3, "counts carbon atoms and bonds separately"), (depth[key] + 4, "counts every position that differs")], 0, "",
                  f"{(c - C0) // 2} addition(s) of two carbon atoms and {len(at) - len(at0)} new double bond(s).", "Count carbon pairs, then new bonds.", skill="apply rule"),
            a.text(f"A fatty acid with {C} carbon atoms is ω-{om}, and its double bonds start three carbons apart. One I₂ molecule (254 g mol⁻¹) adds across each C=C bond, and {mol:.2f} mol of the acid reacts with {mol * D * 254:.0f} g of I₂. Its code is", code(C, true), [(code(C, pos(C, x, y)), w) for x, y, w in ((D, 9 - om, f"is ω-{9 - om}"), (D - 1 if D > 2 else D + 1, om, f"has {D - 1 if D > 2 else D + 1} double bonds, and {D} react"), (D + 1 if D < 4 and D > 2 else D - 1 if D == 4 else 4, 9 - om, "has the wrong number of double bonds and the wrong ω number"))],
                   f"{mol * D * 254:.0f} g is {mol * D:.2f} mol of I₂, so there are {D} double bonds. The last one starts at carbon {C} – {om} = {C - om}.", "Amount of I₂ ÷ amount of acid gives the number of bonds.", skill="apply rule"),
            a.which("Which of the following statements about the changes in animal cells are correct?", [("The ω number of a fatty acid stays the same.", True, "both changes happen on the COOH side of the existing double bonds"), ("An ω-6 fatty acid can be turned into an ω-3 fatty acid.", False, "that needs a new bond near the CH₃ end"), ("Adding two carbon atoms raises the number of the carbon at which every double bond starts.", True, "carbon 1 is always the COOH carbon, so every number rises by 2"), ("A fatty acid with no C=C bonds can be given one by change (2).", False, "change (2) needs an existing double bond"), ("Each change removes hydrogen atoms from the molecule.", False, "adding two carbon atoms also adds hydrogen atoms")], "", "Ask which end of the molecule each change affects.", skill="apply rule")]
    return asked(out)


# ---- phase changes ----

def pressure_temperature(rng, u):
    a = Ask(rng, u); Tt, Pt, Tc, Pc = (u.data[k] for k in ("Tt", "Pt", "Tc", "Pc")); low, mid = Tt - 20, (Tt + Tc) // 2; right = u.data["lean"] > 0; side = "right" if right else "left"
    u.more = "A substance is supercritical when both its temperature and its pressure are above those of the critical point. Freeze-drying removes a solid by turning it directly into gas."
    return asked([
        a.text("To freeze-dry a wet sample in which R is the frozen liquid, the pressure during drying must be", f"below {Pt} kPa, whatever the temperature.", [(f"above {Pt} kPa, whatever the temperature.", "R would melt before it turned into gas"), (f"below {Pc} kPa, whatever the temperature.", f"between {Pt} and {Pc} kPa the solid melts when it is warmed"), (f"exactly {Pt} kPa, whatever the temperature.", "at this pressure liquid can also form")], f"Below the triple-point pressure ({Pt} kPa) there is no liquid region, so the solid can only become gas.", "Find where the liquid region ends.", skill="apply rule"),
        a.text(f"Gaseous R at {low} K is slowly compressed at constant temperature to the highest pressure shown. It will", "become solid without first becoming liquid.", [("become liquid and then become solid.", f"the liquid region begins at {Tt} K"), ("become liquid and then stay liquid.", f"the liquid region begins at {Tt} K"), ("become supercritical without condensing.", f"the temperature is below {Tc} K")], f"At {low} K a vertical line goes from the gas region straight into the solid region.", "Draw a vertical line at the temperature.", skill="apply rule"),
        a.text(f"Liquid R at {mid} K can be turned into gas without any visible change of state: it never freezes or boils, and no surface between two phases is ever seen. This is done by taking it", "around the critical point: compress it, heat it and then let it expand.", [("around the triple point: cool it, let it expand and then heat it again.", "it would freeze and then sublime or melt, with visible surfaces"), ("straight across the line between liquid and gas, but extremely slowly.", "crossing the line is boiling, however slowly it is done"), ("straight up to a very high pressure at the same constant temperature.", "it would stay liquid or become solid")], "The line between liquid and gas ends at the critical point, so a path can go round its end.", "Ask where the line stops."),
        a.which(SUPPORTED, [("Solid R sinks in liquid R at the melting point.", right, f"the melting line leans to the {side}, so pressure favours the {'solid' if right else 'liquid'}, which must be denser"), (f"At {Tc + 20} K, no pressure can make R separate into liquid and gas.", True, "the line between liquid and gas ends at the critical point"), ("A higher pressure lowers the boiling temperature of R.", False, "the line between liquid and gas rises to the right"), ("A higher pressure raises the melting temperature of R.", right, f"the melting line leans to the {side}"), (f"At {Tt - 40} K, liquid R exists at some of the pressures shown.", False, "the liquid region does not reach so low a temperature at any pressure shown")], "", "Translate each statement into a point or a path on the diagram.")])


def heating_curve(rng, u):
    a = Ask(rng, u); d = u.data; m, P, t, Tm, Tb = d["mass"], d["power"], d["t"], d["Tm"], d["Tb"]; Lf = P * (t[2] - t[1]) * 60 / m / 1000; c = P * (t[3] - t[2]) * 60 / m / (Tb - Tm) / 1000; Th = Tb - 10; q = rng.choice([20, 25, 40]); k = rng.choice([2, 3]); need = 0.1 * Lf / (c * (Th - Tm)); d.update(q=q, k=k, Th=Th)
    LF = "(data['power'] * (data['t'][2] - data['t'][1]) * 60 / data['mass'] / 1000)"; CL = "(data['power'] * (data['t'][3] - data['t'][2]) * 60 / data['mass'] / (data['Tb'] - data['Tm']) / 1000)"
    u.more = "When hot and cold samples of W are mixed in the container, all of the energy that one part loses goes into the other."
    return asked([
        a.num(f"Liquid W at {Th} °C is poured onto 0.10 kg of solid W at its melting point. The smallest mass of liquid that melts all of the solid is closest to", f"0.1 * {LF} / ({CL} * (data['Th'] - data['Tm']))", [(0.1 * Lf / (c * Th), "uses the temperature, not the fall in temperature"), (0.1 * Lf / c / 100, "leaves out the fall in temperature"), (0.1, "assumes equal masses"), (0.1 * c * (Th - Tm) / Lf, "turns the ratio upside down"), (need * 2, "melts twice the mass"), (need / 2, "melts half of the mass"), (need * 3, "melts three times the mass")], 2, "kg",
              f"Melting needs 0.10 × {Lf:.0f} = {0.1 * Lf:.0f} kJ. Each kilogram of liquid gives {c:.1f} × {Th - Tm} = {c * (Th - Tm):.0f} kJ as it cools to {Tm} °C.", "Energy to melt ÷ energy given per kilogram.", gap=0.4),
        a.num(f"It is found later that {q} % of the heater's energy escaped from the container during melting. The true specific latent heat of fusion is closest to", f"{LF} * (1 - data['q'] / 100)", [(Lf, "ignores the loss"), (Lf / (1 - q / 100), "corrects the wrong way"), (Lf * (1 + q / 100), "adds the lost share"), (Lf * q / 100, "gives the energy that was lost"), (Lf * (1 - q / 100) / 2, "halves the answer"), (Lf * 1.5, "makes the loss add energy")], 0, "kJ kg⁻¹",
              f"The measured value is {Lf:.0f} kJ kg⁻¹, but only {100 - q} % of that energy entered W: {Lf * (1 - q / 100):.0f} kJ kg⁻¹.", "Less energy went in, so the true value is smaller.", gap=0.2),
        a.text("The experiment is repeated with twice the mass of W and a heater of twice the power. The new graph of temperature against time", "is the same as Figure 1.", [("has flat parts twice as long.", "each kilogram still receives the same power"), ("has slopes twice as steep.", "each kilogram still receives the same power"), ("has flat parts half as long.", "the energy needed has doubled as well")], "Power per kilogram is unchanged, so every stage takes the same time.", "Look at power ÷ mass."),
        a.num(f"With a heater {k} times as powerful, the time from the start of melting to the end of boiling would be closest to", "(data['t'][4] - data['t'][1]) / data['k']", [(t[4] / k, "counts from the start of heating"), (t[4] - t[1], "keeps the old power"), ((t[2] - t[1] + t[4] - t[3]) / k, "leaves out the warming of the liquid"), ((t[4] - t[1]) * k, "multiplies instead of dividing"), ((t[5] - t[1]) / k * 1.3, "includes the warming of the gas"), ((t[4] - t[3]) / k / 2, "counts part of the boiling only"), ((t[2] - t[1]) / k, "counts melting only")], 1, "min",
              f"In Figure 1 this takes {t[4]} – {t[1]} = {t[4] - t[1]} min. The same energy arrives {k} times as fast: {(t[4] - t[1]) / k:.1f} min.", "Same energy, more power, less time.", skill="read-off", gap=0.1),
        a.which(SUPPORTED, [("Half-way along the first flat part, solid and liquid are both present.", True, "melting is in progress and has used half of its energy"), ("During boiling, the energy of the particles as a whole increases.", True, "energy goes in, and it separates the particles"), ("The steeper a sloping part, the larger the specific heat capacity of that phase.", False, "a steep slope means that little energy is needed for each degree"), ("The latent heat of W could be found from the graph alone, without the mass.", False, "the energy must be divided by the mass"), ("Boiling 1 kg of W needs more energy than melting 1 kg of W.", t[4] - t[3] > t[2] - t[1], "the second flat part is longer, and the power is constant")], "", "Turn times into energies with the constant power.")])


def eutectic(rng, u):
    a = Ask(rng, u); d = u.data; Ta, Tb, Te, xe = d["Ta"], d["Tb"], d["Te"], d["xe"]; A, B = re.search(r"substances, (\w) and (\w)", u.text).groups(); x0 = rng.choice([10, 15, 20, 25, 30]); left = lambda x: Ta + (Te - Ta) * x / xe
    T = left(x0); xr = xe + (T - Te) * (100 - xe) / (Tb - Te); solid = 100 * (1 - x0 / xe); d["x0"] = x0
    u.more = f"As a mixture freezes, the solid that forms first is pure {A} or pure {B}, and the remaining liquid changes its composition along the sloping line until it reaches the lowest point of the liquid region."
    out = [
        a.num(f"A liquid with {x0} % {B} is cooled slowly to just above {Te} °C. The percentage of its mass that has become pure solid {A} is closest to", "100 * (1 - data['x0'] / data['xe'])", [(100 * x0 / xe, "gives the percentage that is still liquid"), (100 - x0, f"assumes that all of the {A} has frozen"), (xe, "gives the composition of the liquid"), (100 - xe, f"gives the percentage of {A} in the liquid"), (x0, f"gives the percentage of {B}"), (solid * 0.7, "stops the cooling too early"), (solid / 2, "loses a factor of two")], 0, "%",
              f"The liquid that is left contains {xe} % {B} and holds all of the {B}, so its mass is {x0}/{xe} = {100 * x0 / xe:.0f} % of the total. The rest, {solid:.0f} %, is solid.", f"All of the {B} stays in the liquid.", gap=0.1),
        a.text(f"A liquid with exactly {xe} % {B} is cooled. Unlike the other mixtures, it", "freezes completely at a single temperature.", [("never freezes at any temperature shown.", f"below {Te} °C only solids are present"), ("begins to freeze at the highest temperature.", f"it begins to freeze at {Te} °C, which is the lowest"), ("forms a single pure solid as it freezes.", "both solids form together")], f"The liquid region reaches {Te} °C at this composition, where both solids form together.", "Look at the point where the two sloping lines meet."),
        a.which("Which of the following statements about mixtures of " + f"{A} and {B} are correct?", [(f"Adding a little {B} to pure {A}, or a little {A} to pure {B}, lowers the temperature at which freezing begins.", True, "both sloping lines fall from the pure substances"), (f"Every mixture is completely solid below {Te} °C.", True, "no liquid region lies below the horizontal line"), (f"A liquid with {xe + 20} % {B} first forms solid {A}.", False, f"it lies on the {B} side of the lowest point, so {B} freezes first"), (f"As a liquid with {x0} % {B} freezes, the liquid that remains becomes richer in {A}.", False, f"{A} leaves as solid, so the liquid becomes richer in {B}"), (f"The last liquid to freeze has the same composition in every mixture.", True, f"it always contains {xe} % {B}")], "", "Follow the sloping line down to the lowest point.")]
    if xe + 6 < xr < 93:
        d["T"] = T; out.append(a.num(f"A liquid with {x0} % {B} begins to freeze at a certain temperature. A second mixture, which first forms pure solid {B}, begins to freeze at the same temperature. The percentage of {B} in the second mixture is closest to", "data['xe'] + (data['T'] - data['Te']) * (100 - data['xe']) / (data['Tb'] - data['Te'])", [(100 - x0, "assumes that the diagram is symmetrical"), (xe, "is the mixture that freezes last"), (x0, "is the first mixture"), (2 * xe - x0, "measures the same distance on the other side"), (xe + 3, "stays close to the lowest point"), (100 - xe if xe != 50 else 40, "gives the other substance"), (99, "is almost pure")], 0, "%",
            f"{x0} % {B} begins to freeze at about {T:.0f} °C. A horizontal line at {T:.0f} °C meets the other sloping line at {xr:.0f} % {B}.", "Go up, across, and then down.", skill="read-off", gap=0.07))
    else:
        out.append(u.questions[0])
    return asked(out)


# ---- pedigrees ----

def pedigree(rng, u, variant):
    a = Ask(rng, u); people = u.data["people"]; clear = u.data["clear"]; mode = u.data["mode"]; out = []; shy = {"autosomal_dominant"} & ({m for m in MODES} if mode in ("x_linked_dominant", "y_linked", "mitochondrial") else set())
    reason = {m: against(m, people, clear) for m in MODES}
    swap = lambda k: {i: p | ({"aff": not p["aff"]} if i == k else {}) for i, p in people.items()}
    u.more = "In questions about new children, assume the pattern of inheritance that best explains Figure 1, and use only what the figure proves about each parent. An unaffected person who joins the family from outside has no family history of the disorder. A pattern counts as possible if it could produce this family at all, however unlikely that would be."
    rescue = {m: [k for k in people if against(m, swap(k), clear) is None] for m in MODES if reason[m]}
    single = [m for m in rescue if len(rescue[m]) == 1]; used = None
    if single:
        used = rng.choice(single); k = rescue[used][0]; near = [i for i in people if i != k]
        close = sorted(near, key=lambda i: (i not in (reason[used] or ""), people[i]["aff"] != people[k]["aff"], rng.random()))[:3]
        out.append(a.text(f"Figure 1 rules out {MODES[used]} inheritance. If the record of one person were wrong (affected instead of unaffected, or the reverse), this pattern would become possible. The person is", k + ".", [(i + ".", f"after this change, {against(used, swap(i), clear)}") for i in close],
                          f"{cap(reason[used])}. Changing {k} removes every such conflict.", "Find each group that breaks the rule, and look for the person they share."))
    pool = [(cap(MODES[m]) + " inheritance", bool(reason[m]), reason[m] or "every parent and child in Figure 1 fits this pattern") for m in MODES if m != used and m not in shy]
    if rng.random() < 0.5 and any(not ok for _, ok, _ in pool):
        out.insert(0, a.which("On the evidence of Figure 1 and the text, which of the following patterns are possible?", [(t, not ok, w) for t, ok, w in pool], "", "Look for one family group that breaks the rule. A single exception is enough.", skill="apply rule"))
    else:
        out.insert(0, a.which("On the evidence of Figure 1 and the text, which of the following patterns are ruled out?", pool, "", "Look for one family group that breaks the rule. A single exception is enough.", skill="apply rule"))
    kids = {}
    for k, p in people.items():
        if p["father"]:
            kids.setdefault((p["father"], p["mother"]), []).append(k)
    parents = {k for pair in kids for k in pair}
    for (f, m), group in kids.items():
        ok = not people[f]["aff"] and not people[m]["aff"] and any(people[k]["aff"] for k in group)
        free = [k for k in group if not people[k]["aff"] and k not in parents]
        if ok and free and mode == "autosomal_recessive":
            k = rng.choice(free); out.append(a.num(f"{k} has a child with someone who is known to be a carrier. The probability that the child is affected is closest to", "2 / 3 * 1 / 4", [(1 / 4, f"assumes that {k} is certainly a carrier"), (1 / 8, "gives a chance of 1/2 of being a carrier"), (1 / 2, "leaves out the carrier's chance of passing the allele on"), (1 / 3, "leaves out one of the halves"), (2 / 3, f"gives the chance that {k} is a carrier"), (1 / 12, "halves the answer again"), (1 / 16, "uses 1/4 twice")], 3, "",
                             f"{k} is unaffected, with parents who are both carriers, so the chance of being a carrier is 2/3. Two carriers have an affected child with a chance of 1/4: 2/3 × 1/4 = 1/6.", "Chance of being a carrier first, then chance for the child.", skill="apply rule")); break
        women = [k for k in free if people[k]["sex"] == "F"]
        if ok and women and mode == "x_linked_recessive":
            k = rng.choice(women); out.append(a.num(f"{k} has a child with an unaffected man. The probability that the child is an affected boy is closest to", "1 / 2 * 1 / 4", [(1 / 4, f"assumes that {k} is certainly a carrier"), (1 / 2, f"gives the chance that {k} is a carrier"), (1 / 16, "halves once too often"), (1 / 6, "uses 2/3, which is for a gene that is not on the X chromosome"), (0.0, "assumes that a healthy couple cannot have an affected child"), (3 / 8, "gives the chance of an unaffected boy, wrongly weighted"), (1 / 3, "leaves out the sex of the child")], 3, "",
                             f"The mother of {k} is a carrier, so {k} is a carrier with a chance of 1/2. A carrier has an affected boy with a chance of 1/4: 1/2 × 1/4 = 1/8.", "Multiply the uncertain step by the usual 1/4.", skill="apply rule")); break
    # questions that came with the family; they already need two steps
    out += u.questions
    return out


# ---- Punnett squares ----

def _two_gene(rng, u, a):
    """Unknown parents from offspring, and conditional chances, for any phenotype rule of two unlinked genes."""
    cells = u.data["cells"]; look = {g: p for g, p in cells}; x, y = cells[0][0][0].upper(), cells[0][0][2].upper(); one = lambda c: [c + c, c + c.lower(), c.lower() * 2]; every = [g + h for g in one(x) for h in one(y)]
    if len(look) < 9:  # the cross shows only some genotypes: go by the dominant alleles
        by = {(x in g, y in g): p for g, p in look.items()}; look = {g: by[x in g, y in g] for g in every}
    gametes = lambda g: [p + q for p in g[:2] for q in g[2:]]; join = lambda p, q: "".join(sorted((p[0], q[0]))) + "".join(sorted((p[1], q[1])))
    def ratio(g, h):
        n = Counter(look[join(p, q)] for p in gametes(g) for q in gametes(h)); k = math.gcd(*n.values()); return tuple(sorted(((p, v // k) for p, v in n.items()), key=lambda t: (-t[1], t[0])))
    pairs = list(itertools.combinations_with_replacement(every, 2)); seen = Counter((tuple(sorted((look[g], look[h]))), ratio(g, h)) for g, h in pairs); found = []
    for g, h in pairs:
        same = [(i, j) for i, j in pairs if sorted((look[i], look[j])) == sorted((look[g], look[h])) and ratio(i, j) != ratio(g, h)]
        if len(ratio(g, h)) >= 2 and len(same) >= 3 and seen[tuple(sorted((look[g], look[h]))), ratio(g, h)] == 1:
            found.append((g, h, same))
    given = {g for g, _ in cells} >= set(every) and every[4]  # leave out a plain test cross, and the cross that Figure 1 already shows
    found = [x for x in found if every[-1] not in x[:2] and x[:2] != (given, given)] or found
    say = lambda r: " : ".join(f"{v} ({p})" if p[0].isdigit() else f"{v} {p}" for p, v in r); out = []; rng.shuffle(found)
    for g, h, same in found[:1]:
        het = lambda p: sum(c.islower() for c in p[0] + p[1]); near = sorted(same, key=lambda p: (abs(het(p) - het((g, h))), rng.random()))[:3]
        out.append(a.text(f"In another cross, " + (f"both parents are {look[g]}" if look[g] == look[h] else f"one parent is {look[g]} and the other is {look[h]}") + f". Their many offspring are in the ratio {say(ratio(g, h))}. The genotypes of the parents are", f"{g} and {h}.", [(f"{i} and {j}.", f"would give {say(ratio(i, j)) if len(ratio(i, j)) > 1 else 'only ' + ratio(i, j)[0][0]}") for i, j in near],
                          f"{g} × {h} gives {say(ratio(g, h))}. No other pair of parents with these appearances does.", "Use the rarest class first: it shows which alleles both parents must carry."))
    return out, look, every


def _dihybrid(rng, u, variant):
    a = Ask(rng, u); out, look, every = _two_gene(rng, u, a); cells = u.data["cells"]
    x, y = every[0][0], every[0][2]; low = x.lower() * 2 + y.lower() * 2
    u.more = "The two genes are inherited independently, and each cross gives very many offspring. A test cross is a cross with an individual that is homozygous recessive for both genes."
    if len(cells) == 16:
        kinds = Counter(p for _, p in cells); p = max(kinds, key=lambda k: (len({g for g, q in cells if q == k}), kinds[k])); both = f"data['cells']"; share = f"(sum(g == '{x + x.lower() + y + y.lower()}' for g, p in {both}) / sum(p == '{p}' for g, p in {both}))"; s = 4 / kinds[p] if look[x + x.lower() + y + y.lower()] == p else 0
        if s:
            out.append(a.num(f"Two of the offspring in Figure 1 that are {p} are chosen at random. The probability that both are heterozygous for both genes is closest to", f"{share}**2", [(s, "gives the chance for one of them"), (1 / 16, "divides by all offspring, not only by the chosen class"), (1 / 4, "gives the share among all offspring"), (2 * s if s < 0.5 else 1, "adds the chances instead of multiplying"), (s ** 2 / 2, "halves the answer"), (s ** 3, "multiplies once too often"), (0.75, "uses a 3 : 1 ratio")], 2, "",
                             f"{kinds[p]} of 16 cells are {p}, and 4 of these are heterozygous for both genes: (4/{kinds[p]})² = {s * s:.2f}.", "Restrict the square to the chosen class, then multiply.", skill="apply rule"))
        n = len({g for g, q in cells if q == p}); u.data["class_"] = p
        out.append(a.num(f"The number of different genotypes among the offspring in Figure 1 that are {p} is", "len({g for g, p in data['cells'] if p == data['class_']})", [(kinds[p], "counts cells, although some contain the same genotype"), (n - 1, "misses one genotype"), (n + 1, "includes one genotype with another appearance"), (9, "gives the number of genotypes in the whole square"), (n + 2, "includes two genotypes with another appearance"), (n - 2, "misses two genotypes"), (16, "counts every cell"), (n + 4, "counts some genotypes twice")], 0, "",
                         f"They are {', '.join(sorted({g for g, q in cells if q == p}))}.", "Count kinds of genotype, not cells.", skill="apply rule"))
        same = [g for g in every if look[g] == p]; tests = {g: {look[x_ + y_] for x_ in {"".join(sorted((c, x.lower()))) for c in g[:2]} for y_ in {"".join(sorted((c, y.lower()))) for c in g[2:]}} for g in same}
        pure = [g for g in same if len(tests[g]) == 1]; share = sum(q == p and g in pure for g, q in cells) / kinds[p]; u.data["pure"] = pure
        if 0 < share < 1:
            out.append(a.num(f"One of the offspring in Figure 1 that are {p} is used in a test cross. The probability that all of the many offspring of the test cross look alike is closest to", "sum(p == data['class_'] and g in data['pure'] for g, p in data['cells']) / sum(p == data['class_'] for g, p in data['cells'])", [(1 - share, "gives the chance that they do not all look alike"), (len(pure) / len(same), "counts genotypes as equally common"), (1 / kinds[p], "considers one cell only"), (share * kinds[p] / 16, "divides by all offspring"), (0.5, "assumes equal chances"), (0.25, "uses a single gene"), (0.75, "uses a 3 : 1 ratio")], 2, "",
                             f"The genotypes that give offspring of one kind only are {', '.join(pure)}. They fill {round(share * kinds[p])} of the {kinds[p]} cells that are {p}.", "List the genotypes that give one kind of offspring, then weight them by their cells.", skill="apply rule"))
    out += u.questions
    return asked(out)


def _single(rng, u, variant):
    a = Ask(rng, u); d = u.data; cells = d.get("cells", []); base = u.questions; names = list(dict.fromkeys(p for _, p in cells))
    if variant == "complete_dominance":
        dom = Counter(p for _, p in cells).most_common(1)[0][0]; rec = next(p for p in names if p != dom)
        u.more = f"In later experiments, animals are mated at random, and each mating gives many offspring."
        out = [a.num(f"All of the {dom} offspring from Figure 1 are allowed to mate with one another at random. The fraction of their offspring that is {rec} is closest to", "(2 / 3 * 1 / 2)**2", [(1 / 4, "assumes that all of the parents are heterozygous"), (1 / 6, "squares only one of the two factors"), (4 / 9, "gives the chance that both parents are heterozygous"), (1 / 3, "gives the share of recessive alleles"), (1 / 16, "uses 1/4 twice"), (1 / 36, "halves once too often"), (0.75, "gives a 3 : 1 ratio")], 2, "",
                     f"Among the {dom} animals 1/3 are homozygous and 2/3 heterozygous, so 1/3 of their alleles are recessive. (1/3)² = 1/9.", "Work with the share of alleles in the parents.", skill="apply rule"),
               base[0], base[2], base[1]]
    elif variant == "incomplete_dominance":
        g = rng.choice([2, 3]); mid = next(p for q, p in cells if q == "RW"); d["g"] = g; red = next(p for q, p in d["selfed"] if q == "RR"); white = next(p for q, p in d["selfed"] if q == "WW")
        u.more = "Plants of this species can also fertilise themselves. When they do, all of the seeds are sown, and every plant has the same number of offspring."
        out = [a.num(f"One {mid} plant and all of its descendants fertilise themselves. After {g} generations, the fraction of {mid} plants is closest to", "0.5**data['g']", [(0.5 ** (g + 1), "counts one generation too many"), (0.5 ** (g - 1), "counts one generation too few"), (1 / 3, "assumes that the three colours become equally common"), (0.5 / g, "divides instead of halving each time"), (0.75, "uses a 3 : 1 ratio"), (0.0, "assumes that the heterozygotes disappear"), (0.05, "counts too many generations")], 3, "",
                     f"Homozygous plants breed true. Half of the offspring of each {mid} plant are {mid}, so the fraction is (1/2)^{g}.", "Only the heterozygotes keep dividing.", skill="apply rule"),
               a.text(f"A grower wants seed that will give only {mid} plants. The grower should collect seed from", f"{red} plants pollinated by {white} plants.", [(f"{mid} plants pollinated by {mid} plants.", f"only half of the offspring would be {mid}"), (f"{mid} plants that fertilise themselves.", f"only half of the offspring would be {mid}"), (f"{red} plants pollinated by {mid} plants.", f"only half of the offspring would be {mid}")], f"Only RR × WW gives RW every time.", f"Every {mid} plant needs one allele of each kind."),
               a.which("Which of the following crosses can give plants of all three colours?", [(f"{mid} × {mid}", True, "RW × RW gives RR, RW and WW"), (f"{red} × {white}", False, f"all of the offspring are {mid}"), (f"{mid} × {white}", False, "no offspring can be RR"), (f"{red} × {mid}", False, "no offspring can be WW")], "", "All three colours need an R and a W from each parent.", skill="apply rule"), base[1], base[0]]
    elif variant == "multiple_alleles":
        u.more = "In questions about other families, no genotype is known unless it is stated. Red cells of group A carry antigen A, those of group B carry antigen B, those of group AB carry both, and those of group O carry neither. A person can safely receive red cells that carry no antigen missing from their own cells."
        safe = lambda give, to: set(give.replace("O", "")) <= set(to.replace("O", "")); groups = [p for _, p in cells]; mum = {"IᴬIᴮ": "AB", "Iᴬi": "A", "Iᴮi": "B", "ii": "O"}; g = next((k for k in mum if f"woman with genotype {k} " in u.text), None)
        out = [a.num("A group A woman and a group B man have a child of group O. The probability that their next child has the same blood group as one of its parents is closest to", "0.5", [(0.25, "counts one of the two groups"), (0.75, "counts group AB as well"), (0.0, "expects group O or AB only"), (1.0, "expects each child to be like a parent"), (0.67, "leaves out group O"), (0.33, "counts the groups as three equal classes"), (0.125, "multiplies the two chances")], 2, "",
                     "A child of group O shows that the parents are Iᴬi and Iᴮi. Their children are A, B, AB or O, each with a chance of 1/4, so A or B has a chance of 1/2.", "The first child reveals both hidden i alleles.", skill="apply rule"),
               a.which("Which of the following statements must be true?", [("A person of group O can give red cells to anyone.", True, "group O cells carry no antigen"), ("Two parents of group A cannot have a child of group O.", False, "both could be Iᴬi"), ("A parent of group AB cannot have a child of group O.", True, "the parent passes on Iᴬ or Iᴮ"), ("A person of group AB can give red cells to anyone.", False, "AB cells carry both antigens"), ("Two parents of group O can have children of group O only.", True, "both are ii")], "", "Write the possible genotypes for each group.", skill="apply rule")]
        share = sum(safe(p, mum[g]) for p in groups) / len(groups) if g else 0
        if 0 < share < 1:
            d["safe"] = [safe(p, mum[g]) for p in groups]
            out.insert(1, a.num("The probability that the couple's child could safely give red cells to its mother is closest to", "sum(data['safe']) / len(data['safe'])", [(1 - share, "gives the chance that the child could not"), (0.5, "assumes equal chances"), (0.25, "counts one cell of the square"), (0.75, "counts three cells of the square"), (1.0, "assumes that relatives always match"), (0.0, "assumes that relatives never match"), (0.125, "halves once too often")], 2, "",
                                f"The mother is group {mum[g]}. The possible children are {', '.join(groups)}, and {sum(d['safe'])} of the {len(groups)} carry no antigen that she lacks.", "Find the children's groups, then apply the rule in the right direction.", skill="apply rule"))
        out += [base[1], base[0]]
    elif variant == "x_linked":
        n = rng.choice([50, 100, 200]); d["n"] = n
        u.more = "In questions about other families, a person's genotype is unknown unless it is stated or can be worked out. No new mutations occur."
        out = [a.num("A healthy woman has a brother with the disorder. Their parents are both healthy. The woman has a child with a healthy man. The probability that the child is an affected boy is closest to", "1 / 2 * 1 / 4", [(1 / 4, "assumes that the woman is certainly a carrier"), (1 / 2, "gives the chance that the woman is a carrier"), (1 / 6, "uses 2/3, which is for a gene that is not on the X chromosome"), (1 / 16, "halves once too often"), (0.0, "assumes that a healthy couple cannot have an affected child"), (3 / 8, "gives the wrong share of boys"), (1 / 3, "leaves out the sex of the child")], 3, "",
                     "Her mother must be a carrier, so she is a carrier with a chance of 1/2. A carrier has an affected boy with a chance of 1/4. 1/2 × 1/4 = 1/8.", "Work from the brother to the mother, then down to the woman.", skill="apply rule"),
               a.num(f"In a large population, 1 in {n} males has the disorder. If mating is random, the fraction of females with the disorder is closest to", "1 / data['n']**2", [(1 / n, "assumes the same fraction in both sexes"), (2 / n, "gives the fraction of females who are carriers"), (1 / (2 * n), "halves the fraction for males"), (1 / n ** 2 * 4, "squares the fraction of carriers"), (1 / n ** 3, "multiplies once too often"), (1 / n ** 2 / 4, "adds an extra 1/4 for the parents")], "sci", "",
                     f"Males have one X chromosome, so 1 in {n} of all X chromosomes carries the allele. A female needs two: (1/{n})² = {1 / n ** 2:.1e}.".replace("e-0", " × 10^–"), "The fraction of affected males is the share of the allele.", skill="apply rule"),
               a.which("An affected man has children with a woman who does not carry the allele. Which of the following statements are correct?", [("None of their children is affected.", True, "sons receive his Y chromosome, and daughters have a normal allele from their mother"), ("All of their daughters are carriers.", True, "each receives his only X chromosome"), ("Half of their sons are carriers.", False, "sons receive his Y chromosome, and a male with the allele would be affected"), ("Some of the sons of their daughters may be affected.", True, "the daughters are carriers"), ("The disorder can no longer appear in the family.", False, "the daughters are carriers")], "", "Follow the man's X chromosome.", skill="apply rule"), base[1], base[0]]
    elif variant == "lethal_allele":
        alive = [p for p in names if p != "dies"]; odd = next(p for q, p in cells if p != "dies" and q[0] != q[1]); usual = next(p for p in alive if p != odd); later = "hatched" if "hatch" in base[0].stem else "were born"
        u.more = f"In later experiments, animals mate at random, and each mating of two living animals is equally common."
        out = [a.num(f"The living offspring from Figure 1 mate with one another at random. Among their living offspring, the fraction that is {odd} is closest to", "(2 * 1/3 * 2/3) / (1 - (1/3)**2)", [(2 / 3, "repeats the result of the first cross"), (4 / 9, "forgets to leave out the embryos that die"), (1 / 3, "gives the share of the lethal allele"), (3 / 4, "uses a 3 : 1 ratio"), (1 / 9, "gives the share of embryos that die"), (0.25, "gives the share of one genotype in Figure 1"), (0.9, "makes the allele spread")], 2, "",
                     f"Among the living, 2/3 are heterozygous, so 1/3 of the alleles are lethal. Embryos: 1/9 die, 4/9 are {odd} and 4/9 are {usual}. Of the living, half are {odd}.", "Allele shares first, then remove the dead embryos.", skill="apply rule"),
               a.text(f"Suppose that the {next(q for q, p in cells if p == 'dies')} animals died a few weeks after they {later}, and not as embryos. A difference from the present results would be that crosses between two {odd} animals gave", "as many young as other crosses, before any of them died.", [("fewer young than other crosses, counted before any died.", "this is the present result, because the embryos die early"), (f"only {odd} young, counted at any time.".replace("counted at any time", "whenever they were counted"), f"a quarter are {usual}"), ("more young than other crosses, before any of them died.", "no extra young are produced")], "Early death lowers the number that is counted at the start. Later death does not.", "Ask at which moment the dead animals leave the count."),
               base[1], base[2], base[0]]
    elif variant == "sex_influenced":
        u.more = "In questions about other crosses, a sheep's genotype is unknown unless it is stated or can be worked out from its horns, its sex or its offspring."
        out = [a.text("Two hornless sheep have a lamb that grows horns. The lamb must be", "a ram with the genotype Hh.", [("a ram with the genotype HH.", "its father is hornless, so he is hh and gives h"), ("a ewe with the genotype Hh.", "an Hh ewe has no horns"), ("a ewe with the genotype HH.", "its father is hornless, so he is hh and gives h")], "The hornless father is hh, so the lamb has at least one h. A horned lamb with an h must be an Hh ram.", "Start with the parent whose genotype is certain."),
               a.num("An Hh ram and an Hh ewe have a lamb that grows horns. The probability that this lamb is a ewe is closest to", "(1/4) / (1/4 + 3/4)", [(1 / 2, "ignores the difference between the sexes"), (1 / 8, "gives the chance of a horned ewe among all lambs"), (1 / 3, "compares ewes with rams instead of with all horned lambs"), (3 / 4, "gives the chance that it is a ram"), (0.0, "assumes that ewes never have horns"), (0.67, "counts genotypes, not lambs"), (0.6, "gives equal weight to HH and Hh")], 2, "",
                     "3/4 of the rams and 1/4 of the ewes grow horns. Of the horned lambs, 1/4 ÷ (3/4 + 1/4) are ewes.", "Compare only the horned lambs.", skill="apply rule"),
               a.which("Which of the following statements must be true?", [("All male lambs of a horned ewe grow horns.", True, "she is HH, so every lamb has an H, and Hh rams have horns"), ("All female lambs of a hornless ram are hornless.", True, "he is hh, so no ewe lamb can be HH"), ("The gene is carried on the X chromosome.", False, "the text says that it is autosomal"), ("Two horned parents have only horned lambs.", False, "an Hh ram and an HH ewe can have an Hh ewe lamb, which has no horns"), ("A hornless ewe has the genotype hh.", False, "she could be Hh")], "", "Horned ewe = HH, hornless ram = hh. The others are uncertain.", skill="apply rule"), base[1], base[0]]
    elif variant == "imprinting":
        u.more = "Outside Figure 1, Gg means one copy of each allele, from either parent. The marks that switch a copy off are removed and made again in each generation, according to the sex of the parent who passes the copy on."
        out = [a.text("A child is affected, although both parents are healthy. The most likely explanation is that the father", "is Gg and received g from his mother.", [("is Gg and received g from his father.", "he would then express g and be affected"), ("is GG and passed on a switched-off copy.", "copies from a father are never switched off"), ("is gg and does not express either copy.", "he would then be affected")], "The child expresses its father's copy, which must be g. The healthy father expresses G from his own father, so his g came from his mother.", "Work back one generation at a time."),
               a.which("Which of the following statements must be true?", [("An affected woman with a GG partner has only healthy children.", True, "the children express their father's G"), ("A healthy man can have affected children.", True, "he may carry a silent g from his mother"), ("Two affected parents have only affected children.", False, "an affected father can be Gg and pass on G"), ("A healthy person has the genotype GG.", False, "the person may carry a silent g from the mother"), ("Affected children of healthy parents received g from their father.", True, "only the father's copy is expressed")], "", "Only the father's copy counts, in every generation.", skill="apply rule"),
               a.num("An affected Gg man has a son with a GG woman. Later, this son has a child with a GG woman. The probability that this grandchild is affected is closest to", "1 / 2 * 1 / 2", [(1 / 2, "leaves out one generation"), (1 / 8, "halves once too often"), (0.0, "assumes that g becomes silent for ever"), (1.0, "assumes that g is always passed on"), (0.75, "gives the chance of being healthy"), (1 / 16, "halves twice too often"), (0.33, "counts three classes")], 2, "",
                     "The son receives g with a chance of 1/2, and he passes it on with a chance of 1/2. A copy from a father is always expressed: 1/4.", "Each man in the line passes g on with a chance of 1/2.", skill="apply rule"), base[0], base[1]]
    elif variant == "incomplete_penetrance":
        p = d["penetrance"]; ill = p / 2; hidden = (1 - ill - 0.5) / (1 - ill); d["ill"] = ill
        u.more = "People who carry A but stay healthy pass A on in the usual way, and no new mutations occur. Unless it is stated otherwise, partners from outside the family have the genotype aa."
        out = [base[0],
               a.num("One of the couple's adult children is healthy and is past the age at which the disorder appears. The probability that the first child of this healthy person develops the disorder is closest to", "((1 - data['penetrance']) / 2) / (1 - data['penetrance'] / 2) * 0.5 * data['penetrance']", [(hidden, "gives the chance that the healthy person carries A"), (hidden * 0.5, "leaves out the penetrance"), (0.5 * 0.5 * p, "ignores that the parent is known to be healthy"), (0.0, "assumes that a healthy parent cannot pass A on"), (0.5 * p, "assumes that the healthy person carries A"), (0.25, "gives the chance of two transmissions"), (hidden * p * 0.25, "halves once too often")], 3, "",
                     f"The healthy person carries A with a chance of {hidden:.2f}, passes it on with a chance of 1/2, and the child then falls ill with a chance of {p:g}: {hidden * p / 2:.3f}.", "Three factors: carries, passes on, shows.", skill="apply rule"),
               a.text("A researcher estimates the penetrance only from families that came to a clinic because at least one child was ill. The estimate is likely to be", "too high, because families with only healthy carriers are missed.", [("too low, because families with only healthy carriers are missed.", "leaving out healthy carriers raises the share of carriers who are ill"), ("correct, because only families that carry A have been included.", "families in which nobody fell ill also carry A"), ("too low, because children who are aa have also been included.", "penetrance is worked out among carriers only")], "Penetrance = ill carriers ÷ all carriers. The method leaves out many healthy carriers.", "Ask who can never enter the sample."),
               a.which("Which of the following statements must be true?", [("Two healthy parents can have an affected child.", True, "one of them may carry A without showing it"), ("A healthy person with an affected parent and an affected child carries A.", True, "the partner is aa, so the child's A came through this person"), ("A healthy adult with an affected parent has the genotype aa.", False, "the person may carry A without showing it"), ("In a large group of carriers, everyone will become ill in the end.", False, f"only {100 * p:.0f} % ever do")], "", "Keep genotype and appearance apart.", skill="apply rule"), base[1]]
    else:  # linkage
        k = list(d["counts"]); r = (d["counts"][k[2]] + d["counts"][k[3]]) / d["total"]; letters = k[0]; X, Y = letters[0], letters[1]; s = rng.choice([5, 7, 9]); pct = round(100 * r); far = rng.choice([True, False]); third = pct + s if far else abs(pct - s); d.update(s=s, r=r)
        order = f"{X}, {Y}, D" if far else (f"{X}, D, {Y}" if s < pct else f"D, {X}, {Y}")
        reason = {f"{X}, {Y}, D": f"D would be {pct + s} % from {X}", f"{X}, D, {Y}": f"D would be {pct - s if pct > s else s - pct} % from {X}, between the two", f"D, {X}, {Y}": f"D would be further from {Y} than {X} is"}
        u.more = "Recombination frequencies are larger for genes that are further apart. Over short distances they can be added."
        out = [a.num(f"Two {X}{X.lower()}{Y}{Y.lower()} individuals, each with {X}{Y} on one chromosome and {X.lower()}{Y.lower()} on the other, are crossed. The fraction of their offspring that is {X.lower() * 2}{Y.lower() * 2} is closest to", "((1 - data['r']) / 2)**2", [(1 / 16, "assumes that the genes are on different chromosomes"), ((1 - r) / 2, "gives the share of one kind of gamete"), (1 / 4, "assumes that the genes are never separated"), (r * r / 4, "uses the recombinant gametes"), ((1 - r) ** 2, "forgets that half of these gametes carry the dominant alleles"), ((1 - r) / 4, "corrects for one parent only"), (0.12, "takes half of a quarter")], 3, "",
                     f"Each parent gives {X.lower()}{Y.lower()} gametes with a frequency of (1 – {r:.2f})/2 = {(1 - r) / 2:.2f}. Both are needed: {(1 - r) / 2:.2f}² = {((1 - r) / 2) ** 2:.3f}.", "Share of the gamete in each parent, then multiply.", skill="apply rule"),
               a.text(f"A third gene, D, is on the same chromosome. The recombination frequency is {s} % between D and {Y}, and {third} % between D and {X}. The order of the genes is", order + ".", [(o + ".", w) for o, w in {**{f"{X}, {Y}, D": f"{X} and D would be {pct + s} % apart", f"{X}, D, {Y}": f"{X} and D would be closer together than {X} and {Y}", f"D, {X}, {Y}": f"D and {Y} would be the furthest apart"}}.items() if o != order] + [("impossible to tell.", "the three frequencies fix the order")],
                      f"{X} and {Y} are {pct} % apart. The largest distance is between the two outer genes: {max(pct, s, third)} %.", "The pair with the largest frequency are the outer genes.", skill="apply rule") if third > 2 and len({pct, s, third}) == 3 else None,
               base[2], base[1], base[0]]
    return asked(out)


def punnett(rng, u, variant):
    return (_dihybrid if variant in ("independent_assortment", "recessive_epistasis", "dominant_epistasis", "complementary_genes", "duplicate_genes", "polygenic") else _single)(rng, u, variant)


RULES = {"alkane_code": alkane_code, "restriction_map": restriction_map, "shell_rules": shell_rules, "fatty_acid_code": fatty_acid_code}
PHASES = {"pressure_temperature": pressure_temperature, "heating_curve": heating_curve, "eutectic": eutectic}
EXAM = {"flow_feedback": flow_feedback, "rule_system": lambda rng, u, v: RULES[v](rng, u), "phase_diagram": lambda rng, u, v: PHASES[v](rng, u), "pedigree": pedigree, "punnett": punnett}
