"""Pen strokes and people for cartoon.py. A person is drawn facing right in local units (feet at y = 0, about 3.9 tall),
then scaled, mirrored and moved into the panel."""
import math, os, random
import matplotlib.patches as mp
import numpy as np
from matplotlib import font_manager

LW = 1.5
INK = "black"
PT = 1 / 26  # one point of line width in panel units
rng = random.Random(0)
font_manager.fontManager.addfont(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "fonts", "Kalam-Bold.ttf"))
LETTERS = ["Kalam", "DejaVu Sans"]  # hand lettering; the second font supplies any missing character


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
    "neutral": dict(brow=(.04, .08, .08, .04), lid=.1, mouth=[(-.75, 0), (0, -.04), (.75, .02)]),
    "smile": dict(brow=(.08, .16, .16, .08), lid=.03, low=.12, mouth=[(-1.1, .3), (-.6, -.12), (0, -.26), (.6, -.12), (1.1, .3)], creases=(0, 1)),
    "frown": dict(brow=(.1, -.1, -.1, .1), lid=.2, slant=.2, mouth=[(-.85, -.24), (-.4, .06), (.1, .12), (.5, .02), (.85, -.26)]),
    "worried": dict(brow=(-.06, .26, .28, 0), thick=.75, lid=.02, pupil=(.2, -.1), size=.75, mouth=[(-.75, -.2), (-.4, .1), (-.1, -.1), (.2, .12), (.5, -.08), (.8, -.2)], tilt=-5, drop=.05),
    "smug": dict(brow=(-.02, -.06, .32, .34), lid=.5, low=.05, pupil=(.35, -.12), mouth=[(-.6, -.12), (0, -.16), (.55, .02), (1.1, .42)], creases=(1,), tilt=11, chest=.12),
    "angry": dict(brow=(.24, -.2, -.2, .24), thick=1.4, lid=.24, slant=.45, size=.8, mouth=[(-.95, -.3), (-.6, .2), (0, .28), (.65, .2), (1.0, -.3), (.4, -.16), (-.4, -.16)], open="teeth", tilt=-5),
    "sad": dict(brow=(-.16, .2, .2, -.16), thick=.8, lid=.4, slant=-.4, pupil=(.1, -.5), mouth=[(-.75, -.34), (-.4, 0), (0, .1), (.4, 0), (.75, -.34)], tilt=-15, drop=.12),
    "tired": dict(brow=(-.04, .04, .04, -.04), thick=.8, lid=.76, pupil=(.2, -.6), bags=True, mouth=[(-.4, -.02), (-.2, .13), (.15, .13), (.35, -.02), (.12, -.2), (-.2, -.2)], open="dark", tilt=-10, drop=.14),
    "surprised": dict(brow=(.3, .38, .38, .3), lid=0, size=.7, pupil=(.15, 0), mouth=[(-.32, 0), (-.2, .28), (.12, .3), (.32, 0), (.14, -.42), (-.18, -.42)], open="dark", tilt=5),
    "bored": dict(brow=(.06, .06, .06, .06), lid=.5, pupil=(-.62, -.1), mouth=[(-.8, -.1), (-.2, -.06), (.4, -.02), (.7, -.14)], tilt=3, drop=.08),
}


def _eye(ax, F, cx, m, near, w):
    cy, rx, ry = .16, .2, .27
    lid, slant = m.get("lid", 0), m.get("slant", 0) * (1 if near else -1)
    top = lambda x: cy + ry * (1 - 2 * lid) - slant * ry * (x - cx) / rx
    cut = lambda x, y: (x, max(min(y, top(x)), cy - ry * (1 - 2 * m.get("low", 0))))
    ring = [(math.cos(t), math.sin(t)) for t in np.linspace(0, 2 * math.pi, 20, endpoint=False)]
    if lid > .3:  # the closed part of the lid stays visible, so heavy lids read as lids
        shape(ax, F(*((cx + rx * a, cy + ry * b) for a, b in ring)), w=.75 * w)
    shape(ax, F(*(cut(cx + rx * a, cy + ry * b) for a, b in ring)), w=.75 * w)
    px, py = m.get("pupil", (.25, 0))
    k = .095 * m.get("size", 1)
    shape(ax, F(*(cut(cx + px * rx + k * a, cy + py * ry + 1.15 * k * b) for a, b in ring)), INK, w=0)
    if lid > .12 or slant:
        stroke(ax, F((cx - rx * 1.12, top(cx - rx) - .01), (cx, top(cx)), (cx + rx * 1.12, top(cx + rx) - .01)), 1.4 * w)
    if m.get("bags"):
        for d in (.36, .46):
            stroke(ax, F((cx - rx, cy - d + .08), (cx, cy - d), (cx + rx, cy - d + .08)), .8 * w)


