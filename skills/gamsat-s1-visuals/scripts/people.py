"""Pen strokes and people for cartoon.py. A person is drawn facing right in local units (feet at y = 0, about 3.9 tall),
then scaled, mirrored and moved into the panel."""
import math, random
import matplotlib.patches as mp
import numpy as np

LW = 1.5
INK = "black"
PT = 1 / 26  # one point of line width in panel units
rng = random.Random(0)


def _curve(pts, smooth, closed):
    """Dense points along pts: a Catmull-Rom curve (repeat a point for a sharp corner) or straight segments."""
    p = [np.array(q, float) for q in pts]
    if closed:
        p = p + p[:1]
    out = [p[0]]
    for i in range(len(p) - 1):
        b, c = p[i], p[i + 1]
        length = math.hypot(*(c - b))
        if length < 1e-9:
            continue
        a = p[i - 1] if i else p[-2] if closed else b
        d = p[i + 2] if i + 2 < len(p) else p[1] if closed else c
        for t in np.linspace(0, 1, max(3, int(length / 0.06)) + 1)[1:]:
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t**2 + (3 * b - a - 3 * c + d) * t**3) if smooth else b + (c - b) * t)
    return np.array(out)


def _wobble(p, amp=0.011):
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    a, b, c, e = (rng.uniform(0, 6.28) for _ in range(4))
    return p + amp * np.c_[np.sin(d * 3.1 + a) + 0.5 * np.sin(d * 8 + b), np.sin(d * 3.6 + c) + 0.5 * np.sin(d * 7 + e)], d


def _ink(ax, p, d, w, color, taper, z):
    """Fill the outline of a nib moving along p: wider across the nib, thinner at the ends of an open stroke."""
    g = np.gradient(p, axis=0)
    g /= np.maximum(np.hypot(*g.T), 1e-9)[:, None]
    width = w * PT * (0.72 + 0.5 * np.abs(g[:, 0] * 0.55 - g[:, 1] * 0.83))
    if taper:
        width = width * np.clip(0.35 + np.minimum(d, d[-1] - d) / max(min(0.3 * d[-1], 0.5), 1e-9), 0, 1)
    n = np.c_[-g[:, 1], g[:, 0]] * width[:, None] / 2
    ax.add_patch(mp.Polygon(np.r_[p + n, (p - n)[::-1]], closed=True, fc=color, ec="none", lw=0, zorder=z))


def stroke(ax, pts, w=LW, color=INK, smooth=True, z=4):
    """An open brush line through pts."""
    ax_pts, d = _wobble(_curve(pts, smooth, False))
    _ink(ax, ax_pts, d, w, color, True, z)


def shape(ax, pts, fill="white", w=LW, edge=INK, smooth=True, z=4, gid=None):
    """A closed outline that hides what is behind it. Returns the outline points (for hatch)."""
    p, d = _wobble(_curve(pts, smooth, True))
    ax.add_patch(mp.Polygon(p, closed=True, fc=fill, ec="none", lw=0, zorder=z, gid=gid))
    if w:
        _ink(ax, p, d, w, edge, False, z)
    return p


def hatch(ax, pts, angle=55, gap=0.14, w=0.7, color=INK, z=4):
    """Thin parallel strokes inside the closed outline pts."""
    p = np.asarray(pts, float)
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    u, v = p[:, 0] * c + p[:, 1] * s, -p[:, 0] * s + p[:, 1] * c
    u2, v2 = np.roll(u, -1), np.roll(v, -1)
    for level in np.arange(v.min() + gap / 2, v.max(), gap):
        level += rng.uniform(-0.15, 0.15) * gap
        hit = (v <= level) != (v2 <= level)
        cuts = np.sort(u[hit] + (level - v[hit]) / (v2 - v)[hit] * (u2 - u)[hit])
        for a, b in zip(cuts[::2], cuts[1::2]):
            a, b = a + 0.03, b - rng.uniform(0.03, 0.1)
            if b - a > 0.06:
                stroke(ax, [(a * c - level * s, a * s + level * c), (b * c - level * s, b * s + level * c)], w, color, z=z)


