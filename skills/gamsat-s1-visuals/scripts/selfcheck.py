"""Checks for Section 1 units, run by make_unit.py.
Figures greyscale and not blank, drawing checks passed, captions and bubbles short, four distinct options, the right one not the longest,
a skill tag. Exam level: a long enough text, short options, and in at least four questions out of five a runner-up that the stimulus
supports in its own words, about as long as the right answer."""
import json, os, re, statistics

SKILLS = ["main point", "tone/attitude", "symbol", "cartoonist's view", "irony/humour", "compare", "visual detail", "inference", "limits of data", "apply rule"]
# options that keep the order they were written in: "I and IV only", "Quadrant II", "12 %"
ORDERED = re.compile(r"(?:(?:Cartoon|Quadrant|Panel|Extract|Passage|Poem|Text) )?[IV]+(?:$|[.,]| only| and | or )|[£$€–-]?\d")
# words that make an option easy to reject
ABSOLUTE = re.compile(r"\b(?:always|never|all|every|everyone|nobody|no one|nothing|only|completely|entirely|totally|impossible|proves?)\b", re.I)
# an edge that defeats the runner-up with a fact, when it should say why the key fits better
DEFEAT = re.compile(r"contradict|\brule[sd]? (?:it |this )?out\b|\bopposite\b|\bnot (?:mentioned|stated)\b|\bnever (?:says|mentions|states)\b|\bno evidence\b|\b(?:is|are) (?:false|wrong|untrue)\b", re.I)


def words(text):
    return re.findall(r"[a-z0-9']+", text.lower().replace("’", "'"))


def shared_run(option, passage):
    """Length of the longest run of words that an option copies from the passage."""
    w, p = words(option), " " + " ".join(words(passage)) + " "
    return max((n for n in range(1, len(w) + 1) for i in range(len(w) - n + 1) if " " + " ".join(w[i:i + n]) + " " in p), default=0)


def _strings(v):
    """All the wording in a spec: passage, captions, labels, bubbles, table cells."""
    return [v] if isinstance(v, str) else [str(v)] if isinstance(v, (int, float)) else [s for x in (v.values() if isinstance(v, dict) else v or []) for s in _strings(x)]


def exam_faults(u):
    """What makes a unit too easy for the exam level."""
    out, passage, questions = [], u.get("passage", ""), u["questions"]
    stimulus = " / ".join(" ".join(["", *words(s), ""]) for s in _strings({k: v for k, v in u.items() if k not in ("questions", "render_issues", "figures")}))
    visual = any(u.get(k) for k in ("cartoons", "image", "chart", "table"))
    if u["format"] == "TX":
        lines = [line for line in passage.splitlines() if line.strip()]; n = len(words(passage)); least = 60 if len(lines) >= 8 and n / len(lines) <= 12 else 220
        if n < least:
            out.append(f"the text has {n} words: use at least {least}")
        if len(questions) < 3:
            out.append("a text needs at least 3 questions")
    if sum(not q.get("rival") for q in questions) > len(questions) // 5:
        out.append("too many questions without a rival: only one in five may be an easy way in")
    sizes = [len(words(o)) for q in questions for o in q["options"]]
    if statistics.median(sizes) > 6 or max(sizes) > 12:
        out.append(f"the options are too long (median {statistics.median(sizes):g} words, longest {max(sizes)}): keep the median at 6 or fewer and none over 12")
    for i, q in enumerate(questions, 1):
        for name in ("for_key", "for_rival"):
            quote = q.get(name, "")
            if not (visual and quote.startswith("seen:")) and any(" " + " ".join(words(part)) + " " not in stimulus for part in re.split(r"…|\.\.\.", quote) if words(part)):
                out.append(f"Q{i} {name} is not in the stimulus word for word: {quote!r}" + (" (start with \"seen:\" for something in the picture, chart or table)" if visual else ""))
        if DEFEAT.search(q.get("edge", "")) and q.get("rival"):
            out.append(f"Q{i} the edge defeats the rival with a fact: choose a rival that the stimulus also supports, and say why the key fits better")
        if all(ORDERED.match(o) for o in q["options"]):
            continue
        key = q["options"]["ABCD".index(q["answer"])]; wrong = [o for o in q["options"] if o != key]
        if q.get("rival"):
            a, b = len(words(key)), len(words(q["options"]["ABCD".index(q["rival"])]))
            if abs(a - b) > max(2, max(a, b) / 4):
                out.append(f"Q{i} the key has {a} words and the rival {b}: make them about the same length")
        if not ABSOLUTE.search(key) and sum(bool(ABSOLUTE.search(o)) for o in wrong) > 1:
            out.append(f"Q{i} two or more wrong options contain an extreme word (all, never, only …) and the right one does not: they are too easy to reject")
        copied = shared_run(key, passage)
        if passage and copied >= 4 and copied > max(shared_run(o, passage) for o in wrong):
            out.append(f"Q{i} the right option copies {copied} words in a row from the text: say it in other words")
    return out


def check(d):
    with open(os.path.join(d, "unit.json"), encoding="utf-8") as f:
        u = json.load(f)
    fails = []
    for name in u["figures"]:
        path = os.path.join(d, name)
        if not os.path.exists(path):
            fails.append(f"missing {name}")
            continue
        from PIL import Image, ImageStat
        with Image.open(path) as im:
            if im.mode != "L":
                fails.append(f"{name} not greyscale")
            if ImageStat.Stat(im.convert("L")).stddev[0] < 5:
                fails.append(f"{name} blank")
    fails += [f"render: {i}" for i in u["render_issues"]]
    most = 6 if u["format"] == "TX" else 4
    if not 1 <= len(u["questions"]) <= most:
        fails.append(f"{len(u['questions'])} questions (want 1–{most})")
    longest = []
    for i, q in enumerate(u["questions"], 1):
        if len(set(q["options"])) != 4:
            fails.append(f"Q{i} needs 4 distinct options")
        size = dict(zip("ABCD", map(len, q["options"]))); key = size.pop(q["answer"])
        longest.append(key > max(size.values()))
        if key > max(20, 1.1 * max(size.values())):
            fails.append(f"Q{i} the length gives the answer away: lengthen a wrong option or shorten the right one")
        if q["skill"] not in SKILLS:
            fails.append(f"Q{i} skill '{q['skill']}' not in {SKILLS}")
    if len(longest) > 1 and all(longest):
        fails.append("the right answer is the longest option in every question: make a wrong option longer in at least one")
    if u.get("level", "exam") == "exam":
        fails += exam_faults(u)
    for c in u.get("cartoons", []):
        if len((c.get("caption") or "").split()) > 25:
            fails.append("caption > 25 words")
        if any(len(p.get("bubbles", [])) > 3 for p in c["panels"]):
            fails.append("more than 3 bubbles in a panel")
    return u, fails