NOSES = {
    "round": [(.36, .1), (.62, .0), (1.0, .02), (1.28, -.16), (1.14, -.42), (.72, -.44), (.46, -.34)],
    "long": [(.38, .14), (.7, .0), (1.2, -.2), (1.52, -.42), (1.3, -.52), (.8, -.44), (.46, -.36)],
    "small": [(.42, .02), (.66, -.04), (1.02, -.1), (1.08, -.28), (.8, -.36), (.54, -.3)],
    "hooked": [(.36, .2), (.74, .16), (1.16, .0), (1.34, -.34), (1.2, -.54), (1.02, -.4), (.7, -.38), (.46, -.32)],
    "turned up": [(.42, .04), (.74, -.1), (1.14, .02), (1.3, -.08), (1.16, -.3), (.78, -.38), (.5, -.3)],
}
FACES = {
    "egg": [(0, 1.02), (-.62, .86), (-.95, .25), (-.82, -.4), (-.35, -.98), (.12, -1.18), (.5, -1.08), (.74, -.6), (.8, 0), (.6, .76)],
    "jaw": [(0, 1.0), (-.66, .84), (-.92, .2), (-.84, -.5), (-.5, -1.02), (.05, -1.22), (.62, -1.16), (.84, -.72), (.8, 0), (.62, .74)],
    "wide": [(0, .92), (-.66, .8), (-1.04, .2), (-1.1, -.46), (-.7, -1.02), (.0, -1.2), (.62, -1.12), (.92, -.7), (.84, 0), (.6, .72)],
    "narrow": [(0, 1.08), (-.56, .9), (-.84, .25), (-.72, -.45), (-.26, -1.08), (.2, -1.3), (.5, -1.16), (.7, -.6), (.78, 0), (.58, .78)],
}


