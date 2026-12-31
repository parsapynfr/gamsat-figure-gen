"""Black-and-white editorial line-art cartoons from a scene spec (format: references/scene-spec.md).
World coordinates of a panel: x 0–10, y 0–7.5, floor at y = 1."""
import math, os, textwrap
import numpy as np
from PIL import Image
from canvas import CAPTION, CHECK_DPI, DPI, INCHES, Canvas, text_width
from people import ARMS, INK, LW, MOODS, POSES, WEAR, frame, hatch, inside, person, rng, shape, stroke


def line(ax, xs, ys, lw=LW, zorder=4, color=INK):
    stroke(ax, list(zip(xs, ys)), lw, color, smooth=False, z=zorder)


def circle(ax, x, y, r, fill="white", lw=LW):
    return shape(ax, [(x + r * math.cos(t), y + r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 16, endpoint=False)], fill, lw, z=3)


def rect(ax, x, y, w, h, fill="white", lw=LW, z=2):
    return shape(ax, [(x, y), (x + w, y), (x + w, y + h), (x, y + h)], fill, lw, smooth=False, z=z)


def label(ax, x, y, text, size=8):
    return ax.text(x, y, text, size)


def fit_text(ax, x, y_top, w, h, text, size=8.5):
    """Wrap and shrink text so it fits a w × h box (panel units) whose top edge is y_top, centred. check() reports text
    that can't fit."""
    while True:
        chars = max(4, int((w - 0.2) / text_width("ABCDEFGHIJKLMNOP", size) * 16))
        lines = textwrap.wrap(text, chars, break_long_words=False) or [""]
        fits = 0.053 * size * len(lines) <= h - 0.06 and max(text_width(l, size) for l in lines) <= w - 0.15
        if fits or size <= 5:
            break
        size -= 0.5
    ax.text(x, y_top - h / 2 - 0.03, "\n".join(lines), size, gid=None if fits else "overflow")


def desk(ax, x, y=1, w=2.2, text=None):
    l, r = x - w / 2, x + w / 2
    hatch(ax, [(l, y - 0.25), (r + 0.3, y - 0.25), (r + 0.1, y + 0.02), (l + 0.1, y + 0.02)], 8, 0.09, 0.7)
    rect(ax, l + 0.12, y, w - 0.24, 1.0)
    hatch(ax, [(l + 0.12, y), (l + 0.12, y + 1), (l + 0.5, y + 1), (l + 0.3, y)], 60, 0.13)
    for k in (0.12, 0.54):
        rect(ax, r - 0.95, y + k, 0.7, 0.36, lw=1.0); stroke(ax, [(r - 0.7, y + k + 0.2), (r - 0.5, y + k + 0.2)], 1.4)
    shape(ax, [(l, y + 1.0), (r, y + 1.0), (r - 0.18, y + 1.3), (l + 0.18, y + 1.3)], smooth=False)
    rect(ax, l, y + 0.9, w, 0.12)
    if text:
        label(ax, x, y + 0.5, text, 7)


def chair(ax, x, y=1, facing="right"):
    f = 1 if facing == "right" else -1
    X = lambda *pts: [(x + f * a, y + b) for a, b in pts]
    for a in (-0.42, 0.42):
        stroke(ax, X((a, 0.8), (a * 1.08, 0)), 2.2, smooth=False); stroke(ax, X((a * 0.6, 0.8), (a * 0.62, 0.12)), 1.4, smooth=False)
    shape(ax, X((-0.5, 0.75), (0.52, 0.75), (0.56, 0.9), (-0.5, 0.92)))
    shape(ax, X((-0.44, 0.9), (-0.62, 1.7), (-0.66, 2.2), (-0.5, 2.24), (-0.44, 1.7), (-0.3, 0.92)))


def clock(ax, x, y=5.6, time="10:10", r=0.6):
    circle(ax, x, y, r); circle(ax, x, y, 0.05, fill=INK)
    hour, minute = (int(t) for t in time.split(":"))
    for k in range(12):
        t = math.radians(30 * k)
        stroke(ax, [(x + 0.8 * r * math.sin(t), y + 0.8 * r * math.cos(t)), (x + 0.9 * r * math.sin(t), y + 0.9 * r * math.cos(t))], 1.6 if k % 3 == 0 else 0.9)
    for turn, length, width in ((hour % 12 / 12 + minute / 720, 0.45, 2.6), (minute / 60, 0.7, 1.6)):
        stroke(ax, [(x, y), (x + length * r * math.sin(6.2832 * turn), y + length * r * math.cos(6.2832 * turn))], width)


