"""Tests for both skills. Usage: python tests/test_skills.py [SEEDS] [FIRST_SEED]   (default: 2 seeds from 0; needs RDKit)

Renders every Section 3 type in both styles, runs its self-check, looks for options too close to tell apart, recomputes a
sample of keys independently of the generators (s3_keys.py: the types with versions, over many seeds), then renders the
Section 1 example specs and some broken ones.
"""
import collections, contextlib, dataclasses, datetime, glob, importlib, io, itertools, json, math, os, re, subprocess, sys, tempfile

import matplotlib.pyplot as plt

import s3_keys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEEDS = int(sys.argv[1]) if len(sys.argv) > 1 else 2
FIRST = int(sys.argv[2]) if len(sys.argv) > 2 else 0
failures = []
sys.stdout.reconfigure(encoding="utf-8")


def expect(ok, message):
    if not ok:
        failures.append(message)


def load(skill, *names):
    """Both skills have modules with the same names, so import each skill's own copies."""
    path = os.path.join(ROOT, "skills", skill, "scripts")
    for name in ("make_unit", "selfcheck", "present"):
        sys.modules.pop(name, None)
    sys.path.insert(0, path)
    modules = [importlib.import_module(n) for n in names]
    sys.path.remove(path)
    return modules


def key(q):
    return q["options"]["ABCD".index(q["answer"])]


def indicator(u):
    """The one indicator in the table whose range holds the pH at equivalence, from pH = 7 + (pKa + log c) / 2 for the salt."""
    d = u["data"]; pH = 7 + (d["pKa"] + math.log10(d["Ca"] * d["Va"] / (d["Va"] + d["Veq"]))) / 2
    fits = [name for name, span in u["tables"][0][2] if float(span.split(" – ")[0]) <= pH <= float(span.split(" – ")[1])]
    return fits[0] if len(fits) == 1 else f"none or several: {fits}"


def hydrogens_on_n_or_o(smiles):
    from rdkit import Chem
    return sum(a.GetTotalNumHs() for a in Chem.MolFromSmiles(smiles).GetAtoms() if a.GetSymbol() in "NO")


def independent_keys(u):
    """(question number, value) pairs worked out from the raw data without the generator's own formulas."""
    d, qs = u["data"], u["questions"]
    if u["type"] == "multiseries_line":
        P = float(re.search(r"pressure of (\d+) kPa", qs[0]["stem"]).group(1))
        sat = lambda p50, P: 100 / (1 + (p50 / P) ** d["n"])
        drop = {t: sat(p, d["hi"]) - sat(p, d["lo"]) for t, p in zip(d["temps"], d["p50"])}
        return [(1, sat(d["p50"][1], P)), (2, f"{max(drop, key=drop.get)} °C")]
    if u["type"] == "table_kinetics":
        r = d["rates"]
        m, n = round(math.log2(r[1] / r[0])), round(math.log2(r[2] / r[0]))
        units = ["mol L⁻¹ s⁻¹", "s⁻¹", "L mol⁻¹ s⁻¹", "L² mol⁻² s⁻¹"]
        return [(1, str(m)), (2, r[0] * 4 ** (m + n)), (3, units[m + n])]
    if u["type"] == "circuit":
        parallel = 1 / (1 / d["R2"] + 1 / d["R3"])
        total = d["E"] / (d["r"] + d["R1"] + parallel)
        return [(1, total), (2, total * parallel / d["R2"])]
    if u["type"] == "titration":
        half = d["Veq"] / 2
        i = min(range(len(d["Vb"])), key=lambda i: abs(d["Vb"][i] - half))
        steepest = max(range(20, len(d["Vb"])), key=lambda i: d["pH"][i] - d["pH"][i - 1])
        return [(1, d["Cb"] * d["Vb"][steepest] / d["Va"]), (2, d["pH"][i]), (3, indicator(u))]
    if u["type"] == "structures" and "donors" in qs[0]["stem"]:
        return [(1, ["I", "II", "III", "IV"][max(range(4), key=lambda i: hydrogens_on_n_or_o(d["smiles"][i]))])]
    return []


