"""Networks, invented rule systems and phase changes. Each type has several versions that test different concepts.
Network keys come from solving a small model of the diagram, not from typed answers."""
import itertools, math, os
import matplotlib.patches as mp
import numpy as np
from gamsat_style import setup, new_fig, axis_titles, series, save
from s3_diagrams import _blank
from unit import Unit, numeric_q, text_q

SIGN = {1: "↑", -1: "↓", 0: "no change"}
WILL = {1: "rise", -1: "fall", 0: "stay the same"}


# ---- networks ----

def respond(edges, clamp, cut=None):
    """Direction in which each node moves when the clamped nodes are pushed up (+1) or down (-1), or when one edge stops working.
    Linear steady state, solved for weak and strong links; None if the direction depends on the strength."""
    nodes = sorted({n for a, b, _ in edges for n in (a, b)}); at = {n: i for i, n in enumerate(nodes)}; seen = set()
    for gain in (0.2, 0.45, 0.7):
        M, c = np.eye(len(nodes)), np.zeros(len(nodes))
        for a, b, s in edges:
            if b in clamp:
                continue
            if cut and (a, b) == tuple(cut):
                c[at[b]] -= s
            else:
                M[at[b], at[a]] -= s * gain
        for n, v in clamp.items():
            c[at[n]] = v
        seen.add(tuple(0 if abs(x) < 1e-9 else int(math.copysign(1, x)) for x in np.linalg.solve(M, c)))
    return dict(zip(nodes, seen.pop())) if len(seen) == 1 else None


def _cause(edges, moved, cut):
    """Why a node moves, from the inputs drawn in the diagram."""
    def why(n):
        if not moved[n]:
            return "nothing that changes acts on it in this model"
        if cut and cut[1] == n:
            return f"{cut[0]} no longer acts on it"
        a, s = next((a, s) for a, b, s in edges if b == n and s * moved[a] == moved[n])
        return f"it is {'stimulated' if s > 0 else 'inhibited'} {'more' if moved[a] > 0 else 'less'} by {a}"
    return why


def _effect_q(rng, stem, moved, measured, why, topic, shortcut="Follow one arrow at a time, and use only the arrows drawn."):
    """Which set of changes is expected? The options combine two outcomes for each of two nodes, so none stands out."""
    key = tuple(moved[n] for n in measured); text = lambda c: ", ".join(f"{n} {SIGN[v]}" for n, v in zip(measured, c))
    swap = {i: rng.choice([v for v in (1, -1, -1, 1, 0) if v != key[i]]) for i in rng.sample(range(len(key)), 2)}
    wrong = [tuple(swap[i] if i in change else v for i, v in enumerate(key)) for change in ([a] for a in swap)] + [tuple(swap.get(i, v) for i, v in enumerate(key))]
    reason = lambda c: next(f"{n} would {WILL[k]}, because {why(n)}" for n, v, k in zip(measured, c, key) if v != k)
    return text_q(rng, stem + " Which changes are expected? (↑ = rises, ↓ = falls)", text(key), [(text(c), reason(c)) for c in wrong], skill="apply rule", topic=topic,
                  solution="; ".join(f"{n} {SIGN[moved[n]]}: {why(n)}" for n in measured) + ".", shortcut=shortcut)


def _network_unit(rng, out, style, title, topic, text, edges, events, extra, draw, why=None, height=2.5, **shortcut):
    """events: [(sentence, clamp, cut)]; two are drawn at random and solved with respond(). extra: [(question, event it gives away or None)], one is used."""
    fig, ax = _blank(3.9, height); draw(ax)
    path = os.path.join(out, "figure1.png"); issues = save(fig, path, "Figure 1", kind="diagram")
    data = {"edges": edges, "events": []}
    u = Unit("flow_feedback", title, topic, text, figures=[(path, "Figure 1")], data=data, render_issues=issues, style=style)
    last, told = rng.choice(extra)
    for sentence, clamp, cut in rng.sample([e for e in events if e[0] != told], 2):
        moved = respond(edges, clamp, cut)
        free = [n for n in dict.fromkeys(n for a, b, _ in edges for n in (a, b)) if n not in clamp and any(b == n for _, b, _ in edges)]
        free = sorted(rng.sample(free, 3), key=free.index) if len(free) > 3 else free
        u.questions.append(_effect_q(rng, sentence, moved, free, (why or _cause)(edges, moved, cut), topic, **shortcut))
        data["events"].append({"clamp": clamp, "cut": cut, "measured": free})
    u.questions.append(last)
    return u


def _boxes(ax, places, arrows, size=8):
    """Boxes at places {name: (x, y)} joined by arrows [(from, to, sign or None, curvature)]; dashed arrows inhibit."""
    patch = {}
    for name, (x, y) in places.items():
        w = max(1.3, 0.155 * len(name) + 0.35)
        patch[name] = ax.add_patch(mp.Rectangle((x - w / 2, y - 0.27), w, 0.54, fc="white", ec="black", lw=0.9, zorder=3))
        ax.text(x, y, name, ha="center", va="center", fontsize=size, zorder=4)
    for a, b, s, rad in arrows:
        (xa, ya), (xb, yb) = places[a], places[b]
        ax.annotate("", xy=(xb, yb), xytext=(xa, ya), zorder=2, arrowprops=dict(arrowstyle="-|>", lw=1.0, facecolor="black", patchA=patch[a], patchB=patch[b], shrinkA=0, shrinkB=1,
                                                                             linestyle="--" if s == -1 else "-", connectionstyle=f"arc3,rad={rad}"))
        if s:
            x, y = (xa + xb) / 2 + rad / 2 * (yb - ya), (ya + yb) / 2 - rad / 2 * (xb - xa)
            ax.text(x, y, "(+)" if s > 0 else "(–)", ha="center", va="center", fontsize=8, zorder=5, bbox=dict(fc="white", ec="none", pad=0.6))
    xs, ys = zip(*places.values())
    ax.set_xlim(min(xs) - 1.5, max(xs) + 1.5); ax.set_ylim(min(ys) - 0.6, max(ys) + 0.6)


AXES = [
    dict(org="a coral-reef fish", stim="handling stress", top="brain centre", mid="anterior gland", gland="interrenal gland", H="cortisol", R1="CRF", R2="ACTH", side="P cells", S="peptide S"),
    dict(org="a freshwater snail", stim="lengthening day", top="cerebral ganglion", mid="neurohaemal lobe", gland="dorsal body", H="hormone D", R1="factor R", R2="factor T", side="Q cells", S="peptide Q"),
    dict(org="a desert lizard", stim="dehydration", top="hypothalamic centre", mid="neural lobe", gland="nasal salt gland", H="hormone N", R1="factor V", R2="factor W", side="K cells", S="peptide K"),
    dict(org="a cave salamander", stim="falling temperature", top="midbrain centre", mid="ventral gland", gland="neck gland", H="hormone M", R1="factor A", R2="factor B", side="L cells", S="peptide L"),
]


