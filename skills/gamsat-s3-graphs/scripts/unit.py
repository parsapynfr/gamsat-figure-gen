"""Unit / question model shared by all Section 3 generators.

A unit = stimulus text (+ formulas) + figures/tables + 2–5 questions. Every question stores its options, the key,
a reasoning-skill tag, a topic tag, a worked solution, a fast estimation shortcut, why each distractor is wrong, and
a `recompute` expression over `data` (numpy as np) that selfcheck.py evaluates against the saved raw data.
figures = [(path, caption)]; tables = [(caption, header, rows, footnote)].
"""
import json, math, os, random, re
from dataclasses import dataclass, field, asdict

SKILLS = ["read-off", "interpolate/extrapolate", "gradient/area", "rearrange formula", "unit conversion",
          "log scale", "trend/compare", "match graph", "apply rule", "inference/assumption", "knowledge in context"]
LETTERS = "ABCD"


@dataclass
class Question:
    stem: str
    options: list
    answer: str
    skill: str
    topic: str
    solution: str
    shortcut: str
    why_wrong: dict = field(default_factory=dict)
    recompute: str = ""
    key_value: float = None
    option_images: list = field(default_factory=list)

    def __post_init__(self):
        assert self.skill in SKILLS, self.skill
        assert len(self.options) == 4 and len(set(self.options)) == 4, self.options
        assert self.answer in LETTERS


@dataclass
class Unit:
    type: str
    title: str
    topic: str
    text: str
    formulas: list = field(default_factory=list)
    more: str = ""  # text after the formulas
    figures: list = field(default_factory=list)
    tables: list = field(default_factory=list)
    questions: list = field(default_factory=list)
    data: dict = field(default_factory=dict)
    render_issues: list = field(default_factory=list)
    seed: int = 0
    style: str = "cbt"


SUP = str.maketrans("0123456789-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁻")


def sci(v, sig=2):
    """3.2 × 10⁻⁵ style."""
    m, e = f"{v:.{sig-1}e}".split("e")
    return f"{m} × 10{str(int(e)).translate(SUP)}"


def fmt_num(v, dp):
    if dp == "sci":
        return sci(v)
    return f"{v:.{dp}f}".replace("-", "–")


def _apart(v, opts, dp, gap, space=0):
    """Options too close together can't be told apart by estimating, so v must clear every chosen option."""
    return all(fmt_num(v, dp) != fmt_num(o, dp) and abs(v - o) >= max(space, gap * max(abs(v), abs(o))) for o, _ in opts)


position = random.Random()  # where the key of a numeric question lands; make_unit seeds it


def _slips(stem, correct, dp, unit, top, genetics):
    """Plain slips for a side that has too few believable mistakes: [(value, why)]."""
    if genetics and not unit and re.search("robability|raction of", stem):
        ladder = [1 / 4, 1 / 2, 3 / 4, 1 / 8, 3 / 8, 5 / 8, 7 / 8, 1 / 16, 3 / 16, 1 / 32, 3 / 32, 0.0, 1.0]
        return [(v, f"counts too {'few' if v < correct else 'many'} of the possible outcomes") for v in ladder]
    if not unit and dp == 0 and correct <= 12:
        return [(v, f"is {abs(v - correct):g} too {'few' if v < correct else 'many'}") for d in (1, 2, 3) for v in (correct - d, correct + d) if 0 <= v <= (top or v)]
    names = {0.5: "loses a factor of two", 2: "gains a factor of two", 0.7: "rounds down too far in the working", 1.5: "rounds up too far in the working", 0.25: "loses a factor of two twice", 3: "gains a factor of three",
             4: "gains a factor of two twice", 0.1: "loses a factor of ten", 10: "gains a factor of ten"}
    return [(correct * f, why) for f, why in names.items() if correct * f < (top or (100 if unit == "%" else math.inf))]


