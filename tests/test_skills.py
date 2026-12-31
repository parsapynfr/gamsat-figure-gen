"""Tests for both skills. Usage: python tests/test_skills.py [SEEDS] [FIRST_SEED]   (default: 2 seeds from 0; needs RDKit)

Renders every Section 3 type in both styles, runs its self-check, looks for options too close to tell apart, recomputes a
sample of keys independently of the generators (s3_exam_keys.py, and s3_keys.py for the questions that a unit comes with), checks that the values
a question needs can be read off its figure (s3_reading.py), then renders the Section 1 example specs and some broken ones.
"""
import collections, contextlib, dataclasses, datetime, glob, importlib, io, itertools, json, math, os, random, re, subprocess, sys, tempfile

import matplotlib.pyplot as plt

import s3_exam_keys, s3_keys, s3_reading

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
    for name in ("make_unit", "selfcheck"):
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


def compare(selfcheck, u, answers, where):
    for i, value in answers:
        q = u["questions"][i - 1]
        nearest = value if isinstance(value, str) else min(q["options"], key=lambda o: abs(selfcheck.number(o) - value))
        expect(nearest == key(q), f"{where} Q{i}: key {key(q)}, independently {value}")


@contextlib.contextmanager
def undrawn(make_unit, figures=None):
    """The generators run without saving their figures, which takes most of the time. The figures go to the list, if there is one."""
    modules = [make_unit.s3_graphs, make_unit.s3_graphs2, make_unit.s3_diagrams, make_unit.s3_genetics, make_unit.s3_systems]; saves = [m.save for m in modules]
    for m in modules:
        m.save = lambda fig, *a, **k: [] if figures is None else figures.append(fig) or []
    try:
        yield
    finally:
        for m, save in zip(modules, saves):
            m.save = save


def own_questions(make_unit, selfcheck, versions, tmp):
    """The questions that come with a unit, before the exam ones are added: many seeds, checked against s3_keys. Then one set must not repeat a version."""
    generators = {"titration": make_unit.s3_graphs, "phase_diagram": make_unit.s3_systems, "pedigree": make_unit.s3_genetics, "punnett": make_unit.s3_genetics}; checked = collections.Counter()
    for (t, variant), seed in itertools.product([v for v in versions if v[0] in generators and v[1] not in ("pressure_temperature", "heating_curve")], range(FIRST * 100, FIRST * 100 + 12)):
        where = f"{t} {variant} seed {seed}"; make_unit.unit.position.seed(where)
        u = getattr(generators[t], f"gen_{t}")(random.Random(seed), tmp, "cbt", **({"variant": variant} if variant else {})); plt.close("all")
        u = json.loads(json.dumps(dataclasses.asdict(u), default=float))
        for i, q in enumerate(u["questions"], 1):
            expect(not (q["recompute"] and selfcheck.check_key(q, u["data"])), f"{where} Q{i}: recompute")
            expect("robability" not in q["stem"] or q["key_value"] is None or all(0 <= selfcheck.number(o) <= 1 for o in q["options"]), f"{where} Q{i}: not a probability {q['options']}")
        try:
            found = [(1, indicator(u))] if t == "titration" else s3_keys.answers(u, variant); checked[variant] += len(found); compare(selfcheck, u, found, where)
        except AssertionError as e:
            expect(False, f"{where}: {e}")
    expect(min(checked.values()) >= 1, f"too few independent keys: {checked}")
    out = os.path.join(tmp, "one_set")
    subprocess.run([sys.executable, make_unit.__file__, "--type", "pedigree", "--n", "6", "--seed", str(FIRST), "--out", out], check=True, capture_output=True)
    modes = [json.load(open(p, encoding="utf-8"))["data"]["mode"] for p in glob.glob(os.path.join(out, "*", "unit.json"))]
    expect(len(set(modes)) == 6, f"a set repeated a version: {sorted(modes)}")