def picture(ax, x, y=4.6, w=1.6, h=1.2, subject="landscape"):
    rect(ax, x - w / 2, y, w, h); rect(ax, x - w / 2 + 0.12, y + 0.12, w - 0.24, h - 0.24, lw=0.9)
    if subject == "landscape":
        stroke(ax, [(x - w / 2 + 0.15, y + 0.4 * h), (x - 0.15 * w, y + 0.65 * h), (x + 0.1 * w, y + 0.42 * h), (x + 0.25 * w, y + 0.55 * h), (x + w / 2 - 0.15, y + 0.4 * h)], 1)
        hatch(ax, [(x - w / 2 + 0.2, y + 0.18), (x + w / 2 - 0.2, y + 0.18), (x + w / 2 - 0.2, y + 0.36 * h), (x - w / 2 + 0.2, y + 0.36 * h)], 3, 0.1)
    elif subject == "portrait":
        shape(ax, [(x - 0.3, y + 0.14), (x - 0.24, y + 0.38 * h), (x, y + 0.45 * h), (x + 0.24, y + 0.38 * h), (x + 0.3, y + 0.14)], INK, 0.8)
        shape(ax, frame(x, y + 0.62 * h, 0.17 * h)((0, 1), (-0.8, 0.1), (0, -1.1), (0.8, 0.1)), w=0.9)


def papers(ax, x, y=2.3, n=5):
    for k in range(n):
        dx, dy = rng.uniform(-0.1, 0.1), 0.09 * k
        shape(ax, [(x - 0.5 + dx, y + dy), (x + 0.42 + dx, y + dy), (x + 0.52 + dx, y + dy + 0.12), (x - 0.4 + dx, y + dy + 0.12)], w=0.9, smooth=False)


def cup(ax, x, y=2.3):
    shape(ax, [(x + 0.12, y + 0.3), (x + 0.32, y + 0.3), (x + 0.3, y + 0.1), (x + 0.12, y + 0.08)], w=1.1)
    shape(ax, [(x - 0.2, y + 0.42), (x - 0.16, y), (x + 0.14, y), (x + 0.18, y + 0.42)], w=1.1, smooth=False)
    stroke(ax, [(x - 0.06, y + 0.52), (x - 0.12, y + 0.66), (x, y + 0.78), (x - 0.06, y + 0.92)], 0.8)


def bag(ax, x, y=1):
    stroke(ax, [(x - 0.22, y + 0.75), (x - 0.2, y + 1.08), (x + 0.2, y + 1.08), (x + 0.22, y + 0.75)], 2)
    hatch(ax, shape(ax, [(x - 0.5, y), (x - 0.56, y + 0.7), (x - 0.4, y + 0.82), (x + 0.4, y + 0.82), (x + 0.56, y + 0.7), (x + 0.5, y)]), 60, 0.1)
    rect(ax, x - 0.1, y + 0.5, 0.2, 0.2, lw=1)


def sofa(ax, x, y=1, w=3.4):
    l, r = x - w / 2, x + w / 2
    shape(ax, [(l + 0.2, y + 0.4), (l + 0.15, y + 1.9), (l + 0.5, y + 2.15), (r - 0.5, y + 2.15), (r - 0.15, y + 1.9), (r - 0.2, y + 0.4)])
    hatch(ax, [(l + 0.6, y + 0.95), (r - 0.6, y + 0.95), (r - 0.6, y + 1.3), (l + 0.6, y + 1.3)], 70, 0.12)
    shape(ax, [(l + 0.45, y + 0.6), (l + 0.5, y + 0.92), (r - 0.5, y + 0.92), (r - 0.45, y + 0.6)])
    stroke(ax, [(x, y + 0.6), (x, y + 0.92)], 1)
    rect(ax, l + 0.4, y + 0.15, w - 0.8, 0.5)
    for a in (l + 0.2, r - 0.2):
        shape(ax, [(a - 0.3, y + 0.12), (a - 0.34, y + 1.05), (a, y + 1.35), (a + 0.34, y + 1.05), (a + 0.3, y + 0.12)])


def lamp(ax, x, y=1, h=3.8):
    stroke(ax, [(x, y), (x, y + h - 0.6)], 2, smooth=False); shape(ax, [(x - 0.4, y), (x - 0.3, y + 0.12), (x + 0.3, y + 0.12), (x + 0.4, y)], INK)
    shape(ax, [(x - 0.6, y + h - 0.8), (x + 0.6, y + h - 0.8), (x + 0.34, y + h), (x - 0.34, y + h)], smooth=False)