def hormone_axis(rng, out, style):
    c = rng.choice(AXES); H, R1, R2, S = c["H"], c["R1"], c["R2"], c["S"]; topic = "biology – endocrinology"
    edges = [(R1, R2, 1), (R2, H, 1), (H, S, 1), (S, H, -1), (H, R2, -1)]

    def draw(ax):
        B = {"stim": (2.2, 5.3), "top": (2.2, 4.2), "mid": (2.2, 2.9), "gland": (2.2, 1.6), "target": (2.2, 0.3), "side": (5.0, 1.6)}
        lab = {k: c.get(k, "target tissues") for k in B}; left, right = {}, {}
        for k, (x, y) in B.items():
            w = max(1.9 if k != "side" else 1.3, 0.13 * len(lab[k]) + 0.3)
            left[k], right[k] = x - w / 2, x + w / 2
            ax.add_patch(mp.Rectangle((x - w / 2, y - 0.25), w, 0.5, fill=False, lw=0.9, ls="--" if k == "stim" else "-"))
            ax.text(x, y, lab[k], ha="center", va="center", fontsize=8)

        def arr(p, q, text=None, dashed=False, rad=0.0):
            ax.annotate("", xy=q, xytext=p, arrowprops=dict(arrowstyle="-|>", lw=1.0, facecolor="black", shrinkA=0, shrinkB=1, linestyle="--" if dashed else "-", connectionstyle=f"arc3,rad={rad}"))
            if text:
                ax.text((p[0] + q[0]) / 2 + 0.1, (p[1] + q[1]) / 2, text, fontsize=7.5, va="center")
        arr((2.2, 5.05), (2.2, 4.45), "(+)"); arr((2.2, 3.95), (2.2, 3.15), f"{R1} (+)"); arr((2.2, 2.65), (2.2, 1.85), f"{R2} (+)"); arr((2.2, 1.35), (2.2, 0.55), f"{H} (+)")
        arr((right["gland"], 1.7), (left["side"], 1.7)); ax.text(right["gland"] + 0.1, 1.93, f"{H} (+)", fontsize=7)
        arr((5.0, 1.35), (right["gland"], 1.45), dashed=True, rad=-0.2); ax.text(4.3, 0.95, f"{S} (–)", fontsize=7)
        arr((left["gland"], 1.6), (left["mid"], 2.9), dashed=True, rad=-0.5); ax.text(min(left["gland"], left["mid"]) - 0.65, 2.25, f"{H} (–)", fontsize=7, rotation=90, va="center")
        ax.set_xlim(-0.2, 6.0); ax.set_ylim(-0.1, 5.7)
    events = [(f"A drug blocks the {c['gland']}'s receptors for {R2}.", {}, (R2, H)), (f"The {c['side']} are destroyed.", {S: -1}, None), (f"The {c['gland']} is removed.", {H: -1}, None),
              (f"{H[0].upper() + H[1:]} is injected every hour for several days.", {H: 1}, None), (f"An antibody removes {R1} from the blood.", {R1: -1}, None), (f"A tumour makes the {c['mid']} release large amounts of {R2}, whatever signals it receives.", {R2: 1}, None)]
    fault, signs = rng.choice([("gland", (-1, 1, 0)), ("mid", (-1, -1, 0)), ("top", (-1, -1, -1))])
    words = {1: "above normal", -1: "below normal", 0: "normal"}
    places = {"gland": c["gland"], "mid": c["mid"], "top": c["top"], "side": c["side"]}
    why = {"gland": f"{R2} would be above normal, because less {H} inhibits its release", "mid": f"{R2} would be below normal while {R1} stays normal", "top": f"{R1} would be below normal", "side": f"less {S} would let {H} rise"}
    extra = [numeric_q("How many separate negative-feedback loops does the model contain?", 2, [(1, f"misses the loop through the {c['side']}"), (3, "counts the stimulus arrow as a loop"), (0, "the dashed arrows close two loops"), (4, "counts the solid arrows as separate loops")], 0, "", skill="read-off", topic=topic,
                    solution=f"{H} inhibits the {c['mid']}, and {H} acts through the {c['side']} and {S} on the {c['gland']}.", shortcut="A loop must return to where it started.", recompute="sum(s < 0 and [b, a, 1] in data['edges'] for a, b, s in data['edges'])"),
             text_q(rng, f"In one animal {H} is {words[signs[0]]}, {R2} is {words[signs[1]]} and {R1} is {words[signs[2]]}. The tissue that has most likely stopped working is the", places[fault], [(places[k], w) for k, w in why.items() if k != fault], skill="inference/assumption", topic=topic,
                    solution=f"With a fault in the {places[fault]}, " + {"gland": f"{H} falls, its inhibition of the {c['mid']} is lost and {R2} rises. {R1} is not affected.", "mid": f"{R2} and then {H} fall. {R1} receives no feedback, so it stays normal.", "top": f"{R1}, {R2} and {H} fall one after another."}[fault],
                    shortcut="The faulty tissue is just below the last signal that is normal or high.")]
    extra = [(q, None) for q in extra]
    return _network_unit(rng, out, style, f"Control of {H} in {c['org']}", topic, f"Figure 1 shows a proposed model for the control of {H} release in {c['org']}. Solid arrows show stimulation (+) and dashed arrows inhibition (–). "
                         f"In this model {H} acts back on the {c['mid']} only, not on the {c['top']}. Answer according to the model.", edges, events, extra, draw, height=3.3)


def signal_cascade(rng, out, style):
    where, L, R, X, Y, T = rng.choice([("a yeast", "pheromone", "kinase A", "protein X", "factor Y", "protein T"), ("a plant root", "auxin", "kinase R", "repressor I", "factor F", "protein G"), ("a mouse liver cell", "ligand L", "kinase K", "protein B", "factor N", "protein Z")])
    edges = [(L, R, 1), (R, X, -1), (X, Y, -1), (Y, T, 1), (T, R, -1)]; topic = "biology – cell signalling"
    draw = lambda ax: _boxes(ax, {L: (0, 3), R: (2.9, 3), X: (5.8, 3), Y: (5.8, 0.6), T: (2.9, 0.6)}, [(a, b, s, 0) for a, b, s in edges])
    events = [(f"A mutation removes {X} from the cell.", {X: -1}, None), (f"A drug switches {R} off.", {R: -1}, None), (f"More {L} is added.", {L: 1}, None), (f"A mutation removes {Y} from the cell.", {Y: -1}, None),
              (f"A mutant {R} no longer responds to {T}, but it still responds to {L}.", {}, (T, R)), (f"A cell is engineered to make a large, fixed amount of {X}.", {X: 1}, None)]
    q = lambda stem, key, wrongs, solution, shortcut: text_q(rng, stem, key, wrongs, skill="apply rule", topic=topic, solution=solution, shortcut=shortcut)
    extra = [q(f"The overall effect of {R} on {Y} is", f"stimulation, because {R} inhibits an inhibitor.", [(f"inhibition, because both arrows are dashed.", "two inhibitions in a row cancel"), ("stimulation, because the arrow between them is solid.", f"there is no direct arrow, and both steps through {X} are dashed"), ("no effect, because the two steps cancel out.", "the signs cancel but the signal still passes")],
                f"More {R} means less {X}, and less {X} means more {Y}.", "Multiply the signs along the path: (–) × (–) = (+)."),
             q(f"The loop {R} → {X} → {Y} → {T} → {R} is", "negative feedback, because it contains three inhibitions.", [("positive feedback, because it contains three inhibitions.", "an odd number of inhibitions gives a negative loop"), ("positive feedback, because it starts with a stimulus.", f"{L} is outside the loop"), ("not a loop, because it contains both kinds of arrow.", "a loop can contain both")],
               "The signs around the loop are (–)(–)(+)(–) = (–), so a rise in any member is opposed.", "Count the inhibitions in the loop: odd means negative.")]
    extra = [(q, None) for q in extra]
    return _network_unit(rng, out, style, "A signalling cascade", topic, f"Figure 1 shows a signalling pathway in {where}. Solid arrows show activation (+) and dashed arrows show inhibition (–). {T[0].upper() + T[1:]} acts back on {R}. Answer according to the model.", edges, events, extra, draw)