def fair_letters(make_unit, tmp):
    """No letter may be a better guess than the others, over all types and within each one."""
    whole = collections.Counter()
    for t in make_unit.WEIGHTS:
        versions = make_unit.VARIANTS.get(t, [None]); one = collections.Counter()
        for variant, seed in itertools.product(versions, range(FIRST * 1000, FIRST * 1000 + max(4, 40 // len(versions)))):
            one.update(q.answer for q in make_unit.make(t, seed, os.path.join(tmp, "letters"), variant=variant).questions if q.key_value is not None)
            plt.close("all")
        whole += one; n = sum(one.values())
        expect(n < 40 or max(one.values()) < 0.55 * n, f"{t}: number answers lean to one letter {dict(one)}")
    n = sum(whole.values())
    expect(all(0.2 < whole[x] / n < 0.3 for x in "ABCD"), f"number answers lean to one letter: {dict(whole)}")


def exam_level(make_unit, selfcheck, versions, tmp):
    """Exam questions: self-check, fair letters, no foreign names, and keys worked out by another route."""
    d = os.path.join(tmp, "exam"); judged, letters, checked = collections.Counter(), collections.Counter(), set()
    expect(set(make_unit.EXAM) == set(make_unit.WEIGHTS), "every type needs exam questions")
    for (t, variant), seed in itertools.product(versions, range(FIRST * 100, FIRST * 100 + 12)):
        where = f"exam {t} {variant or ''} seed {seed}"; make_unit.make(t, seed, d, variant=variant); plt.close("all")
        u, fails, _ = selfcheck.check_unit(d); fails = [f for f in fails if not f.startswith("missing figure")]
        expect(not fails, f"{where}: {fails}")
        expect(len(u["questions"]) >= (2 if t == "flow_feedback" else 3) and len({q["stem"] for q in u["questions"]}) == len(u["questions"]), f"{where}: too few or repeated questions")
        stimulus = " ".join([u["text"], u["more"], json.dumps(u["tables"], ensure_ascii=False), json.dumps(u["data"], ensure_ascii=False)])
        for i, q in enumerate(u["questions"], 1):
            letters[q["answer"]] += 1
            strange = set(re.findall(r"(?:pure (?:solid )?|% |substance |strain |agonist |pigment |compound )([A-Z])\b", q["stem"] + " ".join(q["options"]))) - set(re.findall(r"\b([A-Z])\b", stimulus))
            expect(not strange, f"{where} Q{i}: {strange} is not in the stimulus")
        for i, value in (found := s3_exam_keys.answers(u)):
            checked.add((t, re.sub(r"[\d.]+", "#", u["questions"][i - 1]["stem"])[:40]))
        compare(selfcheck, u, found, where)
        for i, text, marked, true in s3_exam_keys.statements(u):
            judged[text[:25]] += 1; expect(marked == true, f"{where} Q{i}: \"{text}\" is {true} but the key says {marked}")
    expect(len(judged) >= 7, f"only {len(judged)} kinds of statement were judged")
    n = sum(letters.values())
    expect(all(0.2 < letters[x] / n < 0.3 for x in "ABCD"), f"exam answers lean to one letter: {dict(letters)}")
    expect(len(checked) >= 45, f"only {len(checked)} kinds of exam question have an independent key")


# Faults that blind solvers found: words that a unit needs, because without them a second option could be defended ("": the words must be absent)
WORDING = {"free_body": "released from rest", "x_linked": "No new mutations occur", "incomplete_penetrance": "no new mutations occur", "imprinting": "from either parent", "decay_points": "a fixed level", "two_panel": "with an artificial fluid", "graph_options": "g = 9.8",
           "lineweaver_burk": r"marks 1/\[S\] = 0", "dual_axis": "Sunset is at", "pedigree": "assume the pattern of inheritance that best explains .*however unlikely", "independent_assortment": "very many offspring", "positive_feedback": "the route with fewer arrows"}
VAGUE = {"dual_axis": "being lost from the water|before sunrise", "titration": "calculated for the acid in the flask", "pressure_temperature": "to a very high pressure. It|if the pressure is high enough|without any boiling at all", "restriction_map": r"^The longest piece from the circle", "lethal_allele": "that the homozygous animals died|^Among the young that (hatch|are born),", "x_linked": "of this couple", "loglog_allometry": "body uses during", "ray_optics": "not to scale", "graph_options": "against time is$", "two_panel": "^In a whole animal", "bar_errors": "^The high dose lowered", "food_web": "is planted every week",
         "sex_influenced": "has only horn|unknown sex will", "complete_dominance": "^The probability that the first", "flow_feedback": "To decide between them, it", "pedigree": "Figure 1 alone|^Someone who joins", "lineweaver_burk": "1/v axis", "decay_points": "best fits the measurements"}


def figures(make_unit, selfcheck, versions, tmp):
    """The figures themselves: labels in the right place, whole curves in view, and values that can be read closely enough to choose one option."""
    keep, drawn, read = make_unit.s3_exam.choose, [], set(); make_unit.s3_exam.choose = lambda rng, pool, easy, keep_order=False: pool  # every question, not four of them
    try:
        with undrawn(make_unit, drawn):
            for (t, variant), seed in itertools.product(versions, range(FIRST * 100, FIRST * 100 + 12)):
                drawn.clear(); where = f"figure {t} {variant or ''} seed {seed}"
                u = json.loads(json.dumps(dataclasses.asdict(make_unit.make(t, seed, os.path.join(tmp, "figures"), variant=variant)), default=float)); d = u["data"]; axes = drawn[0].axes if drawn else []
                doubtful, seen = s3_reading.doubtful(u, axes, selfcheck.number); read |= {(t, s) for s in seen}
                for i, value, error, options in doubtful:
                    expect(False, f"{where} Q{i}: {value:.3g} ± {error:.2g} can't be told apart from another option {options}")
                words = [u["text"], " ".join([u["more"], *u["formulas"]]), *(q["stem"] for q in u["questions"]), *(line for q in u["questions"] for line in re.split(r"\n[IV]+\. ", q["stem"])[1:]), *(o for q in u["questions"] for o in q["options"])]
                for name in (t, variant):
                    expect(re.search(WORDING.get(name, ""), " ".join(words[:2])), f"{where}: the text must say '{WORDING.get(name)}'")
                    vague = [w.strip() for w in words if name in VAGUE and re.search(VAGUE[name], w.strip())]; expect(not vague, f"{where}: vague wording {vague}")
                if t == "free_body":
                    label = next(x for x in axes[0].texts if x.get_text().startswith("θ")); (x0, y0), (x1, y1) = axes[0].transData.inverted().transform(label.get_window_extent(drawn[0].canvas.get_renderer()))
                    expect(x1 < 6 * math.cos(math.radians(d["th"])) / 2 and y0 > 0, f"{where}: θ is not at the foot of the ramp")
                    size = {x.get_text(): math.dist(a.xy, a.xyann) for a, x in zip([a for a in axes[0].texts if getattr(a, "arrow_patch", None)], [x for x in axes[0].texts if x.get_text() in ("mg", "N", "F")])}
                    expect(abs(size["F"] / size["mg"] - d["mu"] * math.cos(math.radians(d["th"]))) < 0.01, f"{where}: arrows not to scale {size}")
                    crate = axes[0].patches[0]; box = next(x for x in axes[0].texts if x.get_text() == "F").get_window_extent(drawn[0].canvas.get_renderer())
                    expect(not crate.get_path().transformed(crate.get_transform()).intersects_bbox(box, filled=False), f"{where}: the crate runs through the label F")
                if t == "dose_response":
                    expect(all(line.get_ydata()[-1] > 0.98 * top for line, top in zip(axes[0].lines, (100, 100 * d["effB"], 95))), f"{where}: a curve is still rising at the edge")
                    expect(50 in axes[0].get_yticks() and 100 * d["effB"] not in axes[0].get_yticks(), f"{where}: an EC₅₀ needs a mark at 50 %, and no curve may lie on a gridline")
                if t == "ray_optics":
                    expect(axes[0].patches[0].height / 2 < min(map(abs, axes[0].get_ylim())), f"{where}: the lens is cut off")
                if t == "graph_options":
                    expect(all(f.axes[0].get_xlim()[0] == 0 for f in drawn), f"{where}: the curves don't start on the axis")
                if t == "titration":
                    expect(max(abs(a - b) for a, b in zip(d["pH"], d["pH"][1:])) < 2, f"{where}: corners in the curve")
                if t == "bar_errors":
                    expect(min(sum(p.get_facecolor()[:3]) for p in axes[0].patches) > 1, f"{where}: error bars vanish on dark bars")
                if t == "dual_axis":
                    a, b = ([(m - ax.get_ylim()[0]) / (ax.get_ylim()[1] - ax.get_ylim()[0]) for m in ax.get_yticks()] for ax in axes); expect(all(min(abs(x - y) for y in a) < 1e-6 for x in b), f"{where}: the gridlines miss the marks of the right axis")
                if variant == "hormone_axis":
                    expect(not any(p.get_linestyle() in ("--", "dashed") for p in axes[0].patches), f"{where}: a dashed box looks like inhibition")
    finally:
        make_unit.s3_exam.choose = keep
    expect(len(read) >= 25, f"only {len(read)} kinds of question were checked for reading errors")
    from gamsat_style import check_figure, new_fig
    fig, ax = new_fig(); ax.plot([0, 1], [0, 1], label="a"); ax.set_xlabel("x (m)"); ax.set_ylabel("y (m)"); ax.legend(loc="center"); fig.canvas.draw()
    expect("legend covers data" in check_figure(fig), "a legend on top of a line must be reported")


def section3(tmp):
    make_unit, selfcheck = load("gamsat-s3-graphs", "make_unit", "selfcheck")
    versions = [(t, v) for t in make_unit.WEIGHTS for v in make_unit.VARIANTS.get(t, [None])]
    for (t, variant), style, seed in itertools.product(versions, ("cbt", "print"), range(FIRST, FIRST + SEEDS)):
        where, d = f"{t} {variant or ''} {style} seed {seed}", os.path.join(tmp, f"{variant or t}_{style}_{seed}")
        make_unit.make(t, seed, d, style, variant=variant)
        u, fails, _ = selfcheck.check_unit(d)
        expect(not fails, f"{where}: {fails}")
        for i, q in enumerate(u["questions"], 1):
            if q["key_value"] is not None:
                values = sorted(map(selfcheck.number, q["options"]))
                gap = 0.001 if t == "rule_system" else 0.04  # exact counts from stated rules; elsewhere values are read off a figure
                expect(all(b - a >= gap * max(abs(a), abs(b)) for a, b in zip(values, values[1:])), f"{where} Q{i}: options too close {q['options']}")
    with undrawn(make_unit):
        fair_letters(make_unit, tmp)
        exam_level(make_unit, selfcheck, versions, tmp)
        own_questions(make_unit, selfcheck, versions, tmp)
    figures(make_unit, selfcheck, versions, tmp)
    out, shown = os.path.join(tmp, "whole"), os.path.join(tmp, "shown"); run = lambda *a: subprocess.run([sys.executable, make_unit.__file__, *a], capture_output=True, text=True, encoding="utf-8")
    done = run("--type", "graph_options", "--seed", str(FIRST), "--out", out, "--show", shown)
    expect(sorted(os.listdir(shown)) == ["option_A.png", "option_B.png", "option_C.png", "option_D.png", "unit.md"], f"--show copied {os.listdir(shown)}")
    expect("PASS" in done.stdout and "**A**" in done.stdout and "Working" not in done.stdout, f"make_unit.py printed {done.stdout[:300]} {done.stderr[:300]}")
    several = run("--type", "table_kinetics", "circuit", "--out", out + "2", "--show", shown + "2")
    expect(sorted(d.split("_", 1)[1] for d in os.listdir(shown + "2")) == ["circuit", "table_kinetics"], f"two types: {several.stdout[:300]} {several.stderr[:300]}")
    expect("must not be" in run("--type", "circuit", "--out", os.path.join(shown, "in"), "--show", shown).stderr, "answers inside --show must be refused")


def section1(tmp):
    make_unit, selfcheck, cartoon_ = load("gamsat-s1-visuals", "make_unit", "selfcheck", "cartoon")
    from PIL import Image; import numpy as np
    for path in sorted(glob.glob(os.path.join(ROOT, "tests", "s1_specs", "*.json"))):
        with open(path, encoding="utf-8") as f:
            spec = json.load(f)
        d = os.path.join(tmp, os.path.basename(path)[:-5])
        make_unit.build(spec, d)
        expect(not selfcheck.check(d)[1], f"{path}: {selfcheck.check(d)[1]}")
        with open(os.path.join(d, "unit.json"), encoding="utf-8") as f:
            built = json.load(f)["questions"]
        expect([key(q) for q in built] == [key(q) for q in spec["questions"]], f"{path}: mixing changed a key")
        with open(os.path.join(d, "answers.md"), encoding="utf-8") as f:
            expect(re.findall(r"^\*\*\d+\. ([A-D])\*\*", f.read(), re.M) == [q["answer"] for q in built], f"{path}: answers.md letters")
    def length_faults(*keys):
        """Self-check messages about length for a unit whose keys have these lengths, against wrong options of 30 characters."""
        one = lambda i, n: {**spec["questions"][0], "stem": f"s{i}", "options": ["k" * n, "x" * 30, "y" * 30, "z" * 30], "answer": "A"}
        make_unit.build({**spec, "questions": [one(i, n) for i, n in enumerate(keys)]}, os.path.join(tmp, "lengths"))
        return [f for f in selfcheck.check(os.path.join(tmp, "lengths"))[1] if "longest" in f or "length" in f]
    expect([len(length_faults(*k)) for k in ((30, 30), (32, 30), (32,), (40, 30), (32, 32))] == [0, 0, 0, 1, 1], "Section 1 length checks")
    letters = collections.Counter(make_unit.mixed({"stem": f"s{i}", "options": [f"o{i}", "p", "q", "r"], "answer": "A"})["answer"] for i in range(2000))
    expect(all(440 < letters[x] < 560 for x in "ABCD"), f"Section 1 answers lean to one letter: {dict(letters)}")
    for options, moves in ((["I only", "II only", "I and II only", "III only"], False), (["5 %", "12 %", "20 %", "31 %"], False), (["Quadrant I", "Quadrant II", "Quadrant III", "Quadrant IV"], False),
                           (["I am sorry.", "I refuse.", "I agree.", "I doubt it."], True)):
        orders = {tuple(make_unit.mixed({"stem": f"s{i}", "options": options, "answer": "B"})["options"]) for i in range(9)}
        expect((orders != {tuple(options)}) == moves, f"order of {options}")
    questions, ratings = spec["questions"], spec["chart"]["series"]
    column = {c: {city: v[i] for city, v in ratings.items()} for i, c in enumerate(spec["chart"]["categories"])}
    expect(key(questions[0]).rstrip(".") == max(ratings, key=lambda c: column["affordability"][c] + column["green space"][c]), "radar Q1 key")
    expect(max(column["culture"], key=column["culture"].get) == min(column["affordability"], key=column["affordability"].get) == "Ardley", "radar Q2 key")
    references = os.path.join(ROOT, "skills", "gamsat-s1-visuals", "references"); d = os.path.join(tmp, "example")
    with open(os.path.join(references, "scene-spec.md"), encoding="utf-8") as f:
        cartoon_example = json.loads(re.search(r"```json\n(.*?)```", f.read(), re.S)[1])
    with open(os.path.join(references, "examples", "passage.json"), encoding="utf-8") as f:
        example = json.load(f)
    for spec in (cartoon_example, example):  # the worked examples are exam level
        issues = make_unit.build(spec, d); u, fails = selfcheck.check(d)
        expect(not issues and not fails and "level" not in spec, f"example {spec['theme']}: {issues} {fails}")
        for old, new in zip(spec["questions"], u["questions"]):
            expect([old["options"]["ABCD".index(old[k])] for k in ("answer", "rival")] == [new["options"]["ABCD".index(new[k])] for k in ("answer", "rival")], f"example {spec['theme']}: mixing moved the key or the rival")
    q = example["questions"][1]; wrong = [L for L in "ABCD" if L not in (q["answer"], q["rival"])]
    def faults(options=None, spec=example, **change):
        """Self-check messages after changing question 2 of the example."""
        o = [(options or {}).get(L, text) for L, text in zip("ABCD", q["options"])]
        make_unit.build({**spec, "questions": [spec["questions"][0], {**q, "options": o, **change}, *spec["questions"][2:]]}, d)
        return " ".join(selfcheck.check(d)[1])
    easy = {k: v for k, v in q.items() if k not in ("rival", "for_rival", "flip")}
    expect(not faults(), "the changed question must start without faults")
    for message, found in {"words: use at least": faults(spec={**example, "passage": example["passage"][:600]}), "extreme word": faults({wrong[0]: "believe that everyone is wrong.", wrong[1]: "prove that nobody ever listens."}),
                           "in a row": faults({q["answer"]: "shut our shops by it and leave."}), "for_rival is not in the stimulus": faults(for_rival="the price of the third"), "for_key is not in the stimulus": faults(for_key="seen: a clock"),
                           "defeats the rival": faults(edge="The text contradicts the second."), "about the same length": faults({q["answer"]: "forget."}),
                           "none over 12": faults({wrong[0]: "are the sort of people who would sooner be thanked than be of any use."})}.items():
        expect(message in found, f"expected '{message}', got {found}")
    make_unit.build({**example, "questions": [easy, *example["questions"][1:]]}, d); expect(not selfcheck.check(d)[1], f"one easy question in five is allowed: {selfcheck.check(d)[1]}")
    make_unit.build({**example, "questions": [easy, *example["questions"][1:4]]}, d); expect("without a rival" in " ".join(selfcheck.check(d)[1]), "an easy question in a unit of four must be reported")
    ask = lambda **change: {**example, "questions": [{**q, **change}]}
    for message, spec in {'missing "for_rival"': ask(for_rival=""), 'missing "edge"': ask(edge=""), "two different letters": ask(rival=q["answer"]), "not their letters": ask(edge="Option B is too strong."), "unknown key 'why_wrong'": ask(why_wrong={}),
                          "list of 4 texts": ask(options="ABCD"), "wrong shape": {**example, "questions": ["What?"]}, "format TX with a passage": {**example, "passage": ""}, "format must be": {**example, "format": "PROSE"}}.items():
        expect(any(message in p for p in make_unit.problems(spec)), f"expected '{message}', got {make_unit.problems(spec)}")
    library, held = make_unit.library(), set(os.listdir(make_unit.LIBRARY)) - {"index.json"}
    expect(12 <= len(library) <= 20 and held == {e["file"] for e in library.values()}, f"library files and index differ: {held ^ {e['file'] for e in library.values()}}")
    with open(os.path.join(ROOT, "skills", "gamsat-s1-visuals", "references", "public-domain-sources.md"), encoding="utf-8") as f:
        expect(re.findall(r"^\| `([\w-]+)`", f.read(), re.M) == list(library), "the library table must list every id")
    for name, e in library.items():
        empty = [k for k in ("file", "artist", "died", "died_source", "title", "publication", "date", "source_url", "rights", "credit", "themes") if not e.get(k)]
        expect(not empty and {"caption", "context"} <= set(e) and 4 <= len(e["details"]) <= 8, f"library {name}: incomplete {empty}")
        expect(not {"questions", "answer"} & set(e), f"library {name}: no questions or keys in the index")
        expect(int(e["date"][-4:]) < 1929 and e["died"] < datetime.date.today().year - 70, f"library {name}: rights rule")
        with Image.open(os.path.join(make_unit.LIBRARY, e["file"])) as im:
            expect(im.mode == "L" and im.format == "JPEG" and 500 <= max(im.size) <= 1000, f"library {name}: {im.mode} {im.format} {im.size}")
        d = os.path.join(tmp, "library_" + name)
        make_unit.build({"format": "IM", "level": "basic", "questions": questions, "image": {"library": name}}, d)
        with open(os.path.join(d, "unit.md"), encoding="utf-8") as f:
            text = f.read()
        expect(not selfcheck.check(d)[1] and all(line in text for line in [e["credit"], e["context"], *e["caption"].splitlines()]), f"library {name}: unit incomplete {selfcheck.check(d)[1]}")
    own = {"path": os.path.join(make_unit.LIBRARY, e["file"]), "credit": "Own picture"}
    make_unit.build({"format": "IM", "level": "basic", "questions": questions, "image": own}, os.path.join(tmp, "own"))
    person = {"kind": "person", "x": 5}
    cartoon = lambda elements, *bubbles: {"format": "K1", "level": "basic", "questions": questions, "cartoons": [{"panels": [{"elements": elements, "bubbles": list(bubbles)}]}]}
    chart = lambda kind, n, **kw: {"format": "SG", "level": "basic", "questions": questions, "chart": {
        "kind": kind, "caption": "Figure 1 Hours of unpaid care per week by industry and sex, 2019", "categories": ["Agriculture and fishing", "Health care", "Retail"],
        "series": {f"group {i}": [i + 1, i + 3, i + 2] for i in range(n)}, **kw}}
    good = {"four bars": chart("bar", 4, ylabel="hours"), "four dots": chart("dotplot", 4, xlabel="hours"), "radar": chart("radar", 4),
            "dollars": cartoon([{"kind": "sign", "x": 2, "text": "$5 OR $10"}, person], {"speaker": 0, "text": "It was $4!", "pos": [9.9, 7.4]}),
            "objects": cartoon([{"kind": k, "x": 5} for k in cartoon_.OBJECTS if k != "arrow"] + [{"kind": "arrow", "x": 5, "y": 5, "dx": 1, "dy": 1}])}
    for name, spec in good.items():
        issues = make_unit.build(spec, os.path.join(tmp, name))
        expect(name == "objects" or not issues, f"{name}: {issues}")
    # Drawn parts: every value works, a person stays the same between panels, two people differ, and reruns are identical
    choices = cartoon_.CHOICES["person"]
    for name, values in {**choices, "setting": cartoon_.SETTINGS, "look": range(12)}.items():
        for value in values:
            element = {**person, name: [value] if name == "wear" else value} if name != "setting" else person
            spec = cartoon([element]); spec["cartoons"][0]["panels"][0]["setting"] = value if name == "setting" else "none"
            issues = make_unit.build(spec, os.path.join(tmp, "parts"))
            expect(not issues, f"{name} {value}: {issues}")
    def drawn(*panels):
        make_unit.build({**cartoon([]), "cartoons": [{"panels": [{"elements": p} for p in panels]}]}, os.path.join(tmp, "drawn"))
        with Image.open(os.path.join(tmp, "drawn", "cartoon1.png")) as im:
            return np.array(im)[cartoon_.DPI // 2:-cartoon_.DPI // 5]
    window = {"kind": "window", "x": 8.5}
    strip = drawn([person], [window, person])
    halves = lambda im: (im[:, int(0.75 * cartoon_.DPI):int(2.65 * cartoon_.DPI)], im[:, int(4.5 * cartoon_.DPI):int(4.5 * cartoon_.DPI) + int(2.65 * cartoon_.DPI) - int(0.75 * cartoon_.DPI)])  # panels are 3.6 in wide with a 0.15 in gap
    left, right = halves(strip)
    expect((left < 128).any() and (left == right).all(), "the same person must look the same in every panel")
    pair = drawn([{**person, "look": 0}], [{**person, "look": 1}])
    expect(np.not_equal(*halves(pair)).mean() > 0.02, "different looks must differ")
    expect((drawn([person], [window, person]) == strip).all(), "the same spec must give the same picture")
    flagged = {"outside the picture": cartoon([{**person, "x": 0.1}]), "hides someone's eyes": cartoon([person, {"kind": "newspaper", "x": 5.2, "y": 3.6, "text": "NEWS"}]), "covers a face": cartoon([person, {"kind": "sign", "x": 5, "y": 4.4, "text": "HELLO"}]),
               "bubbles overlap": cartoon([{"kind": "person", "x": 4}, {"kind": "person", "x": 5.5}], {"speaker": 0, "text": "one two three four"}, {"speaker": 1, "text": "five six seven eight"}),
               "no room for a tail": cartoon([{**person, "s": 1.25}], {"speaker": 0, "text": "one two three four five six seven", "pos": [5, 6.5]}),
               "too long": cartoon([{"kind": "door", "x": 5, "text": "INTERNATIONALISATION"}])}
    for message, spec in flagged.items():
        issues = make_unit.build(spec, os.path.join(tmp, "flagged"))
        expect(any(message in i for i in issues), f"expected '{message}', got {issues}")
    issues = make_unit.build({**cartoon([person]), "cartoons": [{"caption": "We wanted shoppers to remember what used to be here", "panels": [{"elements": [person]}]}]}, os.path.join(tmp, "caption"))
    expect(not issues, f"caption: {issues}")
    panel = lambda **kw: {**cartoon([person]), "cartoons": [{"panels": [{"elements": [person], **kw}]}]}
    broken = {"plain numbers, not '3'": chart("bar", 1, ylabel="h", series={"men": ["3", 5, 2]}), "x must be a number from 0 to 10": cartoon([{**person, "x": 14}]), "y must be a number": cartoon([{"kind": "sign", "x": 2, "y": "high"}]), "unknown key 'eliments'": panel(eliments=[]),
              "unknown key 'capton'": {**cartoon([person]), "cartoons": [{"capton": "Hi", "panels": [{"elements": [person]}]}]}, "wrong shape": panel(elements="person"), "row 1 needs 2 cells": {"format": "ST", "level": "basic", "questions": questions, "table": {"caption": "T", "header": ["a", "b"], "rows": [["1"]]}}, "unknown mood 'smugg'": cartoon([{**person, "mood": "smugg"}]), "unknown wear": cartoon([{**person, "wear": ["cape"]}]), "unknown library id": {"format": "IM", "level": "basic", "questions": questions, "image": {"library": "mona-lisa"}}, "clock time": cartoon([{"kind": "clock", "x": 2, "time": "noon"}]),
              "unknown setting": {**cartoon([person]), "cartoons": [{"panels": [{"setting": "moon", "elements": [person]}]}]}, "unknown kind": cartoon([{"kind": "dragon", "x": 1}]), "speaker": cartoon([person], {"speaker": 2, "text": "hi"}),
              "arrow needs dy": cartoon([{"kind": "arrow", "x": 1, "y": 2, "dx": 1}]), "no parameter": cartoon([{"kind": "desk", "x": 1, "colour": "red"}]), "axes must be": {**chart("quadrant", 1), "chart": {"kind": "quadrant", "caption": "F", "axes": ["a", "b", "c"]}}, "at most 4": chart("bar", 5, ylabel="h"), "missing": {"format": "K1"}}
    expect(make_unit.table_md({"caption": "T", "header": ["a*"], "rows": [["1"]], "note": "* n"}).endswith("\n*\\* n*"), "a footnote that begins with * must stay in italics")
    env = {k: v for k, v in os.environ.items() if k != "PYTHONUTF8"} | {"PYTHONIOENCODING": "cp1252"}
    shown = os.path.join(tmp, "s1_shown")
    def command(spec):
        with open(os.path.join(tmp, "spec.json"), "w", encoding="utf-8") as f:
            json.dump(spec, f)
        return subprocess.run([sys.executable, make_unit.__file__, f.name, "--out", os.path.join(tmp, "s1_work"), "--show", shown], capture_output=True, env=env)
    run = command(flagged["covers a face"])
    expect(run.returncode and "✗".encode() in run.stderr and not os.path.exists(shown), f"a unit with faults must be reported and not shown: {run}")
    run = command(cartoon_example)
    expect(not run.returncode and sorted(os.listdir(shown)) == ["cartoon1.png", "unit.md"] and b"**1.**" in run.stdout and b"edge" not in run.stdout and b"tips" not in run.stdout, f"--show: {run} {os.listdir(shown)}")
    for message, spec in broken.items():
        try:
            make_unit.build(spec, os.path.join(tmp, "broken"))
            expect(False, f"broken spec accepted: {message}")
        except SystemExit as e:
            expect(message in str(e), f"expected '{message}', got {e}")


def agents():
    """The subagents of this project and the text that travels with each skill must say the same."""
    read = lambda *path: open(os.path.join(ROOT, *path), encoding="utf-8").read()
    texts = [read("skills", s, "references", "independent-check.md") for s in ("gamsat-s1-visuals", "gamsat-s3-graphs")]
    expect(texts[0] == texts[1], "the two copies of independent-check.md differ")
    for name in ("blind-solver", "item-critic"):
        _, head, body = read(".claude", "agents", name + ".md").split("---\n", 2)
        expect(f"name: {name}\n" in head and head.endswith("tools: Read\n") and body.strip() in texts[0], f"{name}: only Read, and the same text as in independent-check.md")
    expect(all("references/independent-check.md" in read("skills", s, "SKILL.md") for s in ("gamsat-s1-visuals", "gamsat-s3-graphs")), "SKILL.md must name independent-check.md")


agents()
with tempfile.TemporaryDirectory() as tmp:
    section3(tmp)
    section1(tmp)
print("\n".join(failures) or f"all tests passed (seeds {FIRST}–{FIRST + SEEDS - 1})")
sys.exit(bool(failures))