def dog(ax, x, y=1, facing="right"):
    X = frame(x, y, 1, 1 if facing == "right" else -1)
    stroke(ax, X((-0.72, 0.8), (-0.98, 0.95), (-1.0, 1.25)), 2.4)
    for a in (-0.55, 0.42):
        shape(ax, X((a - 0.12, 0.55), (a - 0.1, 0.02), (a + 0.16, 0.02), (a + 0.1, 0.55)), "#bbbbbb", 1.1)
    shape(ax, X((-0.75, 0.62), (-0.6, 0.98), (0.2, 0.96), (0.62, 1.05), (0.66, 0.6), (0.1, 0.5), (-0.55, 0.42)))
    for a in (-0.72, 0.28):
        shape(ax, X((a - 0.12, 0.6), (a - 0.1, 0.0), (a + 0.2, 0.0), (a + 0.12, 0.6)), w=1.2)
    shape(ax, X((0.4, 1.0), (0.42, 1.44), (0.72, 1.58), (0.98, 1.4), (1.3, 1.3), (1.34, 1.12), (1.0, 1.02), (0.7, 0.92)))
    shape(ax, X((0.5, 1.5), (0.34, 1.3), (0.4, 0.98), (0.58, 1.1), (0.64, 1.44)), INK, 1); circle(ax, *X((1.32, 1.27))[0], 0.07, fill=INK); circle(ax, *X((0.86, 1.36))[0], 0.035, fill=INK)
    stroke(ax, X((1.24, 1.08), (1.0, 1.12)), 0.9)


def eye_chart(ax, x, y=4.2):
    rect(ax, x - 0.6, y, 1.2, 1.9)
    for text, dy, size in (("E", 1.5, 11), ("F P", 0.94, 8), ("T O Z", 0.56, 6), ("L P E D", 0.25, 4.5)):
        label(ax, x, y + dy, text, size)


def door(ax, x, y=1, text=None):
    rect(ax, x - 0.6, y, 1.2, 2.8); circle(ax, x + 0.4, y + 1.4, 0.05, fill="black", lw=0.8)
    if text:
        rect(ax, x - 0.55, y + 2.0, 1.1, 0.65, z=4); fit_text(ax, x, y + 2.65, 1.1, 0.65, text, 6)


def sign(ax, x, y=4.5, text="", w=None, post=True):
    lines = textwrap.wrap(text, 14) or [""]; w = w or max(1.2, 0.17 * max(len(l) for l in lines) + 0.4); h = 0.3 + 0.3 * len(lines)
    rect(ax, x - w / 2, y, w, h, z=4)
    fit_text(ax, x, y + h, w, h, text, 7.5)
    if post:
        line(ax, [x, x], [1, y])


def window(ax, x, y=3.5, w=1.6, h=1.6, night=False):
    rect(ax, x - w / 2, y, w, h, fill="black" if night else "white")
    if night:
        circle(ax, x - w / 4, y + h * 0.7, 0.22, fill="white", lw=0.5); circle(ax, x - w / 4 + 0.1, y + h * 0.75, 0.2, fill="black", lw=0)
        ax.fill([(x + w / 4 + r * math.sin(k * math.pi / 5), y + h * 0.3 + r * math.cos(k * math.pi / 5)) for k, r in enumerate((0.09, 0.035) * 5)], "white")
    c = "white" if night else INK
    line(ax, [x, x], [y, y + h], 1, 5, c); line(ax, [x - w / 2, x + w / 2], [y + h / 2] * 2, 1, 5, c)


def podium(ax, x, y=1, text=None):
    shape(ax, [(x - 0.75, y), (x + 0.75, y), (x + 0.85, y + 1.6), (x - 0.85, y + 1.6)], smooth=False)
    hatch(ax, [(x - 0.75, y), (x - 0.83, y + 1.6), (x - 0.6, y + 1.6), (x - 0.54, y)], 60, 0.11)
    rect(ax, x - 1.0, y + 1.6, 2.0, 0.14)
    if text:
        fit_text(ax, x, y + 1.6, 1.3, 1.5, text, 7)


def ladder(ax, x, y=1, h=4.5):
    line(ax, [x - 0.35, x - 0.25], [y, y + h]); line(ax, [x + 0.35, x + 0.45], [y, y + h])
    for k in np.arange(0.4, h, 0.5):
        line(ax, [x - 0.35 + 0.1 * k / h, x + 0.35 + 0.1 * k / h], [y + k] * 2, lw=1.1)