def positive_feedback(rng, out, style):
    what, T, A, B, C, I = rng.choice([("clotting of the blood of a horseshoe crab", "toxin", "factor C", "factor B", "clot", "blocker P"), ("ripening of a tropical fruit", "bruising", "ethylene", "enzyme E", "sugar", "protein R"), ("an allergic reaction in a mouse", "allergen", "signal H", "signal K", "swelling", "protein D")])
    edges = [(T, A, 1), (A, B, 1), (B, A, 1), (B, C, 1), (C, I, 1), (I, A, -1)]; topic = "biology – physiology"
    draw = lambda ax: _boxes(ax, {T: (0, 3), A: (2.9, 3), B: (5.8, 3), C: (5.8, 0.6), I: (2.9, 0.6)}, [(T, A, 1, 0), (A, B, 1, -0.35), (B, A, 1, -0.35), (B, C, 1, 0), (C, I, 1, 0), (I, A, -1, 0)])
    events = [(f"A mutant makes no {I}.", {I: -1}, None), (f"A drug destroys {B}.", {B: -1}, None), (f"A drug stops {B} from acting on {A}, but {B} still acts on {C}.", {}, (B, A)), (f"More {T} is present.", {T: 1}, None), (f"{I[0].upper() + I[1:]} is injected.", {I: 1}, None)]
    q = lambda stem, key, wrongs, solution, shortcut: text_q(rng, stem, key, wrongs, skill="inference/assumption", topic=topic, solution=solution, shortcut=shortcut)
    extra = [q(f"In a mutant without {I}, the {T} is removed soon after the process starts. {A[0].upper() + A[1:]} and {B} may stay high because", "each keeps stimulating the other.", [(f"{T} is still stimulating {A}.", f"the {T} has been removed"), (f"{C} stimulates {A}.", f"{C} acts on {I} only"), ("a negative-feedback loop holds them steady.", f"the negative loop needs {I}, which is missing")],
                f"{A} and {B} form a positive loop, which can continue without its first trigger. Normally {I} ends it.", "Two arrows that point at each other, both (+), can sustain themselves."),
             q("Which statement about the two loops in Figure 1 is correct?", f"The loop through {I} limits the loop between {A} and {B}.", [(f"The loop through {I} strengthens the loop between {A} and {B}.", f"{I} inhibits {A}"), (f"Both loops keep {A} at a constant level.", f"the loop between {A} and {B} amplifies changes"), (f"Neither loop can act until the {T} has gone.", "both act as soon as the process starts")],
               f"{A} → {B} → {A} amplifies the response. {A} → {B} → {C} → {I} then reduces {A}, which stops the response from growing without limit.", "Multiply the signs around each loop.")]
    extra = [(extra[0], events[0][0]), (extra[1], None)]
    return _network_unit(rng, out, style, "Positive feedback with a brake", topic, f"Figure 1 is a model of {what}. Solid arrows show stimulation (+) and dashed arrows show inhibition (–). Answer according to the model.", edges, events, extra, draw)


def food_web(rng, out, style):
    where, P, H, G, C, T = rng.choice([("a kelp forest", "kelp", "urchins", "abalone", "crabs", "octopuses"), ("a lake", "algae", "water fleas", "snails", "minnows", "pike"), ("a grassland", "grass", "voles", "locusts", "weasels", "owls")])
    pairs = [(P, H), (P, G), (H, C), (C, T)]; topic = "biology – ecology"
    edges = [e for a, b in pairs for e in ((a, b, 1), (b, a, -1))]
    draw = lambda ax: _boxes(ax, {P: (2.2, 0), H: (0.7, 1.4), G: (3.9, 1.4), C: (0.7, 2.8), T: (0.7, 4.2)}, [(a, b, None, 0) for a, b in pairs])

    def why(edges, moved, cut):
        def reason(n):
            a, s = next((a, s) for a, b, s in edges if b == n and s * moved[a] == moved[n])
            return f"{'more' if moved[a] > 0 else 'less'} of their food ({a}) is available" if s > 0 else f"{'more' if moved[a] > 0 else 'fewer'} {a} feed on {n}"
        return reason
    events = [(f"All {T} are removed.", {T: -1}, None), (f"A disease kills most {C}.", {C: -1}, None), (f"Large numbers of extra {T} are released.", {T: 1}, None), (f"A disease kills most {H}.", {H: -1}, None)]
    fixed, eff = rng.choice([20000, 40000, 50000]), rng.choice([8, 10, 12]); e = eff / 100
    extra = [numeric_q(f"{P[0].upper() + P[1:]} fixes {fixed} kJ m⁻² each year, and {eff} % of the energy at each level reaches the next. The energy that reaches the {T} each year is closest to", fixed * e ** 3,
                       [(fixed * e ** 2, "stops one level too early"), (fixed * e ** 4, "counts one level too many"), (fixed * e, "applies one transfer only"), (fixed * e / 3, "divides by the number of transfers instead of repeating the loss"),
             (fixed * e ** 5, "counts two levels too many")], 1, "kJ m⁻²", skill="rearrange formula", topic=topic,
                       solution=f"Three transfers ({P} → {H} → {C} → {T}): {fixed} × {e:g}³ = {fixed * e ** 3:.1f} kJ m⁻².", shortcut="Each 10 % transfer removes one zero."),
             text_q(rng, f"The {G} and the {H} do not eat each other, yet a fall in {H} is followed by a rise in {G}. The best explanation is that", f"more {P} is left for the {G}.", [(f"the {G} have fewer predators.", f"Figure 1 shows no predator of the {G}"), (f"the {G} begin to eat the {C}.", "no such link is shown"), (f"the {C} change to eating {G}.", f"this would lower the number of {G}")],
                    skill="inference/assumption", topic=topic, solution=f"Both eat {P}, so they compete. Fewer {H} leave more {P}.", shortcut="Two arrows leaving the same food mean competition.")]
    extra = [(extra[0], None), (extra[1], events[3][0])]
    return _network_unit(rng, out, style, f"A food web in {where}", topic, f"Figure 1 is a simplified food web in {where}. Each arrow points from a food to the organism that eats it. Assume that numbers change only through the feeding links shown.", edges, events, extra, draw, why=why, height=3.3,
                         shortcut="Alternate up and down as you move along the chain from the change.")


def pathway(e2=1.0, e3=1.0, e4=1.0, drug=0.0, supply=0.0, sensitive=True, k=1.0):
    """Steady levels in S → A → B → P with a branch A → Q, where P (or a drug that imitates it) inhibits the first enzyme."""
    lo, hi, loss = 0.0, 50.0, 0.1
    def levels(p):
        A = 2 / (1 + (k * p if sensitive else 0) + drug) / (e2 + e4 + loss); B = e2 * A / (e3 + loss)
        return A, B, e3 * B / 0.5 + supply, e4 * A / 0.5
    for _ in range(80):
        p = (lo + hi) / 2
        lo, hi = (p, hi) if levels(p)[2] > p else (lo, p)
    return levels(p)