def tube(ax, pts, widths, fill="white", w=LW, z=4, cuff=True):
    """A sleeve or trouser leg: a filled band along pts, left open at its start so that it joins the body."""
    p = _curve(pts, True, False)
    g = np.gradient(p, axis=0)
    g /= np.maximum(np.hypot(*g.T), 1e-9)[:, None]
    half = np.interp(np.linspace(0, 1, len(p)), np.linspace(0, 1, len(widths)), widths) / 2
    n = np.c_[-g[:, 1], g[:, 0]] * half[:, None]
    a, b = p + n, p - n
    outline = np.r_[a, b[::-1]]
    ax.add_patch(mp.Polygon(outline, closed=True, fc=fill, ec="none", lw=0, zorder=z))
    edge = "white" if fill == INK else INK
    for side in (a, b) + (((a[-1], b[-1]),) if cuff else ()):
        stroke(ax, side[::3] if len(side) > 6 else side, w if edge == INK else 0.8, edge, z=z)
    return outline


def frame(ox, oy, k, f=1, turn=0):
    """Map local points (facing right) to panel points: turn (degrees, + lifts the nose), scale k, mirror if f = -1, move."""
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    return lambda *pts: [(ox + f * k * (x * c - y * s), oy + k * (x * s + y * c)) for x, y in pts]


# brow: heights of near outer, near inner, far inner, far outer ends · lid/low: how far the lids close (0–1)
# slant: + lowers the inner end of the upper lid · pupil: look direction · mouth: points in mouth half-widths
# tilt: head, + is chin up · drop: how far the shoulders sag · chest: how far the chest is pushed out
MOODS = {
    "neutral": dict(brow=(0, .03, .03, 0), lid=.2, mouth=[(-.75, 0), (0, -.04), (.75, .02)]),
    "smile": dict(brow=(.06, .14, .14, .06), lid=.05, low=.12, mouth=[(-1.1, .3), (-.6, -.12), (0, -.26), (.6, -.12), (1.1, .3)], creases=(0, 1)),
    "frown": dict(brow=(.1, -.12, -.12, .1), lid=.22, slant=.2, mouth=[(-.85, -.2), (-.4, .06), (.1, .1), (.5, .02), (.85, -.22)]),
    "smug": dict(brow=(-.04, -.06, .3, .32), lid=.5, low=.05, pupil=(.3, -.1), mouth=[(-.7, -.1), (-.1, -.14), (.5, .02), (1.05, .4)], creases=(1,), tilt=10, chest=.08),
    "worried": dict(brow=(-.1, .3, .34, -.04), lid=.04, slant=-.3, pupil=(.1, -.1), size=.8, mouth=[(-.7, -.14), (-.3, .1), (.1, -.08), (.4, .08), (.75, -.16)], tilt=-6, drop=.06),
}


def _eye(ax, F, cx, m, near, w):
    cy, rx, ry = .16, .2, .27
    lid, slant = m.get("lid", 0), m.get("slant", 0) * (1 if near else -1)
    top = lambda x: cy + ry * (1 - 2 * lid) - slant * ry * (x - cx) / rx
    cut = lambda x, y: (x, max(min(y, top(x)), cy - ry * (1 - 2 * m.get("low", 0))))
    ring = [(math.cos(t), math.sin(t)) for t in np.linspace(0, 2 * math.pi, 20, endpoint=False)]
    shape(ax, F(*(cut(cx + rx * a, cy + ry * b) for a, b in ring)), w=.75 * w)
    px, py = m.get("pupil", (.25, 0))
    k = .095 * m.get("size", 1)
    shape(ax, F(*(cut(cx + px * rx + k * a, cy + py * ry + 1.15 * k * b) for a, b in ring)), INK, w=0)
    if lid > .12 or slant:
        stroke(ax, F((cx - rx * 1.12, top(cx - rx) - .01), (cx, top(cx)), (cx + rx * 1.12, top(cx + rx) - .01)), 1.4 * w)


NOSES = {
    "round": [(.36, .1), (.62, .0), (1.0, .02), (1.28, -.16), (1.14, -.42), (.72, -.44), (.46, -.34)],
    "long": [(.38, .14), (.7, .0), (1.2, -.2), (1.52, -.42), (1.3, -.52), (.8, -.44), (.46, -.36)],
}
FACES = {
    "egg": [(0, 1.02), (-.62, .86), (-.95, .25), (-.82, -.4), (-.35, -.98), (.12, -1.18), (.5, -1.08), (.74, -.6), (.8, 0), (.6, .76)],
    "jaw": [(0, 1.0), (-.66, .84), (-.92, .2), (-.84, -.5), (-.5, -1.02), (.05, -1.22), (.62, -1.16), (.84, -.72), (.8, 0), (.62, .74)],
}