def scales(ax, x, y=1, tilt=0.3, left=None, right=None):
    line(ax, [x, x], [y, y + 3]); line(ax, [x - 0.6, x + 0.6], [y, y], lw=2.5)
    lx, ly, rx, ry = x - 1.4, y + 3 + tilt, x + 1.4, y + 3 - tilt
    line(ax, [lx, rx], [ly, ry])
    for px, py, t in [(lx, ly, left), (rx, ry, right)]:
        line(ax, [px, px - 0.4], [py, py - 0.9], lw=1); line(ax, [px, px + 0.4], [py, py - 0.9], lw=1)
        shape(ax, [(px - 0.5, py - 0.9), (px - 0.5, py - 0.9), (px - 0.3, py - 1.25), (px, py - 1.36), (px + 0.3, py - 1.25), (px + 0.5, py - 0.9), (px + 0.5, py - 0.9)])
        if t:
            label(ax, px, py - 1.6, t, 7)


def money_bag(ax, x, y=1, text="$"):
    circle(ax, x, y + 0.5, 0.5); line(ax, [x - 0.2, x, x + 0.2], [y + 1.05, y + 0.95, y + 1.05]); label(ax, x, y + 0.5, text, 9)


def globe(ax, x, y=3, r=0.8):
    circle(ax, x, y, r)
    X = frame(x, y, r)
    for land in ([(-0.75, 0.45), (-0.3, 0.8), (0.05, 0.62), (-0.1, 0.3), (-0.4, 0.2), (-0.35, -0.05), (-0.62, 0.1)], [(-0.3, -0.12), (0.02, -0.25), (-0.08, -0.6), (-0.24, -0.8), (-0.4, -0.4)],
                 [(0.3, 0.55), (0.62, 0.6), (0.86, 0.2), (0.7, -0.1), (0.62, -0.55), (0.4, -0.3), (0.24, 0.1)]):
        hatch(ax, shape(ax, X(*land), w=1), 45, 0.09, 0.8)


def screen(ax, x, y=2.2, w=1.8, h=1.2, text=None, stand=True):
    rect(ax, x - w / 2, y, w, h, z=4); rect(ax, x - w / 2 + 0.1, y + 0.1, w - 0.2, h - 0.2, z=4)
    if stand:
        line(ax, [x, x], [y - 0.4, y]); line(ax, [x - 0.4, x + 0.4], [y - 0.4, y - 0.4])
    if text:
        fit_text(ax, x, y + h - 0.1, w - 0.2, h - 0.2, text, 7)


def building(ax, x, y=1, w=2.0, h=4.0, text=None, columns=False):
    rect(ax, x - w / 2, y, w, h)
    if columns:
        shape(ax, [(x - w / 2 - 0.2, y + h), (x + w / 2 + 0.2, y + h), (x, y + h + 0.9)], smooth=False)
        for cx in np.linspace(x - w / 2 + 0.3, x + w / 2 - 0.3, 4):
            line(ax, [cx, cx], [y, y + h - (0.55 if text else 0.1)], lw=1.2)
    else:
        for cy in np.arange(y + 0.6, y + h - 0.3, 0.8):
            for cx in np.linspace(x - w / 2 + 0.35, x + w / 2 - 0.35, max(3, round(w / 0.8))):
                rect(ax, cx - 0.15, cy, 0.3, 0.4, z=3)
    if text:
        rect(ax, x - w / 2 + 0.1, y + h - 0.55, w - 0.2, 0.4, z=4); fit_text(ax, x, y + h - 0.12, w - 0.2, 0.42, text, 6.5)


def tree(ax, x, y=1, h=3):
    shape(ax, [(x - 0.3, y), (x - 0.12, y + 0.3), (x - 0.12, y + h * 0.6), (x + 0.12, y + h * 0.6), (x + 0.12, y + 0.3), (x + 0.3, y)])
    at = lambda t, r: (x + 1.15 * r * math.cos(t), y + h * 0.8 + 0.34 * h * r * math.sin(t))
    shape(ax, [q for t in np.linspace(0, 2 * math.pi, 8, endpoint=False) for q in (at(t, 0.88), at(t, 0.88), at(t + 0.2, 1.08), at(t + 0.4, 1.12), at(t + 0.6, 1.08))])
    hatch(ax, [(x + 0.1, y + h * 0.5), (x + 1.0, y + h * 0.6), (x + 1.0, y + h * 0.85), (x + 0.4, y + h * 0.7)], 50, 0.12)