def enzyme_pathway(rng, out, style):
    where, S, A, B, P_, Q_ = rng.choice([("a soil bacterium", "threonine", "acid A", "acid B", "isoleucine", "pigment Q"), ("a yeast", "sugar S", "compound A", "compound B", "vitamin P", "alcohol Q"), ("a marine alga", "acetate", "lipid A", "lipid B", "sterol P", "pigment Q")])
    names = (A, B, P_, Q_); topic = "biology – biochemistry"

    def draw(ax):
        _boxes(ax, {S: (0, 3), A: (2.9, 3), B: (5.8, 3), P_: (5.8, 0.6), Q_: (2.9, 0.6)}, [(S, A, None, 0), (A, B, None, 0), (B, P_, None, 0), (A, Q_, None, 0)])
        for x, y, n in ((1.45, 3.25, 1), (4.35, 3.25, 2), (6.0, 1.8, 3), (2.7, 1.8, 4)):
            ax.text(x, y, f"E{n}", ha="center" if n < 3 else "left" if n == 3 else "right", va="center", fontsize=8)
        ax.plot([5.8, 5.8, 1.45, 1.45], [0.33, -0.1, -0.1, 2.6], color="black", lw=1.0, ls="--")
        ax.annotate("", xy=(1.45, 2.95), xytext=(1.45, 2.5), arrowprops=dict(arrowstyle="-|>", lw=1.0, facecolor="black", shrinkA=0, shrinkB=0))
        ax.text(1.3, 1.5, "(–)", ha="right", va="center", fontsize=8); ax.set_ylim(-0.4, 3.6)
    less, more = "E1 is inhibited more, so less A is made".replace("A", A), f"E1 is inhibited less, so more {A} is made"
    down = lambda text, first=None: {A: first or text, B: f"{'less' if text is less else 'more'} {A} reaches E2", P_: f"{'less' if text is less else 'more'} {B} reaches E3", Q_: f"{'less' if text is less else 'more'} {A} reaches E4"}
    events = {f"A mutant lacks E3.": (dict(e3=0), down(more) | {B: "it is made but no longer used", P_: "it is no longer made"}), "A mutant lacks E2.": (dict(e2=0), down(more) | {B: "it is no longer made", P_: "it is no longer made"}),
              "A mutant lacks E4.": (dict(e4=0), down(more, "one of the two enzymes that use it is missing") | {Q_: "it is no longer made"}), f"A large amount of {P_} is added to the growth medium.": (dict(supply=4), down(less) | {P_: "it is supplied from outside"}),
              f"A drug binds to E1 in the same way as {P_}, but it cannot replace {P_} in the cell.": (dict(drug=4), down(less)), f"A mutant E1 is no longer inhibited by {P_}.": (dict(sensitive=False), down(more))}
    fig, ax = _blank(3.9, 2.6); draw(ax)
    path = os.path.join(out, "figure1.png"); issues = save(fig, path, "Figure 1", kind="diagram")
    u = Unit("flow_feedback", "End-product inhibition", topic, f"Figure 1 shows how {where} makes {P_} and {Q_}. E1 to E4 are enzymes. The dashed arrow shows that {P_} inhibits E1. The supply of {S} is constant, and unused compounds are slowly lost from the cell. Answer according to the model.",
             figures=[(path, "Figure 1")], data={"names": names, "events": []}, render_issues=issues, style=style)
    grows_badly = rng.random() < 0.5  # this question gives away what adding the product does
    for sentence in rng.sample([e for e in events if not (grows_badly and "is added" in e)], 2):
        change, why = events[sentence]
        signs = {tuple(0 if abs(x - y) < 1e-6 else 1 if x > y else -1 for x, y in zip(pathway(**change, k=k), pathway(k=k))) for k in (0.3, 1.0, 3.0)}
        assert len(signs) == 1, (sentence, signs)
        moved = dict(zip(names, signs.pop())); measured = sorted(rng.sample(names, 3), key=names.index)
        u.questions.append(_effect_q(rng, sentence, moved, measured, why.get, topic, "Before a block things pile up, after it they run out, and then check the feedback."))
        u.data["events"].append({"change": change, "measured": measured})
    q = lambda stem, key, wrongs, solution, shortcut: text_q(rng, stem, key, wrongs, skill="inference/assumption", topic=topic, solution=solution, shortcut=shortcut)
    u.questions.append([
        q(f"One advantage to the cell of inhibiting E1 and not E3 is that", f"{A} and {B} do not build up when {P_} is plentiful.", [(f"{Q_} is still made at the normal rate when {P_} is plentiful.", f"{Q_} also needs E1"), (f"{P_} is made much faster whenever it becomes scarce.", "either site would allow this"), ("molecules of E1 are used up more slowly than those of E3.", "enzymes are not used up")], f"Stopping the first step saves {S} and prevents a build-up of intermediates.", "Turn off the tap at the start, not at the end."),
        q(f"A cell that also needs {Q_} grows badly when {P_} is added to its medium. The best explanation is that", f"{P_} inhibits the step that {Q_} also depends on.", [(f"{P_} is converted to {Q_} by one of the enzymes.", f"no arrow leads from {P_} to {Q_}"), (f"{Q_} inhibits E1, which is needed to make {P_}.", f"only {P_} inhibits E1"), (f"E4, which is needed to make {Q_}, is inhibited by {P_}.", "the dashed arrow ends at E1")], f"E1 comes before the branch, so inhibiting it reduces both products.", "Look for what the two branches share.")][grows_badly])
    return u


FLOW = {f.__name__: f for f in (hormone_axis, signal_cascade, positive_feedback, food_web, enzyme_pathway)}


def gen_flow_feedback(rng, out, style, variant=None):
    setup(style)
    return FLOW[variant or rng.choice(list(FLOW))](rng, out, style)


# ---- rule systems: a notation or law is defined in the text and must be applied exactly ----

def longest_chain(n, branches):
    """Carbon atoms in the longest chain of a main chain of n carbons with straight branches [(position, length)]."""
    arms = [(1, 0), (n, 0), *branches]  # each free end: where it joins the main chain, and its distance from it
    return max(abs(p - q) + a + b + 1 for (p, a), (q, b) in itertools.combinations(arms, 2))


def _code(n, branches):
    return f"C{n}({','.join(f'{p}:{b}' for p, b in sorted(branches))})"


def alkane_code(rng, out, style):
    topic = "chemistry – organic structure"; mirror = lambda n, br: [(n + 1 - p, b) for p, b in br]
    while True:
        n = rng.choice([6, 7, 8]); br = sorted((p, rng.choice([1, 2])) for p in rng.sample(range(2, n), 2))
        if longest_chain(n, br) == n and [p for p, _ in br] < sorted(p for p, _ in mirror(n, br)):
            break
    m = n - 1; long = rng.choice([m - 1, m]); C = n + sum(b for _, b in br); H = 2 * C + 2; reach = longest_chain(m, [(3, long)])
    text = ("A laboratory records branched alkanes with a shorthand code. The code Cn(a:b, …) means: a main chain of n carbon atoms, with a straight-chain branch of b carbon atoms attached to main-chain carbon a. Two rules apply: "
            "(1) the main chain must be the longest chain in the molecule; (2) the main chain is numbered from the end that gives the lower number at the first point of difference. For example, C4(2:1) is 2-methylbutane, C₅H₁₂. Every alkane has formula CₓH₂ₓ₊₂.")
    (p1, b1), (p2, b2) = br; key = _code(n, br)
    near = [(_code(n, [(p, b1), (p2, b2)]), f"attaches a branch to carbon {p} instead of {p1}") for p in range(2, n) if p not in (p1, p2)] + [(_code(n, [(p1, 3 - b1), (p2, b2)]), "changes the length of a branch"), (_code(m, br), "shortens the main chain"), (_code(n, [(p1, b1), (p2, 3 - b2)]), "changes the length of a branch")]
    same = {key, _code(n, mirror(n, br))}
    return Unit("rule_system", "A shorthand for branched alkanes", topic, text, data={"n": n, "branches": br, "C": C, "over": [m, 3, long]}, style=style, questions=[
        numeric_q(f"How many hydrogen atoms are in the molecule coded {key}?", H, [(2 * n + 2, "counts the main chain only"), (C, "gives the number of carbon atoms"), (H + 4, "adds two H for each branch"), (H - 2, "uses CₓH₂ₓ"),
             (3 * C, "gives three H to every carbon"), (4 * C, "gives four H to every carbon")], 0, "", skill="apply rule", topic=topic,
                  solution=f"Carbons = {n} + {b1} + {b2} = {C}, so H = 2 × {C} + 2 = {H}.", shortcut="Total carbons first, then 2x + 2.", recompute="2 * data['C'] + 2"),
        text_q(rng, f"The code {_code(m, [(3, long)])} breaks rule 1 because", f"the longest chain has {reach} carbon atoms, not {m}.", [("a branch cannot be attached to carbon 3.", "position 3 is allowed; the length is the problem"), ("branches must be one carbon long.", "the text allows any length"), ("the main chain is numbered from the wrong end.", "that is rule 2, not rule 1")], skill="apply rule", topic=topic,
               solution=f"From the tip of the branch through carbon 3 to the far end there are {reach} carbons, more than {m}.", shortcut="Add the branch to the longer arm of the main chain.", recompute="data['over'][2] + max(data['over'][1], data['over'][0] - data['over'][1] + 1)"),
        text_q(rng, f"A student writes {_code(n, mirror(n, br))}, which breaks rule 2. The correct code for the same molecule is", key, [w for w in rng.sample(near, len(near)) if w[0] not in same][:3], skill="apply rule", topic=topic,
               solution=f"Number from the other end: position p becomes {n + 1} – p, which gives {key}.", shortcut="Mirror the positions: p becomes n + 1 – p. Branch lengths do not change.")])