def _face(ax, F, m, look, wear, w):
    p = shape(ax, F(*FACES[look["face"]]), w=1.1 * w, gid="head")
    next(a for a in reversed(ax.patches) if a.get_gid() == "head").face = F((.2, .16), (.66, .16), (.36, -.76))  # eyes and mouth, for check()
    if "beard" in wear:
        hatch(ax, shape(ax, F((-.62, -.1), (-.94, -.5), (-.66, -1.16), (.0, -1.55), (.56, -1.4), (.92, -.86), (.82, -.5), (.4, -.5), (-.1, -.52), (-.4, -.34)), w=w), 80, .07, .9 * w)
        shape(ax, F((-.1, -.72), (.35, -.54), (.8, -.7), (.78, -.9), (.35, -1.02), (-.08, -.92)), w=0)
    _eye(ax, F, .66, m, False, w)
    _eye(ax, F, .2, m, True, w)
    nose = F(*NOSES[look["nose"]])
    ax.add_patch(mp.Polygon(_curve(nose, True, False), closed=True, fc="white", ec="none", lw=0, zorder=4))
    stroke(ax, nose, 1.15 * w)
    b = [h + .55 for h in m["brow"]]
    thick = 1.9 * w * m.get("thick", 1)
    stroke(ax, F((-.06, b[0]), (.12, (b[0] + b[1]) / 2 + .05), (.38, b[1])), thick)
    stroke(ax, F((.52, b[2]), (.7, (b[2] + b[3]) / 2 + .05), (.9, b[3])), thick)
    M = lambda *pts: F(*((.36 + .4 * x, -.76 + .4 * y) for x, y in pts))
    if m.get("open"):
        shape(ax, M(*m["mouth"]), INK if m["open"] == "dark" else "white", w=1.2 * w)
        if m["open"] == "teeth":
            stroke(ax, M((-.75, .0), (0, .07), (.8, .0)), .8 * w)
            for x in (-.45, -.15, .15, .45):
                stroke(ax, M((x, .22), (x, -.14)), .7 * w)
    else:
        stroke(ax, M(*m["mouth"]), 1.3 * w)
    for end in m.get("creases", ()):
        x, y = m["mouth"][-1 if end else 0]
        side = 1 if end else -1
        stroke(ax, M((x + side * .02, y + .2), (x + side * .2, y), (x + side * .04, y - .22)), .9 * w)
    shape(ax, F((-.34, .12), (-.52, .14), (-.58, -.08), (-.46, -.3), (-.32, -.22)), w=.9 * w)
    stroke(ax, F((-.38, .02), (-.48, -.04), (-.42, -.16)), .7 * w)
    if look.get("old"):
        for y in (.8, .7):
            stroke(ax, F((.0, y), (.3, y + .05), (.6, y - .01)), .6 * w)
        stroke(ax, F((-.12, .2), (-.24, .28)), .6 * w); stroke(ax, F((-.12, .14), (-.26, .13)), .6 * w)
        stroke(ax, F((.02, -.36), (-.1, -.6), (-.08, -.8)), .7 * w)
    if "glasses" in wear:
        for cx in (.7, .2):
            q = _curve(F(*((cx + .27 * math.cos(t), .15 + .32 * math.sin(t)) for t in np.linspace(0, 6.28, 14, endpoint=False))), True, True)
            _ink(ax, *_wobble(q), 1.1 * w, INK, False, 4)
        stroke(ax, F((-.07, .2), (-.4, .16)), 1.1 * w)
    return p


def _hair_behind(ax, F, style, w):
    """Hair that falls behind the head and over the shoulders."""
    if style == "long":
        shape(ax, F((-.1, 1.2), (-.9, .95), (-1.16, .2), (-1.2, -.7), (-1.36, -1.5), (-.9, -1.62), (-.3, -1.5), (.1, -.9), (.3, .6)), INK, w=w)
    elif style == "bob":
        shape(ax, F((-.1, 1.2), (-.9, .95), (-1.2, .2), (-1.26, -.56), (-1.0, -.86), (-.5, -.8), (-.2, -.4), (.2, .6)), INK, w=w)
    elif style == "bun":
        hatch(ax, shape(ax, F((-.7, .9), (-1.0, 1.36), (-.7, 1.66), (-.28, 1.52), (-.24, 1.1)), w=w), 40, .07, .8 * w)


