"""Build a GAMSAT Section 1 visual unit from a JSON spec (see references/scene-spec.md).

    python make_unit.py spec.json --out out/u1 [--first-q 1]

Writes the figure PNG(s), unit.md (context, passage, stimulus, questions — no answers), answers.md (key, why the key
is right, why each distractor fails, skill tags) and unit.json. Then run selfcheck.py on the folder.
"""
import argparse, inspect, json, os, random, re, sys, textwrap
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import matplotlib
import numpy as np
from PIL import Image
from cartoon import CHOICES, OBJECTS, SETTINGS, new_figure, person, render, save

FORMATS = {"K1": "single-panel cartoon", "KS": "multi-panel strip", "KP": "paired cartoons", "KT": "cartoon with passage",
           "SG": "social-science graph", "ST": "social-science table", "CD": "conceptual diagram", "AB": "abstract system", "IM": "public-domain image"}
LIBRARY = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "library")
QUESTION_KEYS = ("stem", "options", "answer", "skill", "explanation", "why_wrong")
# options that keep the order they were written in: "I and IV only", "Quadrant II", "12 %"
ORDERED = re.compile(r"(?:(?:Cartoon|Quadrant|Panel) )?[IV]+(?:$|[.,]| only| and | or )|[£$€–-]?\d")
# an explanation that names an option by letter, which would be wrong once the options are mixed
LETTER = re.compile(r"\b(?i:options?|answers?|choices?|distractors?|unlike|than|both|and|or) \(?[A-D]\b|\([A-D]\)|(?:^|[.;:] )[B-D] ", re.M)
CHART_KEYS = {"bar": ("caption", "categories", "series", "ylabel"), "dotplot": ("caption", "categories", "series", "xlabel"),
              "radar": ("caption", "categories", "series"), "quadrant": ("caption", "axes")}
DASHES = ["-", (0, (6, 3)), (0, (1, 2)), (0, (6, 2, 1, 2))]
FILLS = [("black", None), ("white", None), ("#999999", "///"), ("#d9d9d9", "...")]
POINTS = [("o", "black"), ("o", "white"), ("s", "black"), ("s", "white")]


def library():
    """The bundled public-domain cartoons by id."""
    with open(os.path.join(LIBRARY, "index.json"), encoding="utf-8") as f:
        return {e["id"]: e for e in json.load(f)}


def _missing(where, d, keys):
    return [f"{where}: missing \"{k}\"" for k in keys if not d.get(k)]


def problems(spec):
    """Everything in the spec that would stop it rendering, so it can be fixed in one pass."""
    out = _missing("spec", spec, ["format", "questions"])
    if not any(spec.get(k) for k in ("cartoons", "chart", "table", "image")):
        out.append("spec: needs cartoons, chart, table or image")
    for i, q in enumerate(spec.get("questions", []), 1):
        faults = _missing(f"question {i}", q, QUESTION_KEYS)
        if not faults:
            if len(q["options"]) != 4 or q["answer"] not in list("ABCD") or set(q["why_wrong"]) != set("ABCD") - {q["answer"]}:
                faults.append(f"question {i}: needs 4 options, an answer A-D, and why_wrong for exactly the other three letters")
            if any(LETTER.search(t) for t in [q["explanation"], *q["why_wrong"].values()]):
                faults.append(f"question {i}: name options by their words, not their letters, in the explanations (the options get mixed)")
        out += faults
    for i, c in enumerate(spec.get("cartoons", []), 1):
        for j, panel in enumerate(c.get("panels", []), 1):
            where, people = f"cartoon {i} panel {j}", 0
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
                if type(el.get("look", 0)) is not int:
                    out.append(f"{where}: look must be a whole number, not {el['look']!r}")
                if kind == "clock" and not re.fullmatch(r"\d{1,2}:[0-5]\d", str(el.get("time", "10:10"))):
                    out.append(f"{where}: clock time must look like \"17:45\", not {el['time']!r}")
            for b in panel.get("bubbles", []):
                out += _missing(f"{where} bubble", b, ["text"])
                if b.get("speaker") not in range(people):
                    out.append(f"{where} bubble: speaker {b.get('speaker')!r} is not one of the {people} person element(s), counted from 0")
        out += _missing(f"cartoon {i}", c, ["panels"])
    chart = spec.get("chart")
    if chart:
        if chart.get("kind") not in CHART_KEYS:
            out.append(f"chart: kind must be one of {', '.join(CHART_KEYS)}")
        else:
            out += _missing("chart", chart, CHART_KEYS[chart["kind"]])
            if chart["kind"] == "quadrant" and len(chart.get("axes", [])) != 4:
                out.append("chart: axes must be [left, right, bottom, top]")
            if len(chart.get("series", {})) > 4:
                out.append("chart: at most 4 series")
            out += [f"chart: series {n!r} needs one value per category" for n, v in chart.get("series", {}).items() if len(v) != len(chart.get("categories", []))]
    if spec.get("table"):
        out += _missing("table", spec["table"], ["caption", "header", "rows"])
    image = spec.get("image")
    if image and "library" in image:
        if image["library"] not in library():
            out.append(f"image: unknown library id {image['library']!r} (use {', '.join(library())})")
    elif image:
        out += _missing("image", image, ["path", "credit"])
    return out


