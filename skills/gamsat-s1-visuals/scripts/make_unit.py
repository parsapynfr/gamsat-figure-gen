"""Build a GAMSAT Section 1 visual unit from a JSON spec (see references/scene-spec.md).

    python make_unit.py spec.json --out work/u1 --show outputs/u1 [--first-q 1]

Writes the figure PNG(s), unit.md (context, passage, stimulus, questions — no answers), answers.md (key, runner-up and what
tips it, skill tags) and unit.json to --out, then runs selfcheck.py. If the unit passes, it prints the finished questions and
copies only unit.md and the figures to --show, so the answers stay hidden until the reveal.
"""
import argparse, inspect, json, os, random, re, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from selfcheck import ORDERED, check

FORMATS = {"K1": "single-panel cartoon", "KS": "multi-panel strip", "KP": "paired cartoons", "KT": "cartoon with passage",
           "SG": "social-science graph", "ST": "social-science table", "CD": "conceptual diagram", "AB": "abstract system", "IM": "public-domain image", "TX": "text"}
LIBRARY = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "library")
QUESTION_KEYS = ("stem", "options", "answer", "skill")
EXAM_KEYS, RIVAL_KEYS = ("for_key", "edge"), ("rival", "for_rival", "flip")
# what may be written in each part of a spec, so that a misspelled key is reported and not ignored
ALLOWED = {"spec": ("format", "theme", "context", "level", "passage", "cartoons", "chart", "table", "image", "questions"), "question": (*QUESTION_KEYS, *EXAM_KEYS, *RIVAL_KEYS),
           "cartoon": ("panels", "caption", "label", "border"), "panel": ("setting", "elements", "bubbles", "signature", "floor"), "bubble": ("speaker", "text", "pos"),
           "chart": ("kind", "caption", "categories", "series", "ylabel", "xlabel", "axes"), "table": ("caption", "header", "rows", "note"), "image": ("library", "path", "credit", "caption", "context")}
NUMBERS = {"x": (0, 10), "y": (0, 7.5), "y0": (0, 7.5), **dict.fromkeys(("s", "w", "h", "r", "n", "dx", "dy", "tilt"), (-10, 10))}  # panel units
# an explanation that names an option by letter, which would be wrong once the options are mixed
LETTER = re.compile(r"\b(?i:options?|answers?|choices?|distractors?|unlike|than|both|and|or) \(?[A-D]\b|\([A-D]\)|(?:^|[.;:] )[B-D] ", re.M)
CHART_KEYS = {"bar": ("caption", "categories", "series", "ylabel"), "dotplot": ("caption", "categories", "series", "xlabel"),
              "radar": ("caption", "categories", "series"), "quadrant": ("caption", "axes")}


def library():
    """The bundled public-domain cartoons by id."""
    with open(os.path.join(LIBRARY, "index.json"), encoding="utf-8") as f:
        return {e["id"]: e for e in json.load(f)}


def _missing(where, d, keys):
    return [f"{where}: missing \"{k}\"" for k in keys if not d.get(k)]


def _unknown(where, part, d):
    return [f"{where}: unknown key {k!r} (use {', '.join(ALLOWED[part])})" for k in d if k not in ALLOWED[part]]