def fragments(length, cuts, circular=False):
    cuts = sorted(cuts); inner = [b - a for a, b in zip(cuts, cuts[1:])]
    return sorted(inner + ([length - cuts[-1] + cuts[0]] if circular else [cuts[0], length - cuts[-1]]), reverse=True)


def restriction_map(rng, out, style):
    topic = "biology – molecular biology"; join = lambda sizes: ", ".join(map(str, sizes)) + " kb"
    while True:
        L = rng.choice([20, 24, 30, 36, 40]); sites = sorted(rng.sample(range(2, L - 1), rng.choice([3, 4]))); P = sorted(rng.sample(sites, 2)); Q = [s for s in sites if s not in P]
        every, onlyP, ring = fragments(L, sites), fragments(L, P), fragments(L, P, True)
        options = {join(ring), join(onlyP), join(sorted([P[0], L - P[0]], reverse=True)), join(sorted([P[1], L - P[1]], reverse=True))}
        if len(set(every)) == len(every) and min(every) >= 2 and len(options) == 4 and onlyP[0] - every[0] >= 3 and every[0] - every[1] >= 2 and abs(sites[-1] - every[0]) >= 3 and abs(L - every[0] - every[0]) >= 3:
            break
    show = lambda x: ", ".join(map(str, x)); k = len(sites)
    text = (f"A map code describes where restriction enzymes cut a DNA molecule. L{L}[P: 5, 9] means a linear molecule of {L} kilobases (kb) that enzyme P cuts 5 kb and 9 kb from the left end. "
            f"A code that starts with O describes a circular molecule, measured from a fixed starting point. Each enzyme cuts at all of its sites. A sample has the code L{L}[P: {show(P)}; Q: {show(Q)}].")
    return Unit("rule_system", "A code for restriction maps", topic, text, data={"L": L, "P": P, "Q": Q}, style=style, questions=[
        numeric_q("How many fragments form when the sample is cut with both enzymes?", k + 1, [(k, "gives the number of cuts, which is correct only for a circle"), (k + 2, "counts one piece too many"), (len(P) + 1, "uses enzyme P only"), (2 * k, "gives each cut its own two pieces")], 0, "", skill="apply rule", topic=topic,
                  solution=f"{k} cuts in a linear molecule give {k} + 1 = {k + 1} fragments.", shortcut="Cutting a string: one more piece than cuts.", recompute="len(data['P'] + data['Q']) + 1"),
        numeric_q("The longest fragment after cutting the sample with both enzymes is", every[0], [(onlyP[0], "uses enzyme P only"), (every[1], "gives the second longest fragment"), (sites[-1], "gives the position of the last cut"), (L - every[0], "gives the length of all the other fragments together"), (L, "gives the length of the uncut molecule"),
             (every[-1], "gives the shortest fragment")], 0, "kb", skill="apply rule", topic=topic,
                  solution=f"Cuts at {show(sites)} give fragments of {join(every)}.", shortcut="Put all cuts in order, then take differences, including both ends.", recompute="max(np.diff(sorted([0, data['L']] + data['P'] + data['Q'])))"),
        text_q(rng, f"The ends of an identical molecule are joined, which gives O{L}[P: {show(P)}; Q: {show(Q)}]. Cutting it with P alone gives fragments of", join(ring), [(join(onlyP), "is the result for the linear molecule"), (join(sorted([P[0], L - P[0]], reverse=True)), "makes one cut only"), (join(sorted([P[1], L - P[1]], reverse=True)), "makes one cut only")], skill="apply rule", topic=topic,
               solution=f"The piece between the cuts is {P[1]} – {P[0]} = {P[1] - P[0]} kb, and the rest of the circle is {L} – {P[1] - P[0]} = {L - P[1] + P[0]} kb.", shortcut="On a circle, two cuts give two pieces that add up to the whole.")])


def shell_rules(rng, out, style):
    topic = "chemistry – atomic structure"; extra, spins = rng.choice([(0, 3), (0, 4), (1, 2), (1, 3)])
    top = lambda n: n - 1 + extra; orbitals = lambda n: sum(2 * l + 1 for l in range(top(n) + 1)); room = lambda n: orbitals(n) * spins
    limit = "n – 1" if not extra else "n"; n = rng.choice([2, 3]); l = top(n)
    text = (f"In an imaginary universe, electrons in atoms obey these rules. The shell number n is 1, 2, 3, … . For each n, l can be any whole number from 0 to {limit}. For each l, m can be any whole number from –l to +l. "
            f"Each combination of n, l and m is one orbital, and one orbital can hold up to {spins} electrons. Shells fill completely in order of n. In our universe l runs from 0 to n – 1 and an orbital holds 2 electrons.")
    minus = lambda x: f"–{-x}" if x < 0 else f"{x}"; sets = lambda *t: f"n = {t[0]}, l = {t[1]}, m = {minus(t[2])}"
    ours = 2 * n * n; total = room(1) + room(2)
    return Unit("rule_system", "Electron shells in another universe", topic, text, data={"extra": extra, "spins": spins, "n": n}, style=style, questions=[
        numeric_q(f"The largest number of electrons that the shell n = {n} can hold is", room(n), [(ours, "is the value in our universe"), (orbitals(n), "gives the number of orbitals, not electrons"), ((2 * l + 1) * spins, f"counts only the orbitals with l = {l}"), (orbitals(n) * 2, "puts 2 electrons in each orbital"), (n * n * spins, "uses our rule for l"),
             (sum(map(room, range(1, n + 1))), "adds the inner shells as well"), (2 * room(n), "counts each orbital twice"), (room(n + 1), f"uses the shell n = {n + 1}")], 0, "", skill="apply rule", topic=topic,
                  solution=f"l = 0 to {l} gives {' + '.join(str(2 * j + 1) for j in range(l + 1))} = {orbitals(n)} orbitals, and {orbitals(n)} × {spins} = {room(n)}.", shortcut="Count orbitals first (1 + 3 + 5 …), then multiply.", recompute="data['spins'] * (data['n'] + data['extra']) ** 2"),
        text_q(rng, "Which set of values is allowed in this universe?", sets(n, l, rng.choice([-l, l])), [(sets(n, l + 1, 0), f"l cannot be greater than {l} when n = {n}"), (sets(n, 1, 2), "m cannot be greater than l"), (sets(1, top(1), -(top(1) + 1)), "m cannot be less than –l")], skill="apply rule", topic=topic,
               solution=f"For n = {n}, l can be up to {l}, and m runs from –{l} to +{l}.", shortcut="Check l against n first, then m against l."),
        numeric_q("An element is unreactive when its outermost shell is full. The second unreactive element has an atomic number of", total, [(10, "is the value in our universe (neon)"), (room(2), "counts the second shell only"), (room(1), "is the first unreactive element"), (2 * room(2), "doubles the second shell"),
             (room(3), "counts the third shell only"), (total + room(3), "counts three shells")], 0, "", skill="apply rule", topic=topic,
                  solution=f"Shell 1 holds {room(1)} and shell 2 holds {room(2)}: {room(1)} + {room(2)} = {total} electrons, so {total} protons.", shortcut="Atomic number = all electrons, not only the outer shell.", recompute="data['spins'] * ((1 + data['extra']) ** 2 + (2 + data['extra']) ** 2)")])