def _face(ax, F, m, look, wear, w):
    outline = shape(ax, F(*FACES[look["face"]]), w=1.1 * w, gid="head")
    _eye(ax, F, .66, m, False, w)
    _eye(ax, F, .2, m, True, w)
    nose = F(*NOSES[look["nose"]])
    ax.add_patch(mp.Polygon(_curve(nose, True, False), closed=True, fc="white", ec="none", lw=0, zorder=4))
    stroke(ax, nose, 1.15 * w)
    b = [h + .55 for h in m["brow"]]
    stroke(ax, F((-.06, b[0]), (.12, (b[0] + b[1]) / 2 + .05), (.38, b[1])), 1.9 * w)
    stroke(ax, F((.52, b[2]), (.7, (b[2] + b[3]) / 2 + .05), (.9, b[3])), 1.9 * w)
    M = lambda *pts: F(*((.36 + .4 * x, -.76 + .4 * y) for x, y in pts))
    stroke(ax, M(*m["mouth"]), 1.3 * w)
    for end in m.get("creases", ()):
        x, y = m["mouth"][-1 if end else 0]
        side = 1 if end else -1
        stroke(ax, M((x + side * .02, y + .2), (x + side * .2, y), (x + side * .04, y - .22)), .9 * w)
    shape(ax, F((-.34, .12), (-.52, .14), (-.58, -.08), (-.46, -.3), (-.32, -.22)), w=.9 * w)
    stroke(ax, F((-.38, .02), (-.48, -.04), (-.42, -.16)), .7 * w)
    if "glasses" in wear:
        for cx in (.7, .2):
            p = _curve(F(*((cx + .27 * math.cos(t), .15 + .32 * math.sin(t)) for t in np.linspace(0, 6.28, 14, endpoint=False))), True, True)
            _ink(ax, *_wobble(p), 1.1 * w, INK, False, 4)
        stroke(ax, F((-.07, .2), (-.4, .16)), 1.1 * w)
    return outline


def _hair(ax, F, style, w):
    if style == "short":
        shape(ax, F((-.5, -.1), (-.96, -.3), (-1.08, .3), (-.8, .95), (-.1, 1.26), (.5, 1.1), (.72, .74), (.72, .74), (.3, .8), (-.2, .66), (-.36, .4), (-.36, .1)), INK, w=w)
    elif style == "messy":
        for a, b in (((-.9, -.2), (-1.12, -.1)), ((-.92, .1), (-1.2, .3)), ((-.85, .4), (-1.12, .72)), ((-.7, .7), (-.86, 1.1)), ((-.42, .86), (-.46, 1.3)),
                     ((-.12, .96), (.0, 1.36)), ((.16, .98), (.42, 1.3)), ((.4, .9), (.74, 1.1)), ((-.55, .5), (-.8, .8)), ((-.6, .2), (-.86, .36)), ((-.2, .78), (-.3, 1.1)), ((.1, .8), (.2, 1.14))):
            mid = ((a[0] + b[0]) / 2 - .05, (a[1] + b[1]) / 2 + .05)
            stroke(ax, F(a, mid, b), 1.5 * w)


LOOKS = [dict(nose="round", face="egg", hair="messy"), dict(nose="long", face="jaw", hair="short")]


def _bend(a, b, upper, lower, side):
    """Elbow or knee for a limb from a to b; b is pulled in if it is out of reach."""
    a, b = np.array(a, float), np.array(b, float)
    d = math.hypot(*(b - a)); reach = (upper + lower) * .985
    if d > reach:
        b = a + (b - a) * reach / d; d = reach
    along = (upper**2 - lower**2 + d * d) / (2 * d)
    n = np.array([-(b - a)[1], (b - a)[0]]) / d
    return tuple(a + (b - a) * along / d + side * n * math.sqrt(max(upper**2 - along**2, 0))), tuple(b)