def _number(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def problems(spec):
    """Everything in the spec that would stop it rendering, so it can be fixed in one pass."""
    try:
        return _problems(spec)
    except (AttributeError, IndexError, KeyError, TypeError, ValueError) as e:
        return [f"spec: something has the wrong shape, such as text where a list belongs ({e}); compare it with references/scene-spec.md"]


def _problems(spec):
    out = _missing("spec", spec, ["format", "questions"]) + _unknown("spec", "spec", spec)
    if spec.get("format") and spec["format"] not in FORMATS:
        out.append(f"spec: format must be one of {', '.join(FORMATS)}")
    if not any(spec.get(k) for k in ("cartoons", "chart", "table", "image")) and not (spec.get("format") == "TX" and spec.get("passage")):
        out.append("spec: needs cartoons, chart, table or image, or format TX with a passage")
    exam = spec.get("level", "exam") == "exam"
    if spec.get("level", "exam") not in ("exam", "basic"):
        out.append("spec: level must be exam or basic")
    for i, q in enumerate(spec.get("questions", []), 1):
        where = f"question {i}"
        out += _missing(where, q, QUESTION_KEYS + (EXAM_KEYS if exam else ()) + (RIVAL_KEYS if exam and any(q.get(k) for k in RIVAL_KEYS) else ())) + _unknown(where, "question", q)
        if q.get("options") and (not isinstance(q["options"], list) or len(q["options"]) != 4 or not all(isinstance(o, str) for o in q["options"])):
            out.append(f"{where}: options must be a list of 4 texts")
        if q.get("answer") and q["answer"] not in list("ABCD") or q.get("rival") and q["rival"] not in set("ABCD") - {q.get("answer")}:
            out.append(f"{where}: answer and rival must be two different letters A-D")
        if any(LETTER.search(q.get(k, "")) for k in ("edge", "flip")):
            out.append(f"{where}: name options by their words, not their letters, in edge and flip (the options get mixed)")
    if spec.get("cartoons"):
        from cartoon import CHOICES, OBJECTS, SETTINGS, person
    for i, c in enumerate(spec.get("cartoons", []), 1):
        for j, panel in enumerate(c.get("panels", []), 1):
            where, people = f"cartoon {i} panel {j}", 0
            out += _unknown(where, "panel", panel)
            if panel.get("setting", "none") not in SETTINGS:
                out.append(f"{where}: unknown setting {panel['setting']!r} (use {', '.join(SETTINGS)})")
            for el in panel.get("elements", []):
                kind = el.get("kind")
                draw = person if kind == "person" else OBJECTS.get(kind)
                people += kind == "person"
                if not draw:
                    out.append(f"{where}: unknown kind {kind!r} (use person, {', '.join(OBJECTS)})")
                    continue
                params = dict(list(inspect.signature(draw).parameters.items())[1:])
                allowed = list(params)
                out += [f"{where}: {kind} has no parameter {k!r} (use {', '.join(allowed)})" for k in el if k not in ("kind", *allowed)]
                out += [f"{where}: {kind} needs {k}" for k, p in params.items() if p.default is p.empty and k not in el]
                for k, allowed in CHOICES.get(kind, {}).items():
                    values = el.get(k) or []
                    out += [f"{where}: unknown {k} {v!r} for {kind} (use {', '.join(allowed)})" for v in (values if isinstance(values, (list, tuple)) else [values]) if v not in allowed]
                for k, (low, high) in NUMBERS.items():
                    if k in el and (not _number(el[k]) or not low <= el[k] <= high):
                        out.append(f"{where}: {kind} {k} must be a number from {low} to {high}, not {el[k]!r}")
                if type(el.get("look", 0)) is not int:
                    out.append(f"{where}: look must be a whole number, not {el['look']!r}")
                if kind == "clock" and not re.fullmatch(r"\d{1,2}:[0-5]\d", str(el.get("time", "10:10"))):
                    out.append(f"{where}: clock time must look like \"17:45\", not {el['time']!r}")
            for b in panel.get("bubbles", []):
                out += _missing(f"{where} bubble", b, ["text"]) + _unknown(f"{where} bubble", "bubble", b)
                if b.get("speaker") not in range(people):
                    out.append(f"{where} bubble: speaker {b.get('speaker')!r} is not one of the {people} person element(s), counted from 0")
        out += _missing(f"cartoon {i}", c, ["panels"]) + _unknown(f"cartoon {i}", "cartoon", c)
    chart = spec.get("chart")
    if chart:
        out += _unknown("chart", "chart", chart)
        if chart.get("kind") not in CHART_KEYS:
            out.append(f"chart: kind must be one of {', '.join(CHART_KEYS)}")
        else:
            out += _missing("chart", chart, CHART_KEYS[chart["kind"]])
            if chart["kind"] == "quadrant" and len(chart.get("axes", [])) != 4:
                out.append("chart: axes must be [left, right, bottom, top]")
            if len(chart.get("series", {})) > 4:
                out.append("chart: at most 4 series")
            out += [f"chart: series {n!r} needs one value per category" for n, v in chart.get("series", {}).items() if len(v) != len(chart.get("categories", []))]
            out += [f"chart: series {n!r} must hold plain numbers, not {x!r}" for n, v in chart.get("series", {}).items() for x in v if not _number(x)]
    if spec.get("table"):
        out += _missing("table", spec["table"], ["caption", "header", "rows"]) + _unknown("table", "table", spec["table"])
        out += [f"table: row {r} needs {len(spec['table']['header'])} cells" for r, row in enumerate(spec["table"].get("rows", []), 1) if spec["table"].get("header") and len(row) != len(spec["table"]["header"])]
    image = spec.get("image")
    out += _unknown("image", "image", image or {})
    if image and "library" in image:
        if image["library"] not in library():
            out.append(f"image: unknown library id {image['library']!r} (use {', '.join(library())})")
    elif image:
        out += _missing("image", image, ["path", "credit"])
    return out


def table_md(t):
    line = lambda cells: "| " + " | ".join(str(c).replace("|", "\\|") for c in cells) + " |"
    out = [f"**{t['caption']}**", "", line(t["header"]), "|" + "---|" * len(t["header"]), *map(line, t["rows"])]
    note = t.get("note", "").replace("*", "\\*")  # a footnote that begins with its own * is still in italics
    return "\n".join(out + (["", f"*{note}*"] if note else []))


def _write(out, name, text):
    with open(os.path.join(out, name), "w", encoding="utf-8") as f:
        f.write(text)


def mixed(q):
    """The question with its options in random order, so that no letter is likelier to be right. The order depends only on
    the wording, so a rerun gives the same letters."""
    if all(ORDERED.match(o) for o in q["options"]):
        return q
    order = random.Random("|".join([q["stem"], *q["options"]])).sample("ABCD", 4)
    new = dict(zip(order, "ABCD"))
    return {**q, "options": [q["options"]["ABCD".index(old)] for old in order], **{k: new[q[k]] for k in ("answer", "rival") if q.get(k)}}


def build(spec, out, first_q=1):
    faults = problems(spec)
    if faults:
        sys.exit("spec problems:\n  " + "\n  ".join(faults))
    os.makedirs(out, exist_ok=True)
    spec = {**spec, "questions": [mixed(q) for q in spec["questions"]]}
    if "library" in (spec.get("image") or {}):
        entry = library()[spec["image"]["library"]]
        image = {"path": os.path.join(LIBRARY, entry["file"]), "credit": entry["credit"], "caption": entry["caption"]}
        spec = {"context": entry["context"], **spec, "image": {**image, **spec["image"]}}
    issues, figures = [], []
    if spec.get("cartoons"):
        from cartoon import render
    for i, c in enumerate(spec.get("cartoons", []), 1):
        name = f"cartoon{i}.png"
        issues += render(c["panels"], os.path.join(out, name), c.get("caption"), border=c.get("border", True))
        figures += [(name, c.get("label", ""))]
    if spec.get("chart"):
        from charts import chart
        issues += chart(spec["chart"], os.path.join(out, "figure1.png"))
        figures += [("figure1.png", "")]
    if spec.get("image"):
        from PIL import Image
        with Image.open(spec["image"]["path"]) as im:
            im = im.convert("L")
            im.thumbnail((1600, 1600))
            im.save(os.path.join(out, "image1.png"))
        figures += [("image1.png", "")]
    questions = list(enumerate(spec["questions"], first_q))
    last = questions[-1][0]
    md = [f"### Questions {first_q} – {last}" if last > first_q else f"### Question {first_q}", ""]
    if spec.get("context"):
        md += [f"*{spec['context']}*", ""]
    if spec.get("passage"):
        md += [spec["passage"], ""]
    for name, text in figures:
        md += [f"![{text or 'stimulus'}]({name})", ""] + ([f"**{text}**", ""] if text else [])
    if spec.get("image"):
        md += [line + "  " for line in spec["image"].get("caption", "").splitlines()] + ["", f"*{spec['image']['credit']}*", ""]
    if spec.get("table"):
        md += [table_md(spec["table"]), ""]
    ans = [f"## Answers – {spec.get('theme', '')} ({FORMATS.get(spec['format'], spec['format'])})", ""]
    for n, q in questions:
        md += [f"**{n}.** {q['stem']}", "", *(f"**{L}** {o}  " for L, o in zip("ABCD", q["options"])), ""]
        ans += [f"**{n}. {q['answer']}** — *skill:* {q['skill']}" + (f" · *runner-up:* {q['rival']}" if q.get("rival") else ""), ""]
        ans += [f"- {name}: {q[k]}" for k, name in (("for_key", "for the key"), ("for_rival", "for the runner-up"), ("edge", "what tips it"), ("flip", "what would flip it")) if q.get(k)] + [""]
    _write(out, "unit.md", "\n".join(md))
    _write(out, "answers.md", "\n".join(ans))
    _write(out, "unit.json", json.dumps({**spec, "render_issues": issues, "figures": [n for n, _ in figures]}, ensure_ascii=False))
    return issues


def show(out, dest, figures):
    """Copy what the user may see. answers.md and unit.json hold the key, so they are never copied."""
    os.makedirs(dest, exist_ok=True)
    for name in ["unit.md", *figures]:
        shutil.copy2(os.path.join(out, name), dest)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("spec")
    ap.add_argument("--out", default="gamsat_s1_out")
    ap.add_argument("--show")
    ap.add_argument("--first-q", type=int, default=1)
    a = ap.parse_args()
    if a.show and os.path.abspath(a.out).startswith(os.path.join(os.path.abspath(a.show), "")) or a.show and os.path.abspath(a.out) == os.path.abspath(a.show):
        sys.exit("--out holds the answers, so it must not be --show or a folder inside it")
    with open(a.spec, encoding="utf-8") as f:
        try:
            spec = json.load(f)
        except json.JSONDecodeError as e:
            sys.exit(f"{a.spec} is not valid JSON: {e}")
    build(spec, a.out, a.first_q)
    u, fails = check(a.out)
    if fails:
        sys.exit("\n   ✗ ".join([f"{a.out} FAIL: nothing shown", *fails]))
    if a.show:
        show(a.out, a.show, u["figures"])
    with open(os.path.join(a.out, "unit.md"), encoding="utf-8") as f:
        md = f.read()
    print(f"{a.out} PASS\n\n{md[md.index('**' + str(a.first_q) + '.**'):]}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); sys.stderr.reconfigure(encoding="utf-8")
    main()