def _radar(spec):
    fig = new_figure(4.4, 3.6); ax = fig.add_subplot(polar=True)
    angles = np.linspace(0, 2 * np.pi, len(spec["categories"]), endpoint=False).tolist()
    for (name, values), dash in zip(spec["series"].items(), DASHES):
        ax.plot(angles + angles[:1], values + values[:1], color="black", lw=1.1, ls=dash, label=name)
    ax.set_xticks(angles, [textwrap.fill(c, 12, break_long_words=False) for c in spec["categories"]], fontsize=8); ax.tick_params(axis="x", pad=3)
    for text, angle in zip(ax.get_xticklabels(), angles):
        side = np.cos(angle)
        text.set(ha="left" if side > 0.1 else "right" if side < -0.1 else "center")
    ax.set_yticklabels([]); ax.grid(color="#bbbbbb", lw=0.5)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, -0.32), ncol=2, fontsize=8, frameon=False)
    return fig


def _quadrant(spec):
    fig = new_figure(3.8, 3.4); ax = fig.add_subplot(); ax.axis("off")
    for a, b in (((1, 0), (-1, 0)), ((0, 1), (0, -1))):
        ax.annotate("", a, b, arrowprops=dict(arrowstyle="<|-|>", lw=1))
    left, right, bottom, top = spec["axes"]
    wrap = lambda s: textwrap.fill(s, 14, break_long_words=False)
    ax.text(1.05, 0, wrap(right), ha="left", va="center", fontsize=8); ax.text(-1.05, 0, wrap(left), ha="right", va="center", fontsize=8)
    ax.text(0, 1.05, top, ha="center", va="bottom", fontsize=8); ax.text(0, -1.05, bottom, ha="center", va="top", fontsize=8)
    for name, x, y in (("I", -0.5, 0.5), ("II", 0.5, 0.5), ("III", -0.5, -0.5), ("IV", 0.5, -0.5)):
        ax.text(x, y, name, ha="center", va="center", fontsize=10)
    ax.set_xlim(-2.1, 2.1); ax.set_ylim(-1.25, 1.25)
    return fig