def compare(selfcheck, u, answers, where):
    for i, value in answers:
        q = u["questions"][i - 1]
        nearest = value if isinstance(value, str) else min(q["options"], key=lambda o: abs(selfcheck.number(o) - value))
        expect(nearest == key(q), f"{where} Q{i}: key {key(q)}, independently {value}")


def many_versions(make_unit, selfcheck, versions, tmp):
    """Many seeds of each version without drawing the figures, checked against s3_keys; then one set must not repeat a version."""
    drawn = make_unit.s3_genetics, make_unit.s3_systems; save = drawn[0].save
    for module in drawn:
        module.save = lambda *a, **k: []
    for (t, variant), seed in itertools.product(versions, range(FIRST * 100, FIRST * 100 + 12)):
        where = f"{t} {variant} seed {seed}"
        u = json.loads(json.dumps(dataclasses.asdict(make_unit.make(t, seed, os.path.join(tmp, "keys"), "cbt", variant=variant)), default=float))
        given = [q["stem"] for q in u["questions"]] + [u["text"]]
        expect(t != "pedigree" or not any(key(u["questions"][0]) in s for s in given), f"{where}: a question gives away the answer to Q1")
        for i, q in enumerate(u["questions"], 1):
            expect(not (q["recompute"] and selfcheck.check_key(q, u["data"])), f"{where} Q{i}: recompute")
            expect("robability" not in q["stem"] or q["key_value"] is None or all(0 <= selfcheck.number(o) <= 1 for o in q["options"]), f"{where} Q{i}: not a probability {q['options']}")
        try:
            compare(selfcheck, u, s3_keys.answers(u, variant), where)
        except AssertionError as e:
            expect(False, f"{where}: {e}")
    for module in drawn:
        module.save = save
    out = os.path.join(tmp, "one_set")
    subprocess.run([sys.executable, make_unit.__file__, "--type", "pedigree", "--n", "6", "--seed", str(FIRST), "--out", out], check=True, capture_output=True)
    modes = [json.load(open(p, encoding="utf-8"))["data"]["mode"] for p in glob.glob(os.path.join(out, "*", "unit.json"))]
    expect(len(set(modes)) == 6, f"a set repeated a version: {sorted(modes)}")