def fatty_acid_code(rng, out, style):
    topic = "chemistry – organic structure"; code = lambda c, at: f"C{c}:{len(at)}({','.join(map(str, at))})"
    while True:
        C, D, omega = rng.choice([16, 18, 20, 22]), rng.choice([2, 3, 4]), rng.choice([3, 6, 7]); at = [C - omega - 3 * i for i in range(D)][::-1]
        if at[0] >= 4:
            break
    other = lambda w, c, d: [c - w - 3 * i for i in range(d)][::-1]
    lure = code(20, [omega, omega + 3])  # has the wanted number in it, but counted from the wrong end
    text = ("A code for straight-chain fatty acids gives the number of carbon atoms, the number of C=C double bonds and their positions. In C18:2(9,12) there are 18 carbons and two double bonds, which start at carbons 9 and 12. Carbon 1 is the carbon of the COOH group. "
            "Biologists also count from the other end (the CH₃ carbon is ω-1): an ω-k fatty acid has its last double bond starting k carbons from the CH₃ end, so C18:2(9,12) is ω-6. A fatty acid with no double bonds has the formula CₙH₂ₙO₂.")
    H = 2 * C - 2 * D; moles = rng.choice([0.10, 0.20]); mass = D * moles * 254
    wrong = [(w, c, d) for w, c, d in ((9, 18, 2), (5, 20, 2), (4, 16, 2), (8, 22, 3))]; rng.shuffle(wrong)
    pool = [
        numeric_q(f"How many hydrogen atoms are in one molecule of {code(C, at)}?", H, [(2 * C, "ignores the double bonds"), (2 * C - 4 * D, "removes four H for each double bond"), (C, "gives the number of carbon atoms"), (4 * C, "gives four H to every carbon"),
             (3 * C, "gives three H to every carbon"), (C - D, "takes one H from each carbon of a double bond and starts from n")], 0, "", skill="apply rule", topic=topic,
                  solution=f"Each double bond removes two H: 2 × {C} – 2 × {D} = {H}.", shortcut="Start from 2n and subtract 2 for each double bond.", recompute="2 * data['C'] - 2 * len(data['at'])"),
        text_q(rng, f"Which of these is an ω-{omega} fatty acid?", code(C, at), [(lure, f"has a double bond at carbon {omega} from the COOH end; it is ω-{20 - omega - 3}"), *((code(c, other(w, c, d)), f"is ω-{w}: {c} – {c - w} = {w}") for w, c, d in wrong[:2])], skill="apply rule", topic=topic,
               solution=f"Subtract the last position from the chain length: {C} – {at[-1]} = {omega}.", shortcut="ω number = carbons – last position."),
        text_q(rng, f"An enzyme lengthens {code(C, at)} by adding two carbons at the COOH end. The product is", code(C + 2, [p + 2 for p in at]), [(code(C + 2, at), "forgets that carbon 1 has moved"), (code(C + 2, [p - 2 for p in at]), "moves the numbers the wrong way"), (code(C + 2, [at[0] - 1, *(p + 2 for p in at)]), "adds a double bond as well")], skill="apply rule", topic=topic,
               solution=f"The new carbons become 1 and 2, so every position goes up by 2. The ω number is still {omega}.", shortcut="Adding at the numbered end shifts every number; the ω end does not change."),
        numeric_q(f"One I₂ molecule (254 g mol⁻¹) adds across each C=C bond. The mass of iodine that reacts with {moles:.2f} mol of {code(C, at)} is closest to", mass, [(mass / D, "allows for one double bond only"), (mass * (D + 1) / D, "counts the C=O bond as well"), (mass / 2, "uses the mass of one iodine atom"), (mass * 10, "slips a power of ten"),
             (mass * 2, "adds one I₂ to each carbon of the double bonds"), (mass / 10, "slips a power of ten")], 1, "g", skill="unit conversion", topic=topic,
                  solution=f"{D} × {moles:.2f} mol × 254 g mol⁻¹ = {mass:.1f} g.", shortcut="Moles of I₂ = moles of acid × number of double bonds.", recompute=f"len(data['at']) * {moles} * 254")]
    return Unit("rule_system", "A code for fatty acids", topic, text, data={"C": C, "at": at, "omega": omega}, style=style, questions=rng.sample(pool, 3))


RULES = {f.__name__: f for f in (alkane_code, restriction_map, shell_rules, fatty_acid_code)}


def gen_rule_system(rng, out, style, variant=None):
    return RULES[variant or rng.choice(list(RULES))](rng, out, style)


# ---- phase changes ----

MATTER = "chemistry – states of matter"