def _bar(spec):
    fig = new_figure(3.8, 2.8); ax = fig.add_subplot(); cats, series = spec["categories"], spec["series"]
    width = 0.8 / len(series); x = np.arange(len(cats))
    for i, ((name, values), (fill, hatch)) in enumerate(zip(series.items(), FILLS)):
        ax.bar(x + (i - (len(series) - 1) / 2) * width, values, width, color=fill, edgecolor="black", lw=0.6, label=name, hatch=hatch)
    ax.set_xticks(x, [textwrap.fill(c, max(6, 52 // len(cats)), break_long_words=False) for c in cats], fontsize=8)
    ax.set_ylabel(spec["ylabel"])
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1), ncol=2 if len(series) > 2 else len(series), fontsize=8, frameon=False)
    return fig


def _dotplot(spec):
    fig = new_figure(3.8, 2.8); ax = fig.add_subplot(); cats, series = spec["categories"], spec["series"]
    y = np.arange(len(cats))[::-1]
    values = np.array(list(series.values()), float)
    ax.hlines(y, values.min(axis=0), values.max(axis=0), color="black", lw=0.6, ls=":")
    for name, row, (shape, fill) in zip(series, values, POINTS):
        ax.plot(row, y, shape, ms=5, mfc=fill, mec="black", label=name)
    ax.set_yticks(y, [textwrap.fill(c, 20) for c in cats], fontsize=8)
    ax.set_xlabel(spec["xlabel"])
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1), ncol=2 if len(series) > 2 else len(series), fontsize=8, frameon=False)
    return fig


CHARTS = {"bar": _bar, "dotplot": _dotplot, "radar": _radar, "quadrant": _quadrant}


def chart(spec, path):
    """S1 chart in print style with its titled caption above."""
    matplotlib.rcParams.update({"font.family": "serif", "font.serif": ["DejaVu Serif", "Times New Roman"], "font.size": 9,
                                "axes.linewidth": 0.6, "axes.spines.top": False, "axes.spines.right": False})
    fig = CHARTS[spec["kind"]](spec)
    caption = textwrap.wrap(spec["caption"], 44)
    fig.tight_layout(rect=(0, 0, 1, 0.97 - 0.055 * len(caption)))
    fig.text(0.5, 0.985, "\n".join(caption), ha="center", va="top", fontsize=9.5, fontweight="bold")
    return save(fig, path)


def table_md(t):
    line = lambda cells: "| " + " | ".join(str(c).replace("|", "\\|") for c in cells) + " |"
    out = [f"**{t['caption']}**", "", line(t["header"]), "|" + "---|" * len(t["header"]), *map(line, t["rows"])]
    return "\n".join(out + (["", f"*{t['note']}*"] if t.get("note") else []))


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
    return {**q, "options": [q["options"]["ABCD".index(old)] for old in order], "answer": new[q["answer"]],
            "why_wrong": {new[old]: why for old, why in q["why_wrong"].items()}}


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
    for i, c in enumerate(spec.get("cartoons", []), 1):
        name = f"cartoon{i}.png"
        issues += render(c["panels"], os.path.join(out, name), c.get("caption"), border=c.get("border", True))
        figures += [(name, c.get("label", ""))]
    if spec.get("chart"):
        issues += chart(spec["chart"], os.path.join(out, "figure1.png"))
        figures += [("figure1.png", "")]
    if spec.get("image"):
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
        ans += [f"**{n}. {q['answer']}** — *skill:* {q['skill']}", "", q["explanation"], ""]
        ans += [*(f"- {L} ✗ {w}" for L, w in sorted(q["why_wrong"].items())), ""]
    _write(out, "unit.md", "\n".join(md))
    _write(out, "answers.md", "\n".join(ans))
    _write(out, "unit.json", json.dumps({**spec, "render_issues": issues, "figures": [n for n, _ in figures]}, ensure_ascii=False))
    return issues


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("spec")
    ap.add_argument("--out", default="gamsat_s1_out")
    ap.add_argument("--first-q", type=int, default=1)
    a = ap.parse_args()
    with open(a.spec, encoding="utf-8") as f:
        try:
            spec = json.load(f)
        except json.JSONDecodeError as e:
            sys.exit(f"{a.spec} is not valid JSON: {e}")
    print(a.out, "render issues:", build(spec, a.out, a.first_q) or "none")