def numeric_q(stem, correct, wrongs, dp, unit, top=None, gap=0.08, space=0, **kw):
    """Four numeric options in ascending order. The key's position is drawn at random first, so that no letter is likelier
    than another; then mistakes are taken from below and above it. wrongs: [(value, why)], best first: give at least three
    on each side where the subject allows it, because plain slips fill any gap. dp = decimal places, or "sci"; top = largest possible value;
    gap = smallest relative distance between options, space = smallest distance in the answer's own unit. When the answer is read from a graph,
    make them more than twice the likely reading error (tests/s3_reading.py works it out)."""
    sides = [], []
    for v, why in list(wrongs) + _slips(stem, correct, dp, unit, top, "genetics" in kw.get("topic", "")):
        side = sides[int(v > correct)]
        if len(side) < 3 and _apart(v, side + [(correct, None)], dp, gap, space):
            side.append((v, why))
    below, above = sides
    n = position.choice([n for n in range(4) if n <= len(below) and 3 - n <= len(above)])
    opts = below[:n] + [(correct, None)] + above[:3 - n]
    opts.sort(key=lambda o: o[0])
    texts = [f"{fmt_num(v, dp)}{(' ' + unit) if unit else ''}" for v, _ in opts]
    ans = LETTERS[[w for _, w in opts].index(None)]
    why = {LETTERS[i]: w for i, (_, w) in enumerate(opts) if w}
    return Question(stem, texts, ans, why_wrong=why, key_value=correct, **kw)


def text_q(rng, stem, correct, wrongs, sort=None, **kw):
    """Verbal options, shuffled unless sort='roman' puts I–IV in order; wrongs: [(text, why)]."""
    items = [(correct, None)] + list(wrongs[:3])
    if sort == "roman":
        items.sort(key=lambda t: ["I", "II", "III", "IV"].index(t[0]))
    else:
        rng.shuffle(items)
    ans = LETTERS[[w for _, w in items].index(None)]
    why = {LETTERS[i]: w for i, (_, w) in enumerate(items) if w}
    return Question(stem, [t for t, _ in items], ans, why_wrong=why, **kw)


def _table_md(caption, header, rows, foot):
    line = lambda cells: "| " + " | ".join(str(c).replace("|", "\\|") for c in cells) + " |"
    out = [f"**{caption}**", "", line(header), "|" + "---|" * len(header), *map(line, rows)]
    return "\n".join(out + (["", f"*{foot}*"] if foot else []))


def _write(out_dir, name, text):
    path = os.path.join(out_dir, name)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    return path


def write_unit(u, out_dir, first_q=1):
    """Write unit.md (no answers), answers.md (key + working) and unit.json."""
    os.makedirs(out_dir, exist_ok=True)
    n = len(u.questions)
    head = f"There are {n} questions in this unit." if u.style == "cbt" else f"Questions {first_q} – {first_q + n - 1}"
    md = [f"### {head}", "", u.text, ""]
    for f in u.formulas:
        md += [f"> {f}", ""]
    if u.more:
        md += [u.more, ""]
    for cap, header, rows, foot in u.tables:
        md += [_table_md(cap, header, rows, foot), ""]
    for fig, cap in u.figures:
        md += [f"![{cap}]({os.path.basename(fig)})", ""]
    for i, q in enumerate(u.questions):
        md += [f"**{first_q + i}.** {q.stem}", ""]
        for j, o in enumerate(q.options):
            if q.option_images:
                md += [f"**{LETTERS[j]}**", f"![{LETTERS[j]}]({os.path.basename(q.option_images[j])})", ""]
            else:
                md += [f"**{LETTERS[j]}** {o}  "]
        md += [""]
    path = _write(out_dir, "unit.md", "\n".join(md))

    ans = [f"## Answers – {u.title}", ""]
    for i, q in enumerate(u.questions):
        ans += [f"**{first_q + i}. {q.answer}** — *skill:* {q.skill} · *topic:* {q.topic}", "",
                f"Working: {q.solution}", "", f"Fast estimate: {q.shortcut}", ""]
        for L, w in sorted(q.why_wrong.items()):
            ans += [f"- {L} ✗ {w}"]
        ans += [""]
    _write(out_dir, "answers.md", "\n".join(ans))
    _write(out_dir, "unit.json", json.dumps(asdict(u), ensure_ascii=False, default=float))
    return path