def pressure_temperature(rng, out, style):
    Tt, Pt, Tc, Pc = rng.choice([160, 180, 200, 220, 240]), rng.choice([10, 20, 50, 200, 500]), rng.choice([90, 110, 130]), rng.choice([3000, 4000, 6000, 8000]); Tc += Tt
    lean = rng.choice([1, -1]) * rng.uniform(8, 14)  # kelvin by which the melting line has moved at the top of the figure
    warm, cold = np.linspace(Tt, Tc, 100), np.linspace(Tt - 45, Tt, 60); high = np.geomspace(Pt, 1e5, 80)
    fig, ax = new_fig()
    ax.plot(warm, Pt * (Pc / Pt) ** ((warm - Tt) / (Tc - Tt)), **series(0)); ax.plot(cold, Pt * np.exp(4.5 * (cold - Tt) / 45), **series(0)); ax.plot(Tt + lean * (high - Pt) / 1e5, high, **series(0))
    ax.set_yscale("log"); ax.set_ylim(1, 1e5); ax.set_xlim(Tt - 45, Tc + 60); ax.plot([Tt, Tc], [Pt, Pc], "ko", ms=3.5)
    ax.annotate(f"triple point\n({Tt} K, {Pt} kPa)", (Tt, Pt), xytext=(7, -20), textcoords="offset points", fontsize=7.5)
    ax.annotate(f"critical point\n({Tc} K, {Pc} kPa)", (Tc, Pc), xytext=(0, 6), textcoords="offset points", fontsize=7.5, ha="center")
    ax.text(Tt - 36, 3000, "solid", fontsize=8.5); ax.text(Tt + 22, 3000, "liquid", fontsize=8.5); ax.text(Tc + 10, 60, "gas", fontsize=8.5)
    axis_titles(ax, "temperature (K)", "pressure (kPa)")
    path = os.path.join(out, "figure1.png"); issues = save(fig, path, "Figure 1")
    low, mid = f"{Pt / 5:g}", next(p for p in (100, 500, 1000) if p >= 2 * Pt); right = lean > 0; hot, between = Tc + 15, Tt + 35
    q = lambda stem, key, wrongs, solution, shortcut, skill="apply rule": text_q(rng, stem, key, wrongs, skill=skill, topic=MATTER, solution=solution, shortcut=shortcut)
    heat = {"sublime directly to a gas.": f"happens only below {Pt} kPa", "melt and then boil.": f"needs a pressure above {Pt} kPa", "melt but never boil.": f"happens only above {Pc} kPa", "remain solid at all temperatures.": "every horizontal line leaves the solid region"}
    warmed = lambda p, key, solution: q(f"Solid R is warmed slowly at a constant pressure of {p} kPa. It will", key, [(k, w) for k, w in heat.items() if k != key], solution, "Draw a horizontal line at that pressure and see which boundaries it crosses.", "read-off")
    pool = {"warming": rng.choice([warmed(low, "sublime directly to a gas.", f"{low} kPa is below the triple point, so the line crosses only the solid–gas boundary."), warmed(mid, "melt and then boil.", f"{mid} kPa is between the triple point and the critical point, so the line crosses two boundaries.")]),
            "melting": q("According to Figure 1, as the pressure on R increases, its melting temperature", "increases slightly." if right else "decreases slightly.", [("decreases slightly." if right else "increases slightly.", "reads the solid–liquid line the wrong way"), ("does not change.", "the solid–liquid line is not exactly vertical"), ("rises and then falls.", "the line leans the same way all the way up")],
                         f"The solid–liquid line leans {'right' if right else 'left'} as the pressure rises.", "Follow the solid–liquid line upwards.", "trend/compare"),
            "density": q("High pressure favours the denser phase. What does Figure 1 suggest about solid R and liquid R?", f"The {'solid' if right else 'liquid'} is denser.", [(f"The {'liquid' if right else 'solid'} is denser.", "would make the line lean the other way"), ("They have the same density.", "would make the line vertical"), ("Neither is denser than the gas.", "the gas is at the lowest pressures, so it is the least dense")],
                         f"At a fixed temperature just {'above' if right else 'below'} {Tt} K, raising the pressure turns {'liquid into solid' if right else 'solid into liquid'}.", "Move straight up across the solid–liquid line: the phase you reach is denser.", "inference/assumption"),
            "supercritical": q(f"At {Pc * 2} kPa and {hot} K, R is", "a supercritical fluid.", [("a liquid.", "no separate liquid exists above the critical temperature"), ("a solid.", "the point is far to the right of the solid region"), ("a mixture of liquid and gas.", "needs a point on the liquid–gas line")], f"{hot} K is above {Tc} K and {Pc * 2} kPa is above {Pc} kPa.", "Compare both values with the critical point."),
            "compress": q(f"R gas at {between} K is compressed slowly at constant temperature, starting from 1 kPa. It will first", "condense to a liquid.", [("turn directly into a solid.", f"happens only below {Tt} K"), ("become a supercritical fluid.", f"needs a temperature above {Tc} K"), ("stay a gas at any pressure.", "the vertical line crosses the liquid–gas boundary")], f"{between} K is between {Tt} K and {Tc} K, so a vertical line crosses the liquid–gas boundary.", "Constant temperature is a vertical line."),
            "three phases": q("At which conditions can solid, liquid and gaseous R exist together at equilibrium?", f"{Tt} K and {Pt} kPa only", [(f"{Tc} K and {Pc} kPa only", "is the critical point, where liquid and gas become the same"), (f"any point on the solid–liquid line", "only two phases exist there"), (f"{Tt} K at any pressure", "both values are fixed at the triple point")], "The three boundary lines meet at the triple point only.", "Three phases need the point where three lines meet.", "read-off")}
    return Unit("phase_diagram", "Phase diagram of a refrigerant", MATTER, "Figure 1 is the phase diagram of compound R, a possible refrigerant. The pressure axis is logarithmic. Atmospheric pressure is about 100 kPa.", figures=[(path, "Figure 1")],
                data={"Tt": Tt, "Pt": Pt, "Tc": Tc, "Pc": Pc, "lean": lean}, render_issues=issues, style=style, questions=[pool[k] for k in rng.sample(list(pool), 3)])


def heating_curve(rng, out, style):
    mass, power = rng.choice([(0.50, 200), (0.50, 250), (0.40, 200)]); Tm, Tb = rng.choice([(20, 80), (-10, 60), (30, 90), (10, 70)]); start = Tm - 40
    t = [0, 3, 3 + rng.choice([5, 6, 7])]; t += [t[2] + rng.choice([4, 5, 6])]; t += [t[3] + rng.choice([10, 12, 14])]; t += [t[4] + 2]
    T = [start, Tm, Tm, Tb, Tb, Tb + 35]
    fig, ax = new_fig(3.8, 2.6); ax.plot(t, T, **series(0)); ax.set_xlim(0, math.ceil(t[-1] / 5) * 5); ax.set_ylim(math.floor(start / 20) * 20, math.ceil(T[-1] / 20) * 20 + 10); ax.set_xticks(range(0, math.ceil(t[-1] / 5) * 5 + 1, 5)); ax.set_xticks(range(0, math.ceil(t[-1] / 5) * 5 + 1), minor=True)
    axis_titles(ax, "time (min)", "temperature (°C)"); path = os.path.join(out, "figure1.png"); issues = save(fig, path, "Figure 1")
    J = lambda a, b: power * 60 * (b - a) / 1000; fusion, boil, liquid = J(t[1], t[2]) / mass, J(t[3], t[4]) / mass, J(t[2], t[3]) / (mass * (Tb - Tm))
    n = lambda stem, value, wrongs, dp, unit, solution, shortcut, recompute: numeric_q(stem, value, wrongs, dp, unit, skill="rearrange formula", topic=MATTER, solution=solution, shortcut=shortcut, recompute=recompute)
    q = lambda stem, key, wrongs, solution, shortcut: text_q(rng, stem, key, wrongs, skill="inference/assumption", topic=MATTER, solution=solution, shortcut=shortcut)
    pool = [
        n("The specific latent heat of fusion of W is closest to", fusion, [(J(0, t[2]) / mass, "includes the time spent warming the solid"), (boil, "uses the longer flat section, which is boiling"), (fusion * mass, "forgets to divide by the mass"), (fusion / 60, "leaves the time in minutes"),
             (J(0, t[1]) / mass, "uses the time spent warming the solid"), (fusion / mass, "divides by the mass twice")], 0, "kJ kg⁻¹",
          f"Melting takes {t[2] - t[1]} min = {(t[2] - t[1]) * 60} s. Energy = {power} W × {(t[2] - t[1]) * 60} s = {J(t[1], t[2]):g} kJ. Divide by {mass:.2f} kg: {fusion:.0f} kJ kg⁻¹.", "First flat section × power ÷ mass.", "data['power'] * 60 * (data['t'][2] - data['t'][1]) / 1000 / data['mass']"),
        n("The specific heat capacity of liquid W is closest to", liquid, [(liquid * mass, "forgets to divide by the mass"), (J(t[1], t[3]) / (mass * (Tb - Tm)), "includes the time spent melting"), (J(t[2], t[3]) / mass / Tb, "uses the boiling point, not the temperature change"), (liquid / mass, "divides by the mass twice"),
             (J(t[3], t[4]) / (mass * (Tb - Tm)), "uses the time spent boiling"), (J(0, t[1]) / (mass * 40), "gives the value for the solid"), (liquid / 2, "loses a factor of two")], 1, "kJ kg⁻¹ K⁻¹",
          f"The liquid warms by {Tb - Tm} K in {t[3] - t[2]} min. {J(t[2], t[3]):g} kJ ÷ ({mass:.2f} kg × {Tb - Tm} K) = {liquid:.1f} kJ kg⁻¹ K⁻¹.", "Use only the sloping section between the two flat ones.", "data['power'] * 60 * (data['t'][3] - data['t'][2]) / 1000 / (data['mass'] * (data['Tb'] - data['Tm']))"),
        q("While W is boiling, the energy supplied is used mainly to", "separate the particles from each other.", [("make the particles move faster on average.", "the temperature is constant, so the mean kinetic energy is too"), ("break the bonds inside each molecule.", "boiling leaves the molecules intact"), ("warm the gas that has formed.", "the gas stays at the boiling point until the liquid has gone")], "Constant temperature means constant mean kinetic energy, so the energy goes into overcoming attractions.", "Flat line: potential energy changes, not kinetic."),
        q("The experiment is repeated with a heater of twice the power. Which change is expected?", "Both flat sections are half as long, at the same temperatures.", [("Both flat sections are at higher temperatures.", "melting and boiling points do not depend on power"), ("The flat sections disappear.", "the latent heat must still be supplied"), ("Both flat sections are the same length, but the slopes are steeper.", "all stages become twice as fast")], "The same energy is needed for each stage, and it arrives in half of the time.", "Power changes the time axis only."),
        q("The boiling section is longer than the melting section. The best explanation is that", "boiling separates the particles almost completely.", [("the liquid has a higher temperature than the solid.", "temperature does not set the latent heat"), ("the heater supplies less power at high temperature.", "the power is constant"), ("the gas has a greater mass than the liquid.", "the mass does not change")], "Melting only loosens the particles, but boiling must overcome nearly all of the attraction between them.", "Longer flat section = larger latent heat.")]
    return Unit("phase_diagram", "Heating curve of substance W", MATTER, f"A {mass:.2f} kg sample of a pure solid, W, is heated in an insulated container by a {power} W heater at constant pressure. Figure 1 shows its temperature. Assume that all of the energy goes into W.", figures=[(path, "Figure 1")],
                data={"mass": mass, "power": power, "t": t, "Tm": Tm, "Tb": Tb}, render_issues=issues, style=style, questions=rng.sample(pool[:2], rng.choice([1, 2])) + rng.sample(pool[2:], 2))