def _hair(ax, F, style, w):
    cap = [(-.5, -.1), (-.96, -.3), (-1.08, .3), (-.8, .95), (-.1, 1.26), (.5, 1.1), (.72, .74), (.72, .74), (.3, .8), (-.2, .66), (-.36, .4), (-.36, .1)]
    if style == "short":
        shape(ax, F(*cap), INK, w=w)
    elif style in ("long", "bob"):
        shape(ax, F((-.62, -.3), (-1.08, -.2), (-1.1, .4), (-.76, 1.02), (-.05, 1.24), (.52, 1.06), (.76, .66), (.76, .66), (.4, .84), (.0, .72), (-.36, .4), (-.6, .0)), INK, w=w)
        stroke(ax, F((-.9, .1), (-.72, .68), (-.2, 1.02)), .8 * w, "white")
    elif style == "bun":
        o = shape(ax, F(*cap), w=w)
        hatch(ax, o, 62, .08, .7 * w)
    elif style == "side":
        o = shape(ax, F((-.46, .02), (-.92, -.2), (-1.02, .35), (-.74, .96), (-.2, 1.2), (.3, 1.32), (.86, 1.02), (.8, .74), (.4, .84), (-.12, .8), (-.36, .5), (-.36, .2)), w=w)
        for k in range(5):
            stroke(ax, F((-.62 + .2 * k, .98 + .06 * k), (-.2 + .2 * k, 1.04 + .04 * k), (.1 + .16 * k, .86 + .02 * k)), .8 * w)
        hatch(ax, F((-.9, -.12), (-.98, .35), (-.8, .7), (-.5, .5), (-.46, .1)), 75, .07, .7 * w)
    elif style == "curly":
        for t in np.linspace(215, 35, 11):
            cx, cy, r = .98 * math.cos(math.radians(t)) - .06, .98 * math.sin(math.radians(t)) + .16, .27
            shape(ax, F(*((cx + r * math.cos(u), cy + r * math.sin(u)) for u in np.linspace(0, 6.28, 7, endpoint=False))), w=w)
            stroke(ax, F(*((cx + (.2 - .03 * k) * math.cos(1.3 * k), cy + (.2 - .03 * k) * math.sin(1.3 * k)) for k in range(6))), .8 * w)
    elif style == "quiff":
        shape(ax, F((-.46, .0), (-.9, -.1), (-.98, .5), (-.7, 1.2), (.0, 1.58), (.7, 1.52), (.96, 1.2), (.7, .8), (.1, .86), (-.34, .62), (-.36, .2)), INK, w=w)
        stroke(ax, F((-.6, .8), (-.1, 1.2), (.6, 1.24)), .8 * w, "white")
    elif style == "bald":
        hatch(ax, F((-.94, -.36), (-1.0, .2), (-.8, .42), (-.6, .3), (-.56, -.3)), 80, .06, .9 * w)
        for x in (-.3, 0, .24):
            stroke(ax, F((x - .3, .96), (x, 1.16), (x + .36, 1.06)), .8 * w)
    else:
        for a, b in (((-.9, -.2), (-1.12, -.1)), ((-.92, .1), (-1.2, .3)), ((-.85, .4), (-1.12, .72)), ((-.7, .7), (-.86, 1.1)), ((-.42, .86), (-.46, 1.3)),
                     ((-.12, .96), (.0, 1.36)), ((.16, .98), (.42, 1.3)), ((.4, .9), (.74, 1.1)), ((-.55, .5), (-.8, .8)), ((-.6, .2), (-.86, .36)), ((-.2, .78), (-.3, 1.1)), ((.1, .8), (.2, 1.14))):
            stroke(ax, F(a, ((a[0] + b[0]) / 2 - .05, (a[1] + b[1]) / 2 + .05), b), 1.5 * w)


def _headwear(ax, F, wear, w):
    if "hat" in wear:
        shape(ax, F((-.78, .62), (-.7, 1.6), (-.7, 1.6), (.52, 1.66), (.52, 1.66), (.66, .7)), INK, w=w)
        shape(ax, F((-1.3, .5), (-.4, .66), (.5, .72), (1.3, .62), (1.24, .8), (0, .84), (-1.26, .68)), INK, w=w)
        stroke(ax, F((-.74, .94), (0, 1.02), (.62, 1.0)), 1.6 * w, "white")
    if "cap" in wear:
        shape(ax, F((-.98, .42), (-1.1, 1.0), (-.6, 1.36), (.2, 1.42), (.86, 1.1), (.8, .62), (.8, .62), (0, .62)), w=1.1 * w)
        shape(ax, F((.2, .62), (.8, .72), (1.34, .5), (1.2, .4), (.7, .5)), INK, w=w)
        shape(ax, F((-1.0, .42), (0, .6), (.82, .66), (.84, .84), (0, .8), (-1.04, .62)), INK, w=w)
    if "crown" in wear:
        shape(ax, F((-.74, .6), (-.9, 1.4), (-.46, 1.06), (-.1, 1.6), (.22, 1.08), (.7, 1.44), (.68, .68)), w=1.1 * w, smooth=False)
        stroke(ax, F((-.74, .78), (0, .86), (.68, .84)), w)