def fair_letters(make_unit, tmp):
    """No letter may be a better guess than the others, over all types and within each one (figures are not drawn)."""
    modules = [make_unit.s3_graphs, make_unit.s3_graphs2, make_unit.s3_diagrams, make_unit.s3_genetics, make_unit.s3_systems]; saves = [m.save for m in modules]
    for m in modules:
        m.save = lambda *a, **k: []
    whole = collections.Counter()
    for t in make_unit.WEIGHTS:
        versions = make_unit.VARIANTS.get(t, [None]); one = collections.Counter()
        for variant, seed in itertools.product(versions, range(FIRST * 1000, FIRST * 1000 + max(4, 40 // len(versions)))):
            one.update(q.answer for q in make_unit.make(t, seed, os.path.join(tmp, "letters"), variant=variant).questions if q.key_value is not None)
            plt.close("all")
        whole += one; n = sum(one.values())
        expect(n < 40 or max(one.values()) < 0.5 * n, f"{t}: number answers lean to one letter {dict(one)}")
    n = sum(whole.values())
    expect(all(0.2 < whole[x] / n < 0.3 for x in "ABCD"), f"number answers lean to one letter: {dict(whole)}")
    for m, save in zip(modules, saves):
        m.save = save


def section3(tmp):
    make_unit, selfcheck, present = load("gamsat-s3-graphs", "make_unit", "selfcheck", "present")
    versions = [(t, v) for t in make_unit.WEIGHTS for v in make_unit.VARIANTS.get(t, [None])]
    for (t, variant), style, seed in itertools.product(versions, ("cbt", "print"), range(FIRST, FIRST + SEEDS)):
        where, d = f"{t} {variant or ''} {style} seed {seed}", os.path.join(tmp, f"{variant or t}_{style}_{seed}")
        make_unit.make(t, seed, d, style, variant=variant)
        u, fails, _ = selfcheck.check_unit(d)
        expect(not fails, f"{where}: {fails}")
        for i, q in enumerate(u["questions"], 1):
            if q["key_value"] is not None:
                values = sorted(map(selfcheck.number, q["options"]))
                expect(all(b - a >= 0.075 * max(abs(a), abs(b)) for a, b in zip(values, values[1:])), f"{where} Q{i}: options too close {q['options']}")
        compare(selfcheck, u, independent_keys(u), where)
    fair_letters(make_unit, tmp)
    many_versions(make_unit, selfcheck, [v for v in versions if v[1]], tmp)
    work, out = os.path.join(tmp, "graph_options_cbt_%d" % FIRST), os.path.join(tmp, "shown")
    open(os.path.join(work, "stale.png"), "w").close()
    with contextlib.redirect_stdout(io.StringIO()):
        present.present(work, out)
    expect(sorted(os.listdir(out)) == ["option_A.png", "option_B.png", "option_C.png", "option_D.png", "unit.md"], f"present.py copied {os.listdir(out)}")


def section1(tmp):
    make_unit, selfcheck = load("gamsat-s1-visuals", "make_unit", "selfcheck")
    for path in sorted(glob.glob(os.path.join(ROOT, "tests", "s1_specs", "*.json"))):
        with open(path, encoding="utf-8") as f:
            spec = json.load(f)
        d = os.path.join(tmp, os.path.basename(path)[:-5])
        make_unit.build(spec, d)
        expect(not selfcheck.check(d)[1], f"{path}: {selfcheck.check(d)[1]}")
        with open(os.path.join(d, "unit.json"), encoding="utf-8") as f:
            built = json.load(f)["questions"]
        meaning = lambda q: (key(q), {q["options"]["ABCD".index(x)]: why for x, why in q["why_wrong"].items()})
        expect([meaning(q) for q in built] == [meaning(q) for q in spec["questions"]], f"{path}: mixing changed a key or a reason")
        with open(os.path.join(d, "answers.md"), encoding="utf-8") as f:
            expect(re.findall(r"^\*\*\d+\. ([A-D])\*\*", f.read(), re.M) == [q["answer"] for q in built], f"{path}: answers.md letters")
    def length_faults(*keys):
        """Self-check messages about length for a unit whose keys have these lengths, against wrong options of 30 characters."""
        one = lambda i, n: {**spec["questions"][0], "stem": f"s{i}", "options": ["k" * n, "x" * 30, "y" * 30, "z" * 30], "answer": "A", "why_wrong": dict.fromkeys("BCD", "x")}
        make_unit.build({**spec, "questions": [one(i, n) for i, n in enumerate(keys)]}, os.path.join(tmp, "lengths"))
        return [f for f in selfcheck.check(os.path.join(tmp, "lengths"))[1] if "longest" in f or "length" in f]
    expect([len(length_faults(*k)) for k in ((30, 30), (32, 30), (32,), (40, 30), (32, 32))] == [0, 0, 0, 1, 1], "Section 1 length checks")
    letters = collections.Counter(make_unit.mixed({"stem": f"s{i}", "options": [f"o{i}", "p", "q", "r"], "answer": "A", "why_wrong": dict.fromkeys("BCD", "x")})["answer"] for i in range(2000))
    expect(all(440 < letters[x] < 560 for x in "ABCD"), f"Section 1 answers lean to one letter: {dict(letters)}")
    for options, moves in ((["I only", "II only", "I and II only", "III only"], False), (["5 %", "12 %", "20 %", "31 %"], False), (["Quadrant I", "Quadrant II", "Quadrant III", "Quadrant IV"], False),
                           (["I am sorry.", "I refuse.", "I agree.", "I doubt it."], True)):
        orders = {tuple(make_unit.mixed({"stem": f"s{i}", "options": options, "answer": "B", "why_wrong": dict.fromkeys("ACD", "x")})["options"]) for i in range(9)}
        expect((orders != {tuple(options)}) == moves, f"order of {options}")
    questions, ratings = spec["questions"], spec["chart"]["series"]
    column = {c: {city: v[i] for city, v in ratings.items()} for i, c in enumerate(spec["chart"]["categories"])}
    expect(key(questions[0]).rstrip(".") == max(ratings, key=lambda c: column["affordability"][c] + column["green space"][c]), "radar Q1 key")
    expect(max(column["culture"], key=column["culture"].get) == min(column["affordability"], key=column["affordability"].get) == "Ardley", "radar Q2 key")
    library, held = make_unit.library(), set(os.listdir(make_unit.LIBRARY)) - {"index.json"}
    expect(12 <= len(library) <= 20 and held == {e["file"] for e in library.values()}, f"library files and index differ: {held ^ {e['file'] for e in library.values()}}")
    with open(os.path.join(ROOT, "skills", "gamsat-s1-visuals", "references", "public-domain-sources.md"), encoding="utf-8") as f:
        expect(re.findall(r"^\| `([\w-]+)`", f.read(), re.M) == list(library), "the library table must list every id")
    for name, e in library.items():
        empty = [k for k in ("file", "artist", "died", "died_source", "title", "publication", "date", "source_url", "rights", "credit", "themes") if not e.get(k)]
        expect(not empty and {"caption", "context"} <= set(e) and 4 <= len(e["details"]) <= 8, f"library {name}: incomplete {empty}")
        expect(not {"questions", "answer"} & set(e), f"library {name}: no questions or keys in the index")
        expect(int(e["date"][-4:]) < 1929 and e["died"] < datetime.date.today().year - 70, f"library {name}: rights rule")
        with make_unit.Image.open(os.path.join(make_unit.LIBRARY, e["file"])) as im:
            expect(im.mode == "L" and im.format == "JPEG" and 500 <= max(im.size) <= 1000, f"library {name}: {im.mode} {im.format} {im.size}")
        d = os.path.join(tmp, "library_" + name)
        make_unit.build({"format": "IM", "questions": questions, "image": {"library": name}}, d)
        with open(os.path.join(d, "unit.md"), encoding="utf-8") as f:
            text = f.read()
        expect(not selfcheck.check(d)[1] and all(line in text for line in [e["credit"], e["context"], *e["caption"].splitlines()]), f"library {name}: unit incomplete {selfcheck.check(d)[1]}")
    own = {"path": os.path.join(make_unit.LIBRARY, e["file"]), "credit": "Own picture"}
    make_unit.build({"format": "IM", "questions": questions, "image": own}, os.path.join(tmp, "own"))
    person = {"kind": "person", "x": 5}
    cartoon = lambda elements, *bubbles: {"format": "K1", "questions": questions, "cartoons": [{"panels": [{"elements": elements, "bubbles": list(bubbles)}]}]}
    chart = lambda kind, n, **kw: {"format": "SG", "questions": questions, "chart": {
        "kind": kind, "caption": "Figure 1 Hours of unpaid care per week by industry and sex, 2019", "categories": ["Agriculture and fishing", "Health care", "Retail"],
        "series": {f"group {i}": [i + 1, i + 3, i + 2] for i in range(n)}, **kw}}
    good = {"four bars": chart("bar", 4, ylabel="hours"), "four dots": chart("dotplot", 4, xlabel="hours"), "radar": chart("radar", 4),
            "dollars": cartoon([{"kind": "sign", "x": 2, "text": "$5 OR $10"}, person], {"speaker": 0, "text": "It was $4!", "pos": [9.9, 7.4]}),
            "objects": cartoon([{"kind": k, "x": 5} for k in make_unit.OBJECTS if k != "arrow"] + [{"kind": "arrow", "x": 5, "y": 5, "dx": 1, "dy": 1}])}
    for name, spec in good.items():
        issues = make_unit.build(spec, os.path.join(tmp, name))
        expect(name == "objects" or not issues, f"{name}: {issues}")
    # Drawn parts: every value works, a person stays the same between panels, two people differ, and reruns are identical
    choices = make_unit.CHOICES["person"]
    for name, values in {**choices, "setting": make_unit.SETTINGS, "look": range(12)}.items():
        for value in values:
            element = {**person, name: [value] if name == "wear" else value} if name != "setting" else person
            spec = cartoon([element]); spec["cartoons"][0]["panels"][0]["setting"] = value if name == "setting" else "none"
            issues = make_unit.build(spec, os.path.join(tmp, "parts"))
            expect(not issues, f"{name} {value}: {issues}")
    def drawn(*panels):
        make_unit.build({**cartoon([]), "cartoons": [{"panels": [{"elements": p} for p in panels]}]}, os.path.join(tmp, "drawn"))
        with make_unit.Image.open(os.path.join(tmp, "drawn", "cartoon1.png")) as im:
            return make_unit.np.array(im)[100:-40]
    window = {"kind": "window", "x": 8.5}
    strip = drawn([person], [window, person])
    left, right = strip[:, 150:530], strip[:, 900:1280]  # panels are 720 px wide with a 30 px gap
    expect((left < 128).any() and (left == right).all(), "the same person must look the same in every panel")
    pair = drawn([{**person, "look": 0}], [{**person, "look": 1}])
    expect((pair[:, 150:530] != pair[:, 900:1280]).mean() > 0.02, "different looks must differ")
    expect((drawn([person], [window, person]) == strip).all(), "the same spec must give the same picture")
    flagged = {"hides someone's eyes": cartoon([person, {"kind": "newspaper", "x": 5.2, "y": 3.6, "text": "NEWS"}]), "covers a face": cartoon([person, {"kind": "sign", "x": 5, "y": 4.4, "text": "HELLO"}]),
               "bubbles overlap": cartoon([{"kind": "person", "x": 4}, {"kind": "person", "x": 5.5}], {"speaker": 0, "text": "one two three four"}, {"speaker": 1, "text": "five six seven eight"}),
               "no room for a tail": cartoon([{**person, "s": 1.25}], {"speaker": 0, "text": "one two three four five six seven", "pos": [5, 6.5]}),
               "too long": cartoon([{"kind": "door", "x": 5, "text": "INTERNATIONALISATION"}])}
    for message, spec in flagged.items():
        issues = make_unit.build(spec, os.path.join(tmp, "flagged"))
        expect(any(message in i for i in issues), f"expected '{message}', got {issues}")
    issues = make_unit.build({**cartoon([person]), "cartoons": [{"caption": "We wanted shoppers to remember what used to be here", "panels": [{"elements": [person]}]}]}, os.path.join(tmp, "caption"))
    expect(not issues, f"caption: {issues}")
    letter = {**questions[0], "explanation": "Option B is too extreme."}; gap = {**questions[0], "why_wrong": {"A": "x"}}
    broken = {"not their letters": {**cartoon([person]), "questions": [letter]}, "exactly the other three": {**cartoon([person]), "questions": [gap]}, "unknown mood 'smugg'": cartoon([{**person, "mood": "smugg"}]), "unknown wear": cartoon([{**person, "wear": ["cape"]}]), "unknown library id": {"format": "IM", "questions": questions, "image": {"library": "mona-lisa"}}, "clock time": cartoon([{"kind": "clock", "x": 2, "time": "noon"}]),
              "unknown setting": {**cartoon([person]), "cartoons": [{"panels": [{"setting": "moon", "elements": [person]}]}]}, "unknown kind": cartoon([{"kind": "dragon", "x": 1}]), "speaker": cartoon([person], {"speaker": 2, "text": "hi"}),
              "arrow needs dy": cartoon([{"kind": "arrow", "x": 1, "y": 2, "dx": 1}]), "no parameter": cartoon([{"kind": "desk", "x": 1, "colour": "red"}]), "axes must be": {**chart("quadrant", 1), "chart": {"kind": "quadrant", "caption": "F", "axes": ["a", "b", "c"]}}, "at most 4": chart("bar", 5, ylabel="h"), "missing": {"format": "K1"}}
    env = {k: v for k, v in os.environ.items() if k != "PYTHONUTF8"} | {"PYTHONIOENCODING": "cp1252"}
    make_unit.build(flagged["covers a face"], os.path.join(tmp, "flagged"))
    run = subprocess.run([sys.executable, selfcheck.__file__, os.path.join(tmp, "flagged")], capture_output=True, env=env)
    expect("✗".encode() in run.stdout and not run.stderr, f"selfcheck.py must report failures on a non-UTF-8 console: {run.stderr}")
    for message, spec in broken.items():
        try:
            make_unit.build(spec, os.path.join(tmp, "broken"))
            expect(False, f"broken spec accepted: {message}")
        except SystemExit as e:
            expect(message in str(e), f"expected '{message}', got {e}")


with tempfile.TemporaryDirectory() as tmp:
    section3(tmp)
    section1(tmp)
print("\n".join(failures) or f"all tests passed (seeds {FIRST}–{FIRST + SEEDS - 1})")
sys.exit(bool(failures))
