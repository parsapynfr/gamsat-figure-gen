"""Automatic checks for generated Section 3 units. Usage: python selfcheck.py <unit_dir or set_dir> [...]
Exit code 1 if anything fails. Checks: figures exist, greyscale, sane aspect, not blank; render checks (axis titles with
units, no overlapping/out-of-bounds text, fonts ≥ 7 pt) passed; 2–5 questions; four distinct options, the right one not clearly the longest; key, tags, working,
shortcut and distractor reasons present; and every `recompute` expression, evaluated on the saved raw data, gives the key.
`recompute` is run as Python code, so only check units this skill made, never a unit.json from someone else.
A pass prints no key values, because command output is visible to the user in claude.ai.
"""
import collections, json, math, os, re, sys
import numpy as np
from PIL import Image
from unit import LETTERS, SKILLS

PLAIN = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁻–", "0123456789--")


def number(option):
    m = re.search(r"-?\d+(\.\d+)?(e-?\d+)?", option.translate(PLAIN).replace(" × 10", "e"))
    return float(m.group(0)) if m else math.nan


def check_figure(path):
    name = os.path.basename(path)
    if not os.path.exists(path):
        return [f"missing figure {name}"]
    with Image.open(path) as im:
        grey, (w, h), pixels = im.mode == "L", im.size, np.asarray(im)
    fails = [] if grey else [f"{name} not greyscale"]
    if not 0.8 <= w / h <= 2.9:
        fails.append(f"{name} aspect {w/h:.2f} outside 0.8–2.9")
    if pixels.std() < 5:
        fails.append(f"{name} looks blank")
    return fails


def check_key(q, data):
    """Evaluate q's recompute expression and compare it with the key. Returns an error message or None."""
    try:
        value = eval(q["recompute"], {"np": np, "math": math, "data": data})
    except Exception as e:
        return f"recompute error {e}"
    key = q["options"][LETTERS.index(q["answer"])]
    if isinstance(value, str):
        ok = value.strip() == key.strip()
    else:
        error = {o: abs(value - number(o)) for o in q["options"]}
        ok = not math.isnan(error[key]) and not any(e <= error[key] for o, e in error.items() if o != key)
    return None if ok else f"recomputed {value} vs key '{key}': MISMATCH"


def check_unit(d):
    with open(os.path.join(d, "unit.json"), encoding="utf-8") as f:
        u = json.load(f)
    questions = u["questions"]
    figures = [p for p, _ in u["figures"]] + [p for q in questions for p in q["option_images"]]
    fails = [f for p in figures for f in check_figure(os.path.join(d, re.split(r"[\\/]", p)[-1]))]
    fails += [f"render: {i}" for i in u["render_issues"]]
    if not 2 <= len(questions) <= 5:
        fails.append(f"{len(questions)} questions (want 2–5)")
    verified = 0
    for i, q in enumerate(questions, 1):
        if len(set(q["options"])) != 4:
            fails.append(f"Q{i} options not 4 distinct")
        if q["answer"] not in list(LETTERS):
            fails.append(f"Q{i} bad key")
            continue
        key, wrong = q["options"][LETTERS.index(q["answer"])], [o for L, o in zip(LETTERS, q["options"]) if L != q["answer"]]
        if len(key) > max(20, 1.1 * max(map(len, wrong))):
            fails.append(f"Q{i} the length gives the answer away: lengthen a wrong option or shorten the right one")
        if q["skill"] not in SKILLS:
            fails.append(f"Q{i} skill tag '{q['skill']}'")
        fails += [f"Q{i} missing {f}" for f in ("topic", "solution", "shortcut") if not q[f]]
        if {k for k, w in q["why_wrong"].items() if w} != set(LETTERS) - {q["answer"]}:
            fails.append(f"Q{i} needs a reason for each wrong option")
        if q["recompute"]:
            error = check_key(q, u["data"])
            verified += not error
            if error:
                fails.append(f"Q{i} {error}")
    return u, fails, verified


def expand(paths):
    """Replace each set folder by the unit folders inside it."""
    is_unit = lambda d: os.path.exists(os.path.join(d, "unit.json"))
    out = []
    for p in paths:
        found = [p] if is_unit(p) else sorted(filter(is_unit, (os.path.join(p, x) for x in os.listdir(p)))) if os.path.isdir(p) else []
        if not found:
            sys.exit(f"selfcheck.py: no unit.json in {p}")
        out += found
    return out


def main(paths):
    bad, skills, topics = 0, collections.Counter(), collections.Counter()
    dirs = expand(paths)
    for d in dirs:
        u, fails, verified = check_unit(d)
        skills.update(q["skill"] for q in u["questions"])
        topics.update(q["topic"].split(" –")[0] for q in u["questions"])
        print(f"== {d} [{u['type']}]  {'FAIL' if fails else 'PASS'}  ({verified} of {len(u['questions'])} keys recomputed from raw data)")
        for f in fails:
            print("   ✗", f)
        bad += bool(fails)
    if len(dirs) > 1:
        print("skill mix:", dict(skills), "\ntopic mix:", dict(topics))
    return int(bad > 0)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv[1:]) if sys.argv[1:] else __doc__)