def _hand(ax, B, wrist, angle, kind, w, flip=1):
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    H = lambda *pts: B(*((wrist[0] + 1.15 * (x * c - flip * y * s), wrist[1] + 1.15 * (x * s + flip * y * c)) for x, y in pts))
    shape(ax, H((.02, .06), (.1, .2), (.2, .24), (.22, .14), (.16, .04)), w=w)
    if kind == "point":
        shape(ax, H((-.04, -.09), (.14, -.12), (.24, -.09), (.25, -.01), (.48, .02), (.48, .09), (.2, .1), (-.04, .08)), w=w)
        stroke(ax, H((.12, -.03), (.24, -.01)), .8 * w)
    else:
        shape(ax, H((-.04, -.09), (.12, -.13), (.32, -.11), (.38, -.02), (.32, .07), (.14, .1), (-.04, .08)), w=w)
        stroke(ax, H((.22, -.04), (.36, -.05)), .7 * w); stroke(ax, H((.22, .02), (.36, .02)), .7 * w)


# hip, shoulders and head centre, relative to a hip at (0, 0) for seated poses
POSES = {"stand": dict(hip=(0, 1.2), sh=(.02, 2.4), head=(.14, 3.24)),
         "sit": dict(hip=(0, 0), sh=(.02, 1.2), head=(.14, 2.04)),
         "slump": dict(hip=(.14, 0), sh=(.36, .92), head=(.8, 1.52), tilt=-13, hump=.3),
         "lean": dict(hip=(-.45, 1.2), sh=(.2, 2.26), head=(.6, 2.98), tilt=-4, hump=.06)}
SEATED = ("sit", "slump")