# Each look is a different person. "dress" and "skirt" change the lower half; build widens the body; belly pushes it out.
LOOKS = [
    dict(nose="round", face="egg", hair="messy"),
    dict(nose="small", face="narrow", hair="bob", top="stripes", skirt=True, build=.88),
    dict(nose="long", face="jaw", hair="short", legs=INK),
    dict(nose="turned up", face="egg", hair="bun", top="spots", skirt=True, old=True, build=1.05),
    dict(nose="round", face="wide", hair="bald", build=1.2, belly=.26, old=True, legs="hatch"),
    dict(nose="hooked", face="egg", hair="curly", top="hatch", build=.95),
    dict(nose="long", face="narrow", hair="side", build=.86, legs="hatch"),
    dict(nose="small", face="egg", hair="long", legs=INK, build=.9),
    dict(nose="turned up", face="jaw", hair="quiff", top="stripes", build=1.08),
    dict(nose="hooked", face="wide", hair="side", old=True, top="hatch", build=1.12, belly=.14, legs=INK),
]
WEAR = ("tie", "glasses", "hat", "cap", "crown", "beard", "bald", "long hair", "dark coat", "white coat", "apron", "dress")
ARMS = ("down", "point", "up", "hold", "crossed", "hips", "head", "reach")


def _pattern(ax, outline, kind, s, w):
    if kind == "hatch":
        hatch(ax, outline, 58, .1 * s, .75 * w)
    elif kind == "stripes":
        hatch(ax, outline, 4, .2 * s, 1.7 * w)
    elif kind == "spots":
        path = mp.Polygon(outline).get_path()
        x0, y0 = outline.min(0); x1, y1 = outline.max(0)
        for i, y in enumerate(np.arange(y0 + .1 * s, y1, .2 * s)):
            for x in np.arange(x0 + (.1 + .1 * (i % 2)) * s, x1, .22 * s):
                if path.contains_point((x, y), radius=-.05 * s) and path.contains_point((x + .05 * s, y)) and path.contains_point((x - .05 * s, y)):
                    shape(ax, frame(x, y, .035 * s)((1, 0), (0, 1), (-1, 0), (0, -1)), INK, w=0)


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
    if kind != "rest":
        shape(ax, H((.02, .06), (.1, .2), (.2, .24), (.22, .14), (.16, .04)), w=w)
    if kind == "point":
        shape(ax, H((-.04, -.09), (.14, -.12), (.24, -.09), (.25, -.01), (.48, .02), (.48, .09), (.2, .1), (-.04, .08)), w=w)
        stroke(ax, H((.12, -.03), (.24, -.01)), .8 * w)
    else:
        shape(ax, H((-.04, -.09), (.12, -.13), (.32, -.11), (.38, -.02), (.32, .07), (.14, .1), (-.04, .08)), w=w)
        stroke(ax, H((.22, -.04), (.36, -.05)), .7 * w); stroke(ax, H((.22, .02), (.36, .02)), .7 * w)


# hip, shoulders and head centre with the feet at y = 0 (seated poses: relative to the seat)
POSES = {"stand": dict(hip=(0, 1.2), sh=(.02, 2.4), head=(.14, 3.24)),
         "sit": dict(hip=(0, 0), sh=(.02, 1.2), head=(.14, 2.04)),
         "slump": dict(hip=(.14, 0), sh=(.36, .92), head=(.8, 1.52), tilt=-13, hump=.2),
         "lean": dict(hip=(-.45, 1.2), sh=(.2, 2.26), head=(.6, 2.98), tilt=-4, hump=.06),
         "walk": dict(hip=(0, 1.16), sh=(.14, 2.36), head=(.32, 3.18), feet=(.62, -.78))}
SEATED = ("sit", "slump")