def cliff(ax, x, y=1, h=2.5, side="right"):
    f = 1 if side == "right" else -1
    shape(ax, [(x - f * 5, y + h), (x, y + h), (x + f * 0.3, y + h * 0.8), (x + f * 0.05, y + h * 0.55), (x + f * 0.2, y + h * 0.3), (x + f * 0.1, y), (x - f * 5, y)], smooth=False)
    hatch(ax, [(x, y + h - 0.1), (x + f * 0.25, y + h * 0.8), (x, y + h * 0.55), (x + f * 0.1, y + 0.1), (x - f * 0.7, y + 0.1), (x - f * 0.5, y + h - 0.1)], 65 * f, 0.16)


def bed(ax, x, y=1):
    rect(ax, x - 1.6, y + 0.5, 3.2, 0.5); line(ax, [x - 1.6, x - 1.6], [y, y + 1.6]); line(ax, [x + 1.6, x + 1.6], [y, y + 1.1])
    rect(ax, x - 1.5, y + 1.0, 0.8, 0.3)


def box(ax, x, y=1, w=1.2, h=0.9, text=None):
    rect(ax, x - w / 2, y, w, h, z=4)
    if text:
        fit_text(ax, x, y + h, w, h, text, 7)


def newspaper(ax, x, y=3, text="NEWS", w=1.8):
    rect(ax, x - w / 2, y, w, 1.2, z=5); fit_text(ax, x, y + 1.2, w, 0.5, text, 7)
    for k in range(3):
        line(ax, [x - w / 2 + 0.15, x + w / 2 - 0.15], [y + 0.5 - 0.13 * k] * 2, lw=0.7, zorder=6)


def plant(ax, x, y=1):
    for a in (-62, -35, -10, 18, 44, 68):
        t = math.radians(90 + a); c, d = math.cos(t), math.sin(t)
        shape(ax, [(x, y + 0.6), (x + 0.6 * c - 0.1 * d, y + 0.65 + 0.6 * d + 0.1 * c), (x + 1.15 * c, y + 0.6 + 1.0 * d), (x + 0.6 * c + 0.1 * d, y + 0.65 + 0.6 * d - 0.1 * c)], w=1)
    shape(ax, [(x - 0.3, y), (x + 0.3, y), (x + 0.4, y + 0.6), (x - 0.4, y + 0.6)], smooth=False)