def person(ax, x, pose="stand", facing="right", mood="neutral", s=1.0, wear=(), arm="down", y0=1.0, name=None, arm2=None, look=0):
    """Returns the point just above the head (for speech-bubble tails)."""
    f = 1 if facing == "right" else -1
    m, q, lk = MOODS[mood], POSES[pose], LOOKS[look % len(LOOKS)]
    w = .45 + .6 * s
    B = frame(x, y0, s, f)
    sit = pose in SEATED
    base = .85 / s + .2 if sit else 0  # sit on a chair seat, which does not scale with the person
    add = lambda p, dx=0, dy=0: (p[0] + dx, p[1] + dy + base)
    drop = m.get("drop", 0)
    hip, sh, head = add(q["hip"]), add(q["sh"], dy=-drop), add(q["head"], dy=-drop)
    coat = "white coat" in wear
    top, legs = (INK if "dark coat" in wear else "white"), INK if coat else "white"

    def leg(dx, foot):
        start = (hip[0] + dx, hip[1] + .02)
        ankle = (foot[0], .12)
        knee, _ = _bend(start, ankle, .78, max(hip[1] - .1, .6), 1) if sit else (((start[0] + ankle[0]) / 2 + .04, (start[1] + ankle[1]) / 2), 0)
        path = B(start, (start[0] + .4, start[1] + .04), (knee[0], knee[1]), (knee[0] + .02, knee[1] - .25), ankle) if sit else B(start, knee, ankle)
        o = tube(ax, path, [.46 * s, .4 * s, .32 * s, .3 * s, .3 * s] if sit else [.46 * s, .36 * s, .3 * s], legs, w)
        shape(ax, B((foot[0] - .16, .0), (foot[0] - .16, .14), (foot[0] + .1, .2), (foot[0] + .42, .1), (foot[0] + .44, .0), (foot[0] + .44, .0), (foot[0] - .16, .0)), INK, w=w)
        return o

    def arm_(kind, near):
        a = (sh[0] + (-.2 if near else .34), sh[1] - .2)
        side, angle, hand, flip = -1, None, "open", 1
        if kind == "point": t = (a[0] + 1.05, a[1] + .22); hand = "point"
        elif kind == "up": t = (a[0] + .95, a[1] + .8)
        elif kind == "hold": t = (a[0] + .75, a[1] - .4); angle = 20
        elif kind == "reach": t = (a[0] + .85, (1.32 / s) if pose != "stand" else a[1] - .3); angle = -4; flip = -1
        elif sit: t = (hip[0] + .72, hip[1] + .3); angle = -15; flip = 1
        else: t = (a[0] + .06, a[1] - 1.14)
        elbow, wrist = _bend(a, t, .64, .6, side)
        if angle is None:
            angle = math.degrees(math.atan2(wrist[1] - elbow[1], wrist[0] - elbow[0]))
        _hand(ax, B, wrist, angle, hand, .9 * w, flip)
        tube(ax, B((a[0], a[1] + .06), ((a[0] + elbow[0]) / 2, (a[1] + elbow[1]) / 2), elbow, ((wrist[0] + elbow[0]) / 2, (wrist[1] + elbow[1]) / 2), wrist),
             [.36 * s, .32 * s, .29 * s, .25 * s, .22 * s], top, w)

    arm_(arm2 or "down", False)
    if sit:
        leg(.16, (hip[0] + 1.0, 0)); leg(-.04, (hip[0] + .8, 0))
    else:
        leg(.18, (hip[0] + .3, 0)); leg(-.18, (hip[0] - .26, 0))
    hump, bx = q.get("hump", 0), (hip[0] + sh[0]) / 2
    low = hip[1] - (.62 if coat and not sit else .08)
    tube(ax, B((sh[0] + .06, sh[1] - .05), ((sh[0] + head[0]) / 2 + .02, (sh[1] + head[1]) / 2 - .1), (head[0] - .06, head[1] - .4)), [.3 * s] * 3, "white", w, cuff=False)
    torso = shape(ax, B((hip[0] - .42, low), (hip[0] - .42, low), (hip[0] - .42 - hump * .4, hip[1] + .3), (bx - .42 - hump, (hip[1] + sh[1]) / 2 + .15),
                        (sh[0] - .44 - hump * .3, sh[1] - .22 - drop), (sh[0] - .14, sh[1] + .04), (sh[0] + .18, sh[1] + .03), (sh[0] + .44, sh[1] - .2 - drop),
                        (bx + .5, (hip[1] + sh[1]) / 2), (hip[0] + .5, hip[1] + .25), (hip[0] + .46, low), (hip[0] + .46, low)), top, w=1.1 * w)
    nk, mid = (sh[0] + .2, sh[1] + .02), (hip[0] + .3, hip[1] + .1)
    if "tie" in wear:
        dx, dy = mid[0] - nk[0], mid[1] - nk[1]
        at = lambda t, o: (nk[0] + dx * t + o, nk[1] + dy * t)
        shape(ax, B(at(.03, -.07), at(.03, .07), at(.12, .04), at(.62, .1), at(.75, 0), at(.62, -.1), at(.12, -.04)), INK, w=.6 * w, smooth=False)
    if coat:
        stroke(ax, B((sh[0] - .02, sh[1] + .04), (sh[0] + .02, sh[1] - .3), (sh[0] + .22, sh[1] - .62)), w); stroke(ax, B((sh[0] + .3, sh[1] + .02), (sh[0] + .36, sh[1] - .3), (sh[0] + .22, sh[1] - .62)), w)
        stroke(ax, B((sh[0] + .22, sh[1] - .62), mid, (hip[0] + .28, low)), w)
        tubing = B((sh[0] - .16, sh[1] + .04), (sh[0] - .12, sh[1] - .4), (sh[0] + .06, sh[1] - .74))
        stroke(ax, tubing, 1.6 * w); shape(ax, frame(*tubing[-1], .09 * s)(*((math.cos(t), math.sin(t)) for t in np.linspace(0, 6.28, 8, endpoint=False))), w=1.2 * w)
    else:
        stroke(ax, B((sh[0] - .06, sh[1] + .02), (sh[0] + .06, sh[1] - .12), nk, (sh[0] + .3, sh[1] - .1), (sh[0] + .36, sh[1] - .02)), .9 * w)
        if top == "white":
            hatch(ax, B((hip[0] - .4, low + .04), (hip[0] - .38 - hump * .4, hip[1] + .3), (bx - .38 - hump, (hip[1] + sh[1]) / 2 + .2), (bx - .14 - hump, (hip[1] + sh[1]) / 2), (hip[0] - .14, low + .04)), 35, .13 * s, .7 * w)
    F = frame(*B(head)[0], .62 * s, f, m.get("tilt", 0) + q.get("tilt", 0))
    _face(ax, F, m, lk, wear, w)
    _hair(ax, F, lk["hair"], w)
    arm_(arm, True)
    if name:
        ax.text(*B((0, hip[1] + .45))[0], name, ha="center", va="center", fontsize=7, fontweight="bold", family="DejaVu Sans", zorder=7,
                bbox=dict(fc="white", ec="none", pad=1))
    return F((-.05, 1.45))[0]