def person(ax, x, pose="stand", facing="right", mood="neutral", s=1.0, wear=(), arm="down", y0=1.0, name=None, arm2=None, look=0):
    """Returns the point just above the head (for speech-bubble tails)."""
    f = 1 if facing == "right" else -1
    m, q, lk = MOODS[mood], POSES[pose], LOOKS[look % len(LOOKS)]
    w = .45 + .6 * s
    B = frame(x, y0, s, f)
    sit = pose in SEATED
    base = .85 / s + .2 if sit else 0  # sit on a chair seat, which does not scale with the person
    drop = m.get("drop", 0)
    hip = (q["hip"][0], q["hip"][1] + base)
    sh = (q["sh"][0], q["sh"][1] + base - drop)
    head = (q["head"][0], q["head"][1] + base - drop)
    coat, dress = "white coat" in wear, "dress" in wear
    skirt = dress or lk.get("skirt", False)
    top = INK if "dark coat" in wear else "white"
    print_ = None if coat or "dark coat" in wear or "tie" in wear else lk.get("top")
    legs = "white" if skirt else INK if coat else lk.get("legs", "white")
    wide, belly, hump, chest = lk.get("build", 1), lk.get("belly", 0), q.get("hump", 0), m.get("chest", 0)

    def shoe(px):
        shape(ax, B((px - .16, .0), (px - .16, .14), (px + .1, .2), (px + .42, .1), (px + .44, .0), (px + .44, .0), (px - .16, .0)), INK, w=w)

    def leg(dx, foot):
        start, ankle, thin = (hip[0] + dx, hip[1] + .02), (foot, .12), .55 if skirt else 1
        fill = "white" if legs == "hatch" else legs
        if sit:
            knee, _ = _bend(start, ankle, .78, max(hip[1] - .1, .6), 1)
            o = tube(ax, B((knee[0] - .02, knee[1] - .02), (knee[0] + .02, knee[1] - .25), ankle), [.34 * s * thin, .3 * s * thin, .28 * s * thin], fill, w)
            if legs == "hatch": _pattern(ax, o, "hatch", s, w)
            o = tube(ax, B(start, (start[0] + .4, start[1] + .03), (knee[0] + .06, knee[1] - .02)), [.46 * s, .42 * s, .36 * s], top if skirt else fill, w)
        else:
            o = tube(ax, B(start, ((start[0] + ankle[0]) / 2 + .04, (start[1] + ankle[1]) / 2), ankle), [.46 * s * thin, .36 * s * thin, .3 * s * thin], fill, w)
        if legs == "hatch": _pattern(ax, o, "hatch", s, w)
        shoe(foot)

    def limb(a, elbow, wrist, angle=None, hand="open", flip=1):
        if angle is None:
            angle = math.degrees(math.atan2(wrist[1] - elbow[1], wrist[0] - elbow[0]))
        if hand:
            _hand(ax, B, wrist, angle, hand, .9 * w, flip)
        o = tube(ax, B((a[0], a[1] + .06), ((a[0] + elbow[0]) / 2, (a[1] + elbow[1]) / 2), elbow, ((wrist[0] + elbow[0]) / 2, (wrist[1] + elbow[1]) / 2), wrist),
                 [.36 * s, .32 * s, .29 * s, .25 * s, .22 * s], top, w)
        if print_ == "hatch": _pattern(ax, o, print_, s, w)

    def arm_(kind, near):
        a = (sh[0] + (-.2 * wide if near else .34 * wide), sh[1] - .2)
        side, angle, hand, flip = -1, None, "open", 1
        if kind == "point": t = (a[0] + 1.05, a[1] + .12); hand = "point"
        elif kind == "up": t = (a[0] + .95, a[1] + 1.02); angle = 80
        elif kind == "hold": t = (a[0] + .75, a[1] - .4); angle = 20
        elif kind == "reach": t = (a[0] + (.85 if pose != "stand" else 1.05), (1.32 / s) if pose != "stand" else a[1] - .3); angle = -4; flip = -1
        elif kind == "hips": t = (a[0] + (.1 if near else .0), a[1] - .82); side = -1 if near else 1; angle = -50 if near else 230
        elif kind == "head": t = (head[0] - .06, head[1] - .76); angle = 98
        elif sit: t = (hip[0] + .72, hip[1] + .3); angle = -15
        elif pose == "walk": t = (a[0] + (-.42 if near else .5), a[1] - 1.0); hand = "rest"
        else: t = (a[0] + .06, a[1] - 1.14); hand = "rest"
        limb(a, *_bend(a, t, .64, .6, side), angle, hand, flip)

    if arm == "up":  # the far arm goes up, so the raised hand never hides the face
        arm, arm2 = arm2 or "down", "up"
    if arm != "crossed":
        arm_(arm2 or ("hips" if arm == "hips" else "down"), False)
    a, b = q.get("feet", (hip[0] + 1.0, hip[0] + .8) if sit else (hip[0] + .3, hip[0] - .26))
    leg(.16, a); leg(-.06 if sit else -.18, b)

    bx, long = (hip[0] + sh[0]) / 2, (.62 if coat or skirt else .08) if not sit else .2
    low, flare = hip[1] - long, (.16 if skirt and not sit else 0)
    if "long hair" in wear: hair = "long"
    elif "bald" in wear: hair = "bald"
    else: hair = lk["hair"]
    F = frame(*B(head)[0], .62 * s, f, m.get("tilt", 0) + q.get("tilt", 0))
    tube(ax, B((sh[0] + .06, sh[1] - .05), ((sh[0] + head[0]) / 2 + .02, (sh[1] + head[1]) / 2 - .1), (head[0] - .06, head[1] - .4)), [.3 * s] * 3, "white", w, cuff=False)
    torso = shape(ax, B((hip[0] - .42 * wide - flare, low), (hip[0] - .42 * wide - flare, low), (hip[0] - .42 * wide - hump * .4, hip[1] + .3), (bx - .42 * wide - hump, (hip[1] + sh[1]) / 2 + .1 - hump * .6),
                        (sh[0] - .44 * wide - hump * .3, sh[1] - .22 - drop), (sh[0] - .14, sh[1] + .04), (sh[0] + .18, sh[1] + .03), (sh[0] + .44 * wide + chest + belly * .5, sh[1] - .24),
                        (bx + .48 * wide + belly + chest, (hip[1] + sh[1]) / 2), (hip[0] + .48 * wide + belly, hip[1] + .25), (hip[0] + .46 * wide + flare, low), (hip[0] + .46 * wide + flare, low)), top, w=1.1 * w)
    nk, mid = (sh[0] + .2, sh[1] + .02), (hip[0] + .3 + belly * .8, hip[1] + .1)
    if print_:
        _pattern(ax, torso, print_, s, w)
    elif top == "white" and not coat:
        hatch(ax, B((hip[0] - .4 * wide, low + .04), (hip[0] - .38 * wide - hump * .4, hip[1] + .3), (bx - .38 * wide - hump, (hip[1] + sh[1]) / 2 + .2), (bx - .14 * wide - hump, (hip[1] + sh[1]) / 2), (hip[0] - .14 * wide, low + .04)), 35, .13 * s, .7 * w)
    if skirt and not dress and not coat and not sit:
        stroke(ax, B((hip[0] - .43 * wide, hip[1] + .2), (hip[0], hip[1] + .14), (hip[0] + .47 * wide, hip[1] + .2)), 1.6 * w)
    if top == INK:
        shape(ax, B((sh[0] - .02, sh[1] + .04), (sh[0] + .36, sh[1] + .02), (sh[0] + .26, sh[1] - .7)), w=.8 * w, smooth=False)
        stroke(ax, B((sh[0] + .26, sh[1] - .7), (mid[0], mid[1]), (hip[0] + .3, low)), .8 * w, "white")
    if "tie" in wear:
        dx, dy = mid[0] - nk[0], mid[1] - nk[1]
        at = lambda t, o: (nk[0] + dx * t + o + (belly + chest) * .5 * math.sin(math.pi * t), nk[1] + dy * t)
        shape(ax, B(at(.03, -.07), at(.03, .07), at(.12, .04), at(.62, .1), at(.75, 0), at(.62, -.1), at(.12, -.04)), INK, w=.6 * w, smooth=False)
    if coat:
        stroke(ax, B((sh[0] - .02, sh[1] + .04), (sh[0] + .02, sh[1] - .3), (sh[0] + .22, sh[1] - .62)), w); stroke(ax, B((sh[0] + .3, sh[1] + .02), (sh[0] + .36, sh[1] - .3), (sh[0] + .22, sh[1] - .62)), w)
        stroke(ax, B((sh[0] + .22, sh[1] - .62), mid, (hip[0] + .28, low)), w)
        tubing = B((sh[0] - .16, sh[1] + .04), (sh[0] - .12, sh[1] - .4), (sh[0] + .06, sh[1] - .74))
        stroke(ax, tubing, 1.6 * w); shape(ax, frame(*tubing[-1], .09 * s)(*((math.cos(t), math.sin(t)) for t in np.linspace(0, 6.28, 8, endpoint=False))), w=1.2 * w)
    elif top == "white":
        collar = B((sh[0] - .06, sh[1] + .02), (sh[0] + .06, sh[1] - .12), nk, (sh[0] + .3, sh[1] - .1), (sh[0] + .36, sh[1] - .02))
        if print_:
            shape(ax, collar, w=.9 * w)
        else:
            stroke(ax, collar, .9 * w)
    if "apron" in wear:
        shape(ax, B((sh[0] + .0, sh[1] - .42), (sh[0] + .4, sh[1] - .42), (sh[0] + .4, sh[1] - .42), (mid[0] + .22, hip[1] + .3), (hip[0] + .5, hip[1] - (.5 if not sit else 0)), (hip[0] + .5, hip[1] - (.5 if not sit else 0)),
                     (hip[0] - .2, hip[1] - (.5 if not sit else 0)), (hip[0] - .2, hip[1] - (.5 if not sit else 0)), (hip[0] - .22, hip[1] + .3), (sh[0] + .0, sh[1] - .42)), w=w)
        stroke(ax, B((sh[0] + .02, sh[1] - .42), (sh[0] - .06, sh[1])), w); stroke(ax, B((sh[0] + .38, sh[1] - .42), (sh[0] + .34, sh[1])), w)
        shape(ax, B((hip[0] + .02, hip[1] + .22), (hip[0] + .36, hip[1] + .22), (hip[0] + .34, hip[1] - .04), (hip[0] + .04, hip[1] - .04)), w=.8 * w, smooth=False)
    covered = any(k in wear for k in ("hat", "cap"))
    _hair_behind(ax, F, "none" if covered and hair == "bun" else hair, w)
    _face(ax, F, m, lk, wear, w)
    if not covered:
        _hair(ax, F, hair, w)
    elif hair not in ("bald", "messy"):
        shape(ax, F((-.5, -.12), (-.94, -.3), (-1.02, .3), (-.8, .66), (-.4, .6), (-.38, .1)), INK if hair != "side" else "white", w=w)
    _headwear(ax, F, wear, w)
    if arm == "crossed":
        far, crook = (sh[0] + .36 * wide, sh[1] - .24), (sh[0] + .52 * wide + belly * .6, sh[1] - .78)
        limb(far, crook, (sh[0] - .1, sh[1] - .56), hand=None)
        limb((sh[0] - .24 * wide, sh[1] - .2), (sh[0] - .34 * wide, sh[1] - .86), (crook[0] - .1, crook[1] + .06), hand=None)
        tube(ax, B((far[0], far[1] + .06), ((far[0] + crook[0]) / 2 + .02, (far[1] + crook[1]) / 2), crook), [.34 * s, .33 * s, .3 * s], top, w)  # the near hand is tucked in here
        _hand(ax, B, (sh[0] - .04, sh[1] - .5), 172, "rest", .9 * w, -1)
    else:
        arm_(arm, True)
    if name:
        ax.text(*B((.02, hip[1] + .5))[0], name, ha="center", va="center", fontsize=7.5, fontweight="bold", family=LETTERS, zorder=7,
                bbox=dict(fc="white", ec="none", pad=1))
    return F((-.05, 1.45))[0]