def crowd(ax, x, y=1, n=6, w=4, mood="neutral", facing=None):
    """Two overlapping rows of varied people, facing the middle of the panel unless told otherwise."""
    facing = facing or ("left" if x > 5 else "right")
    arms = {"tired": ("down", "down", "head"), "bored": ("crossed", "head", "down"), "angry": ("crossed", "hips", "up")}.get(mood, ("down", "crossed", "hold"))
    spots = np.linspace(x - w / 2, x + w / 2, n)
    for back in (1, 0):
        for k in range(back, n, 2):
            person(ax, spots[k], "stand", facing, CROWD_MOODS.get(mood, mood), 0.72 + 0.03 * (k % 3), arm=arms[(k // 2) % 3], y0=y + 0.65 * back, look=k + 1)


def arrow(ax, x, y, dx, dy, text=None):
    line(ax, [x, x + dx], [y, y + dy], 1.3); ax.fill(frame(x + dx, y + dy, 1, turn=math.degrees(math.atan2(dy, dx)))((0, 0), (-0.35, 0.13), (-0.35, -0.13)), INK)
    if text:
        label(ax, x + dx / 2, y + dy / 2 + 0.3, text, 7)


OBJECTS = {"desk": desk, "chair": chair, "door": door, "sign": sign, "window": window, "podium": podium, "ladder": ladder,
           "scales": scales, "money_bag": money_bag, "globe": globe, "screen": screen, "building": building, "tree": tree,
           "cliff": cliff, "bed": bed, "box": box, "newspaper": newspaper, "plant": plant, "crowd": crowd, "arrow": arrow,
           "clock": clock, "picture": picture, "papers": papers, "cup": cup, "bag": bag, "sofa": sofa, "lamp": lamp,
           "dog": dog, "eye_chart": eye_chart}


# Settings: thin lines behind everything, and only things that carry no meaning (no clocks, graphs, flags, money or words).
def _thin(ax, *pts, w=0.8):
    stroke(ax, pts, w, smooth=False)


def _wall(ax):
    _thin(ax, (0.1, 1.72), (9.9, 1.72)); _thin(ax, (0.1, 1.62), (9.9, 1.62), w=0.6)


def _doorway(ax, x):
    rect(ax, x - 0.75, 1.35, 1.5, 4.3, lw=0.9); rect(ax, x - 0.62, 1.35, 1.24, 4.17, lw=0.7); circle(ax, x - 0.42, 3.3, 0.07, lw=0.8)
    for y in (1.7, 3.7):
        rect(ax, x - 0.35, y, 0.75, 1.5, lw=0.6)


def _bin(ax, x):
    hatch(ax, shape(ax, [(x - 0.26, 1.2), (x - 0.34, 1.95), (x + 0.34, 1.95), (x + 0.26, 1.2)], w=0.9, smooth=False), 86, 0.12, 0.6)


def _books(ax, x, y, w):
    _thin(ax, (x, y), (x + w, y), w=1.3)
    at = x + 0.08
    while at < x + w - 0.25:
        b, h = rng.uniform(0.12, 0.2), rng.uniform(0.45, 0.66)
        rect(ax, at, y + 0.03, b, h, lw=0.7, fill=INK if rng.random() < 0.2 else "white"); at += b + 0.02


def clinic(ax):
    _wall(ax); _doorway(ax, 8.95)
    _thin(ax, (0.1, 6.5), (2.6, 6.5), w=1.0)
    shape(ax, [(0.15, 6.5), (0.12, 1.5), (0.5, 1.35), (0.85, 1.5), (1.2, 1.35), (1.55, 1.5), (1.9, 1.38), (2.0, 6.5)], w=0.8, smooth=False)
    for k in range(6):
        stroke(ax, [(0.42 + 0.27 * k, 6.45), (0.38 + 0.28 * k, 4), (0.44 + 0.27 * k, 1.6)], 0.7)


def office(ax):
    _wall(ax); _books(ax, 7.6, 4.9, 2.0); _books(ax, 7.6, 3.9, 2.0); _bin(ax, 9.3)
    rect(ax, 0.6, 3.5, 2.3, 2.6, lw=0.9); hatch(ax, [(0.7, 3.6), (2.8, 3.6), (2.8, 6.0), (0.7, 6.0)], 1, 0.2, 0.7); _thin(ax, (0.4, 3.45), (3.1, 3.45), w=1.2)


def home(ax):
    _wall(ax); picture(ax, 5.4, 5.6, 1.4, 1.0, subject="blank")
    rect(ax, 0.9, 3.4, 1.9, 2.7, lw=0.9); _thin(ax, (1.85, 3.4), (1.85, 6.1)); _thin(ax, (0.9, 4.8), (2.8, 4.8))
    for x, f in ((0.45, 1), (3.25, -1)):
        shape(ax, [(x, 6.35), (x, 6.35), (x + f * 0.75, 6.35), (x + f * 0.75, 6.35), (x + f * 0.6, 4.9), (x + f * 0.2, 4.2), (x + f * 0.25, 3.0), (x + f * 0.25, 3.0), (x, 3.0), (x, 3.0)], w=0.9)
        stroke(ax, [(x + f * 0.4, 6.3), (x + f * 0.34, 5.2), (x + f * 0.14, 4.3)], 0.7)
    _thin(ax, (0.2, 6.35), (3.5, 6.35), w=1.3); _books(ax, 7.7, 4.4, 1.7)


def classroom(ax):
    _wall(ax); rect(ax, 2.6, 3.5, 4.8, 2.5, lw=1.0); rect(ax, 2.75, 3.65, 4.5, 2.2, lw=0.7); rect(ax, 2.6, 3.38, 4.8, 0.12, lw=0.8)
    hatch(ax, [(3.0, 3.8), (4.4, 3.8), (5.0, 5.6), (3.6, 5.6)], 20, 0.35, 0.6); _books(ax, 7.9, 3.6, 1.6); _bin(ax, 0.8)


def street(ax):
    at = 0.1
    for w, h in ((2.1, 4.6), (1.8, 3.6), (2.3, 5.2), (1.7, 4.1), (1.9, 4.8)):
        rect(ax, at, 1.35, w, h, lw=0.8)
        for y in np.arange(2.5, 1.0 + h, 0.95):
            for x in (at + 0.3 * w, at + 0.7 * w):
                rect(ax, x - 0.17, y, 0.34, 0.5, lw=0.6)
        rect(ax, at + 0.5 * w - 0.2, 1.35, 0.4, 0.85, lw=0.7); at += w
    hatch(ax, [(4.02, 1.35), (6.3, 1.35), (6.3, 6.5), (4.02, 6.5)], 60, 0.32, 0.5)
    _thin(ax, (0.1, 0.62), (9.9, 0.62)); _thin(ax, (0.1, 0.5), (9.9, 0.5), w=0.6)


def stage(ax):
    for x in np.arange(0.6, 10, 1.1):
        _thin(ax, (x, 1.33), (x + (x - 5) * 0.12, 0.1), w=0.6)
    for x, f in ((0.1, 1), (9.9, -1)):
        shape(ax, [(x, 7.4), (x, 7.4), (x + f * 2.3, 7.4), (x + f * 2.3, 7.4), (x + f * 1.5, 5.2), (x + f * 0.75, 3.7), (x + f * 1.0, 1.35), (x + f * 1.0, 1.35), (x, 1.35), (x, 1.35)], w=1.0)
        for k in (0.3, 0.6, 0.85):
            stroke(ax, [(x + f * 2.2 * k, 7.35), (x + f * 1.3 * k, 5.2), (x + f * 0.7 * k, 3.7), (x + f * 0.95 * k, 1.5)], 0.8)


SETTINGS = {"none": None, "office": office, "clinic": clinic, "street": street, "home": home, "classroom": classroom, "stage": stage}
CROWD_MOODS = {"happy": "smile"}  # the crowd's older name for a mood
# Allowed values, checked by make_unit.problems() so that a typo is reported instead of drawn as something else
CHOICES = {"person": {"mood": tuple(MOODS), "pose": tuple(POSES), "arm": ARMS, "arm2": ARMS, "facing": ("right", "left"), "wear": WEAR},
           "crowd": {"mood": (*MOODS, *CROWD_MOODS), "facing": ("right", "left")}, "picture": {"subject": ("landscape", "portrait", "blank")},
           "chair": {"facing": ("right", "left")}, "dog": {"facing": ("right", "left")}, "cliff": {"side": ("right", "left")}}


def bubble(ax, head, text, pos=None):
    """Speech bubble with a short tail towards the speaker. pos = (x, y) of its centre (default: above the head)."""
    lines = textwrap.wrap(text.upper(), 17)
    w = max(text_width(l, 8.5) for l in lines); h = 0.42 * len(lines)
    rx, ry = w / 2 * 1.12 + 0.28, h / 2 + 0.3
    bx, by = pos or (head[0], head[1] + 0.5 + ry)
    bx, by = min(max(bx, rx + 0.15), 9.85 - rx), min(max(by, ry + 0.15), 7.35 - ry)
    ring = [(bx + rx * math.copysign(abs(math.cos(t)) ** 0.62, math.cos(t)), by + ry * math.copysign(abs(math.sin(t)) ** 0.62, math.sin(t))) for t in np.linspace(0, 6.2832, 24, endpoint=False)]
    shape(ax, ring, w=1.3, z=6, gid="bubble")
    dx, dy = head[0] - bx, head[1] - by
    t = 1 / max(abs(dx) / rx, abs(dy) / ry, 1e-9)  # where the line to the speaker leaves the bubble
    if t < 1:
        ex, ey = bx + dx * t * 0.93, by + dy * t * 0.93
        length = math.hypot(head[0] - ex, head[1] - ey); k = min(1, 1.3 / length)
        tip = (ex + (head[0] - ex) * k, ey + (head[1] - ey) * k)
        side = (0.2, 0) if abs(dy) / ry >= abs(dx) / rx else (0, 0.2)
        a, b = (ex - side[0], ey - side[1]), (ex + side[0], ey + side[1])
        ax.fill([a, tip, b], "white", 7)
        stroke(ax, [a, tip], 1.2, smooth=False, z=8); stroke(ax, [b, tip], 1.2, smooth=False, z=8)
    said = ax.text(bx, by, "\n".join(lines), 8.5, 9, gid="speech")
    said.has_tail = t < 1 and length > 0.25


def _layer(ax, base, draw, *args, **kw):
    """Run draw and keep everything it adds in one layer, so a whole element is in front of or behind another."""
    first = len(ax.items); out = draw(ax, *args, **kw)
    for item in ax.items[first:]:
        item.z = base + item.z / 100
    return out


def draw_panel(ax, panel, border=True):
    rng.seed("panel")
    if border:
        _layer(ax, 100, line, [0.05, 9.95, 9.95, 0.05, 0.05], [0.05, 0.05, 7.45, 7.45, 0.05], lw=1.2)
    setting = SETTINGS[panel.get("setting", "none")]
    if panel.get("floor", True):
        _layer(ax, 0, line, [0.05, 9.95], [1.35 if setting else 1] * 2, lw=1.0)
    if setting:
        _layer(ax, 1, setting)
    heads = []
    for i, el in enumerate(panel.get("elements", [])):
        el = dict(el); kind = el.pop("kind")
        if kind == "person":
            el.setdefault("look", len(heads))
            rng.seed(f"person {el['look']}")  # the same person is drawn the same way in every panel
            heads.append(_layer(ax, 10 + i, person, **el))
        else:
            rng.seed(kind)
            _layer(ax, 80 if kind == "podium" else 10 + i, OBJECTS[kind], **el)
    for b in panel.get("bubbles", []):
        _layer(ax, 90, bubble, heads[b["speaker"]], b["text"], tuple(b["pos"]) if b.get("pos") else None)
    if panel.get("signature"):
        ax.text(9.6, 0.35, panel["signature"], 7, 95, turn=8, right=True)


def save(im, path):
    """The picture, and a small copy called check_<name>."""
    im.save(path, dpi=(DPI, DPI)); small = im.resize((im.width * CHECK_DPI // DPI, im.height * CHECK_DPI // DPI), 1)
    small.save(os.path.join(os.path.dirname(path), "check_" + os.path.basename(path)))


def render(panels, path, caption=None, border=True):
    """Draw one or more panels side by side with an optional italic caption below. Returns the faults that check() finds."""
    n = len(panels); wide = INCHES * n + 0.15 * (n - 1); lines = textwrap.wrap("‘" + caption.replace("'", "’") + "’", int(wide * 11.6)) if caption else []
    below = 0.25 + 0.2 * len(lines) if lines else 0.08; high = INCHES * 0.75
    im = Image.new("L", (round(wide * DPI), round((high + below) * DPI)), 255); issues = []
    for i, p in enumerate(panels):
        ax = Canvas(); draw_panel(ax, p, border=border or n > 1); issues += check(ax); im.paste(ax.image(), (round(i * (INCHES + 0.15) * DPI), 0))
    if lines:
        strip = Canvas(wide * 10 / INCHES, below * 10 / INCHES); strip.text(strip.w / 2, strip.h * 0.45, "\n".join(lines), 10.5, fonts=CAPTION); im.paste(strip.image(), (0, round(high * DPI)))
        issues += check(strip)
    save(im, path)
    return issues


def _covers(a, b, gap):
    return min(a[2], b[2]) - max(a[0], b[0]) > gap and min(a[3], b[3]) - max(a[1], b[1]) > gap


def _box(item):
    (x0, y0), (x1, y1) = np.min(item.pts, axis=0), np.max(item.pts, axis=0)
    return x0, y0, x1, y1


def check(ax):
    """Text must not overlap other text, cover a face or leave the picture; nothing may hide eyes or mouths; bubbles must not
    overlap; ≤ 15 words each."""
    issues, px = [], 0.056; shapes = [i for i in ax.items if not hasattr(i, "text")]
    texts = [i for i in ax.items if hasattr(i, "text") and i.text.strip()]; heads, bubbles = ([i for i in shapes if i.gid == g] for g in ("head", "bubble"))
    for i, t in enumerate(texts):
        name = t.text[:25].replace("\n", " "); b = t.box
        if b[0] < -px or b[2] > ax.w + px or b[1] < -px or b[3] > ax.h + px:
            issues.append(f"text outside figure: '{name}'")
        if t.gid == "overflow":
            issues.append(f"text too long for its object: '{name}' (shorten it or enlarge the object)")
        if t.gid == "speech" and len(t.text.split()) > 15:
            issues.append(f"bubble longer than 15 words: '{name}'")
        if not getattr(t, "has_tail", True):
            issues.append(f"bubble has no room for a tail: '{name}' (set \"pos\" to one side of the head, or make the person smaller)")
        if any(_covers(b, _box(h), 2 * px) for h in heads):
            issues.append(f"text covers a face: '{name}' (move the object, bubble or person)")
        issues += [f"overlap: '{name}' / '{t2.text[:25]}'" for t2 in texts[i + 1:] if _covers(b, t2.box, px)]
    for head in heads:
        x0, y0, x1, y1 = _box(head)
        if x0 < 0 or x1 > ax.w or y1 > ax.h:
            issues.append("someone's head is partly outside the picture (move the person towards the middle or make them smaller)")
        if any(inside(s.pts, *point) for s in shapes if int(s.z) > int(head.z) for point in head.face):
            issues.append("an object, person or bubble hides someone's eyes or mouth (move one of them, or list the person later)")
    for i, b in enumerate(bubbles):
        if any(_covers(_box(b), _box(other), 4 * px) for other in bubbles[i + 1:]):
            issues.append('two speech bubbles overlap (set "pos" on one, or move the speakers apart)')
    return issues
