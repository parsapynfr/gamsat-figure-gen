"""Unit / question model shared by all Section 3 generators.

A unit = stimulus text (+ formulas) + figures/tables + 2–5 questions. Every question stores its options, the key,
a reasoning-skill tag, a topic tag, a worked solution, a fast estimation shortcut, why each distractor is wrong, and
a `recompute` expression over `data` (numpy as np) that selfcheck.py evaluates against the saved raw data.
figures = [(path, caption)]; tables = [(caption, header, rows, footnote)].
"""
import json, os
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


def _apart(v, opts, dp):
    """Options within 8 % of each other can't be told apart by estimating, so v must clear every chosen option."""
    return all(fmt_num(v, dp) != fmt_num(o, dp) and abs(v - o) >= 0.08 * max(abs(v), abs(o)) for o, _ in opts)


def numeric_q(stem, correct, wrongs, dp, unit, **kw):
    """Four numeric options in ascending order. wrongs: [(value, why)] in order of preference; any too close to
    another option is dropped and replaced by a factor-of-two slip, then by scaled arithmetic slips.
    dp = decimal places, or "sci" for scientific notation."""
    opts = [(correct, None)]
    for v, why in list(wrongs) + [(correct / 2, "lost a factor of two"), (correct * 2, "doubled by mistake")]:
        if _apart(v, opts, dp):
            opts.append((v, why))
        if len(opts) == 4:
            break
    k = 1
    while len(opts) < 4:
        v = correct * (1 + 0.5 * k) if correct else k
        if _apart(v, opts, dp):
            opts.append((v, "arithmetic slip"))
        k += 1
    opts.sort(key=lambda o: o[0])
    texts = [f"{fmt_num(v, dp)}{(' ' + unit) if unit else ''}" for v, _ in opts]
    ans = LETTERS[[w for _, w in opts].index(None)]
    why = {LETTERS[i]: w for i, (_, w) in enumerate(opts) if w}
    return Question(stem, texts, ans, why_wrong=why, key_value=correct, **kw)


ROMAN = {"I": 1, "II": 2, "III": 3, "IV": 4}


def text_q(rng, stem, correct, wrongs, keep_order=False, sort=None, **kw):
    """Verbal options; wrongs: [(text, why)]. Shuffled by default; sort='num' or 'roman' orders the options
    (ACER lists numbers ascending and I–IV in order); keep_order keeps the given order (caller sets the key)."""
    items = [(correct, None)] + list(wrongs[:3])
    if sort == "num":
        items.sort(key=lambda t: float(t[0]))
    elif sort == "roman":
        items.sort(key=lambda t: ROMAN[t[0]])
    elif not keep_order:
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