def eutectic(rng, out, style):
    a, b = rng.choice([("X", "Y"), ("M", "N")]); Ta, Tb = rng.choice([(320, 280), (300, 270), (340, 300)]); xe, Te = rng.choice([50, 60]), rng.choice([160, 180])
    x0 = rng.choice([20, 30]); left = lambda x: Ta + (Te - Ta) * x / xe; start = left(x0)
    T1 = Te + (start - Te) * rng.choice([0.4, 0.5]); T1 = round(T1 / 10) * 10; xl = (Ta - T1) * xe / (Ta - Te); fraction = 100 * x0 / xl
    fig, ax = new_fig(3.8, 2.7); ax.plot([0, xe, 100], [Ta, Te, Tb], **series(0)); ax.plot([0, 100], [Te, Te], **series(0))
    ax.set_xlim(0, 100); ax.set_ylim(100, Ta + 40); ax.set_yticks(range(100, Ta + 41, 20 if Ta < 300 else 40)); ax.set_xticks(range(0, 101, 10))
    ax.text(xe, (Ta + Te) / 2 + 25, "liquid", ha="center", fontsize=8.5); ax.text(4, Te + 14, f"liquid + solid {a}", fontsize=7.5); ax.text(98, Te + 7, f"liquid +\nsolid {b}", fontsize=7.5, ha="right"); ax.text(50, (100 + Te) / 2, f"solid {a} + solid {b}", ha="center", va="center", fontsize=8.5)
    axis_titles(ax, f"mass of {b} (%)", "temperature (°C)"); path = os.path.join(out, "figure1.png"); issues = save(fig, path, "Figure 1")
    n = lambda stem, value, wrongs, unit, skill, solution, shortcut, recompute: numeric_q(stem, value, wrongs, 0, unit, skill=skill, topic=MATTER, solution=solution, shortcut=shortcut, recompute=recompute)
    q = lambda stem, key, wrongs, solution, shortcut: text_q(rng, stem, key, wrongs, skill="apply rule", topic=MATTER, solution=solution, shortcut=shortcut)
    pool = [
        n(f"A liquid mixture with {x0} % {b} is cooled slowly. Solid first appears at a temperature closest to", start, [(Te, "is the temperature at which the last liquid freezes"), (Ta, f"is the melting point of pure {a}"), (Tb + (Te - Tb) * x0 / (100 - xe), f"reads the composition as {x0} % {a}"), (Te - (start - Te) / 2, "is below the region where any liquid exists"),
             (left(x0 - 10), f"reads the line one gridline too far left"), (left(x0 / 2), "reads the line at half of the percentage"), (left(x0 + 10), "reads the line one gridline too far right"), ((start + Te) / 2, "reads halfway down to the horizontal line")], "°C", "read-off",
          f"Go up from {x0} % to the sloping line: {start:.0f} °C.", "The upper line shows where freezing starts.", f"data['Ta'] + (data['Te'] - data['Ta']) * {x0} / data['xe']"),
        n(f"A mixture with {x0} % {b} is held at {T1} °C until nothing more changes. The liquid that remains contains a percentage of {b} closest to", xl, [(x0, "is the composition of the whole mixture"), (xe + (100 - xe) * (Tb - T1) / (Tb - Te) if T1 < Tb else 100, f"reads the line on the {b} side"), (100 - xl, f"gives the percentage of {a}"), (xl / 2, "reads halfway to the line"),
             (xe, "is the composition of the mixture with the lowest melting point")], "%", "read-off",
          f"Go across from {T1} °C to the sloping line on the {a} side: {xl:.0f} % {b}.", "Move horizontally to the liquid line.", f"(data['Ta'] - {T1}) * data['xe'] / (data['Ta'] - data['Te'])"),
        n(f"A mixture with {x0} % {b} is held at {T1} °C until nothing more changes. The solid is pure {a}. The percentage of the total mass that is liquid is closest to", fraction, [(100 - fraction, "gives the percentage that is solid"), (xl, f"gives the percentage of {b} in the liquid"), (x0, f"gives the percentage of {b} in the whole mixture"), (100, "ignores the solid"),
             (100 * x0 / xe, "uses the mixture with the lowest melting point")], "%", "rearrange formula",
          f"All of the {b} is in the liquid. In 100 g of mixture there are {x0} g of {b}, and the liquid is {xl:.0f} % {b}, so its mass is {x0} / {xl / 100:.2f} = {fraction:.0f} g.", f"Conserve {b}: it is found only in the liquid.", f"100 * {x0} / ((data['Ta'] - {T1}) * data['xe'] / (data['Ta'] - data['Te']))"),
        q("Which mixture melts completely at the lowest temperature?", f"{xe} % {b}", [(f"{x0} % {b}", "the liquid line is higher here"), (f"100 % {b}", f"is pure {b}, which melts at {Tb} °C"), (f"{xe + 20} % {b}", "the liquid line is higher here")], f"The two sloping lines meet at their lowest point, {xe} % {b} and {Te} °C.", "Find the lowest point of the liquid region."),
        q(f"As a liquid with {x0} % {b} cools and solid forms, the percentage of {b} in the remaining liquid", "increases.", [("decreases.", f"would happen if solid {b} formed first"), ("stays the same.", f"happens only at {xe} % {b}"), ("falls to zero.", f"no {b} leaves the liquid at first")], f"Pure {a} freezes out first, so the liquid becomes richer in {b} until it reaches {xe} %.", "Ask what is being removed from the liquid."),
        q(f"A sample of {a} containing a little {b} is compared with pure {a}. On heating, the impure sample", "starts to melt at a lower temperature.", [("starts to melt at a higher temperature.", f"the lines fall from the melting point of pure {a}"), ("melts sharply at one temperature.", "only the pure substance and the lowest-melting mixture do so"), ("never melts completely.", "above the sloping line it is all liquid")], f"The impure sample starts to melt at {Te} °C and finishes just below {Ta} °C.", "Impurities lower and widen the melting range.")]
    return Unit("phase_diagram", "Melting of a two-component mixture", MATTER, f"Figure 1 shows which phases are present in mixtures of two substances, {a} and {b}, at constant pressure. The solids do not dissolve in each other, so each solid that forms is pure.", figures=[(path, "Figure 1")],
                data={"Ta": Ta, "Tb": Tb, "Te": Te, "xe": xe}, render_issues=issues, style=style, questions=[pool[0]] + [rng.choice(pool[1:3])] + rng.sample(pool[3:], rng.choice([1, 2])))


PHASE = {f.__name__: f for f in (pressure_temperature, heating_curve, eutectic)}


def gen_phase_diagram(rng, out, style, variant=None):
    setup(style)
    return PHASE[variant or rng.choice(list(PHASE))](rng, out, style)
