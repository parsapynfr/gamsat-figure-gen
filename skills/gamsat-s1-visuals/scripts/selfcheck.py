"""Checks for Section 1 units. Usage: python selfcheck.py <unit_dir> [...]  (exit 1 on any failure)
Figures greyscale/non-blank, render checks passed, caption ≤ 25 words, ≤ 3 bubbles per panel, 1–4 questions,
four distinct options with the right one not standing out as the longest, valid key, skill tag, explanation, and a named reason for every distractor."""
import json, os, sys
import numpy as np
from PIL import Image

SKILLS = ["main point", "tone/attitude", "symbol", "cartoonist's view", "irony/humour", "compare", "visual detail", "inference", "limits of data", "apply rule"]


def check(d):
    with open(os.path.join(d, "unit.json"), encoding="utf-8") as f:
        u = json.load(f)
    fails = []
    for name in u["figures"]:
        path = os.path.join(d, name)
        if not os.path.exists(path):
            fails.append(f"missing {name}")
            continue
        with Image.open(path) as im:
            if im.mode != "L":
                fails.append(f"{name} not greyscale")
            if np.asarray(im).std() < 5:
                fails.append(f"{name} blank")
    fails += [f"render: {i}" for i in u["render_issues"]]
    if not 1 <= len(u["questions"]) <= 4:
        fails.append(f"{len(u['questions'])} questions (want 1–4)")
    longest = []
    for i, q in enumerate(u["questions"], 1):
        if len(q["options"]) != 4 or len(set(q["options"])) != 4:
            fails.append(f"Q{i} needs 4 distinct options")
        if q["answer"] not in list("ABCD"):
            fails.append(f"Q{i} bad key")
        elif len(q["options"]) == 4:
            size = dict(zip("ABCD", map(len, q["options"]))); key = size.pop(q["answer"])
            longest.append(key > max(size.values()))
            if key > max(20, 1.1 * max(size.values())):
                fails.append(f"Q{i} the length gives the answer away: lengthen a wrong option or shorten the right one")
        if q["skill"] not in SKILLS:
            fails.append(f"Q{i} skill '{q['skill']}' not in {SKILLS}")
        wrong = set("ABCD") - {q["answer"]}
        if set(q["why_wrong"]) != wrong:
            fails.append(f"Q{i} why_wrong must cover exactly {sorted(wrong)}")
    if len(longest) > 1 and all(longest):
        fails.append("the right answer is the longest option in every question: make a wrong option longer in at least one")
    for c in u.get("cartoons", []):
        if len((c.get("caption") or "").split()) > 25:
            fails.append("caption > 25 words")
        if any(len(p.get("bubbles", [])) > 3 for p in c["panels"]):
            fails.append("more than 3 bubbles in a panel")
    return u, fails


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if not sys.argv[1:]:
        sys.exit(__doc__)
    bad = 0
    for d in sys.argv[1:]:
        if not os.path.exists(os.path.join(d, "unit.json")):
            sys.exit(f"selfcheck.py: no unit.json in {d}")
        u, fails = check(d)
        print(f"== {d} [{u['format']}] {'FAIL' if fails else 'PASS'}")
        for f in fails:
            print("   ✗", f)
        bad += bool(fails)
    sys.exit(int(bad > 0))
