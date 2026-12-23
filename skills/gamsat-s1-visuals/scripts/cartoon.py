"""Black-and-white editorial line-art cartoons from a scene spec (format: references/scene-spec.md).
World coordinates of a panel: x 0–10, y 0–7.5, floor at y = 1."""
import math, random, textwrap
import matplotlib
import matplotlib.patches as mp
import numpy as np
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from matplotlib.text import Text
from PIL import Image

matplotlib.rcParams["text.parse_math"] = False
DPI = 200
LW = 1.5
INK = "black"
_rng = random.Random(0)


def _wob(xs, ys, amp=0.015):
    """Slight hand-drawn wobble, sampled per segment so corners stay sharp."""
    xs, ys = np.asarray(xs, float), np.asarray(ys, float)
    if len(xs) < 2:
        return xs, ys
    px, py = [xs[0]], [ys[0]]
    for (x0, y0), (x1, y1) in zip(zip(xs, ys), zip(xs[1:], ys[1:])):
        L = math.hypot(x1 - x0, y1 - y0); k = max(2, int(L / 0.25))
        t = np.linspace(0, 1, k + 1)[1:]
        nx, ny = (-(y1 - y0) / L, (x1 - x0) / L) if L else (0, 0)
        n = np.array([_rng.gauss(0, amp) for _ in t])
        if len(n) >= 3:
            n = np.convolve(n, np.ones(3) / 3, "same")
        n[-1] = 0
        px += list(x0 + (x1 - x0) * t + nx * n); py += list(y0 + (y1 - y0) * t + ny * n)
    return np.array(px), np.array(py)


def line(ax, xs, ys, lw=LW, **kw):
    kw.setdefault("zorder", 4)
    ax.plot(*_wob(xs, ys), color=INK, lw=lw, solid_capstyle="round", **kw)


def circle(ax, x, y, r, fill="white", lw=LW, gid=None):
    ax.add_patch(mp.Circle((x, y), r, fc=fill, ec=INK, lw=lw, zorder=3, gid=gid))


def rect(ax, x, y, w, h, fill="white", lw=LW, z=2):
    ax.add_patch(mp.Rectangle((x, y), w, h, fc=fill, ec=INK, lw=lw, zorder=z))


def label(ax, x, y, text, size=8):
    return ax.text(x, y, text, ha="center", va="center", fontsize=size, fontweight="bold", family="DejaVu Sans", zorder=7)


def fit_text(ax, x, y_top, w, h, text, size=7.0):
    """Wrap and shrink text so it fits a w × h box (world units) whose top edge is y_top
    (cw, lh = character width and line height in world units). check() reports text that can't fit."""
    fits = False
    while size >= 4.5:
        cw, lh = 0.027 * size, 0.045 * size
        lines = textwrap.wrap(text, max(4, int((w - 0.15) / cw)), break_long_words=False)
        if len(lines) * lh <= h - 0.1 and all(len(l) * cw <= w - 0.15 for l in lines):
            fits = True; break
        size -= 0.5
    for i, l in enumerate(lines):
        t = label(ax, x, y_top - 0.08 - lh * (i + 0.5), l, size)
        if not fits:
            t.set_gid("overflow")


def person(ax, x, pose="stand", facing="right", mood="neutral", s=1.0, wear=(), arm="down", y0=1.0, name=None):
    """Returns the head position (for speech-bubble tails)."""
    f = 1 if facing == "right" else -1
    sit = pose == "sit"
    hip = y0 + (0.9 if sit else 1.6) * s; neck = hip + 1.5 * s; head = neck + 0.42 * s
    if sit:
        line(ax, [x, x + f * 0.8 * s, x + f * 0.8 * s], [hip, hip, y0]); line(ax, [x, x + f * 0.65 * s, x + f * 0.65 * s], [hip, hip - 0.05, y0])
    else:
        line(ax, [x, x - 0.25 * s], [hip, y0]); line(ax, [x, x + 0.25 * s], [hip, y0])
    line(ax, [x - 0.3 * s, x - 0.25 * s], [y0, y0], lw=2.5); line(ax, [x + 0.25 * s, x + 0.35 * s], [y0, y0], lw=2.5)
    ax.add_patch(mp.Polygon([[x - 0.32 * s, hip], [x + 0.32 * s, hip], [x + 0.25 * s, neck], [x - 0.25 * s, neck]],
                            closed=True, fc="black" if "dark coat" in wear else "white", ec=INK, lw=LW, zorder=3))
    if "tie" in wear:
        ax.add_patch(mp.Polygon([[x, neck - 0.05], [x - 0.06 * s, neck - 0.6 * s], [x, neck - 0.75 * s], [x + 0.06 * s, neck - 0.6 * s]], fc="black", ec=INK, lw=0.8, zorder=4))
    sh = neck - 0.15 * s
    if arm == "point":
        line(ax, [x + f * 0.22 * s, x + f * 1.1 * s], [sh, sh + 0.35 * s])
    elif arm == "up":
        line(ax, [x + f * 0.22 * s, x + f * 0.5 * s, x + f * 0.55 * s], [sh, sh + 0.6 * s, sh + 1.1 * s])
    elif arm == "hold":
        line(ax, [x + f * 0.22 * s, x + f * 0.6 * s, x + f * 0.75 * s], [sh, sh - 0.6 * s, sh - 0.4 * s])
    else:
        line(ax, [x + f * 0.24 * s, x + f * 0.32 * s], [sh, hip - 0.1 * s])
    line(ax, [x - f * 0.24 * s, x - f * 0.34 * s], [sh, hip - 0.1 * s])
    circle(ax, x, head, 0.42 * s, gid="head")
    ex = x + f * 0.13 * s
    ax.plot([ex, ex + f * 0.13 * s], [head + 0.07 * s] * 2, "o", color=INK, ms=1.6 * s, zorder=5)
    line(ax, [x + f * 0.4 * s, x + f * 0.5 * s, x + f * 0.38 * s], [head + 0.05 * s, head - 0.05 * s, head - 0.08 * s], lw=1.0)
    mx = x + f * 0.2 * s; my = head - 0.2 * s
    curve = {"smile": -0.06, "frown": 0.06, "worried": 0.04, "smug": -0.03, "neutral": 0.0}.get(mood, 0)
    line(ax, [mx - 0.09 * s, mx, mx + 0.09 * s], [my, my + curve * s, my], lw=1.0)
    if mood in ("worried", "frown"):
        line(ax, [ex - 0.08 * s, ex + 0.08 * s], [head + 0.2 * s, head + 0.17 * s + (0.05 if mood == "worried" else -0.03) * s], lw=0.9)
    if "glasses" in wear:
        for dx in (0, 0.14):
            ax.add_patch(mp.Circle((ex + f * dx * s, head + 0.07 * s), 0.07 * s, fill=False, ec=INK, lw=0.8, zorder=5))
    if "hat" in wear:
        rect(ax, x - 0.3 * s, head + 0.32 * s, 0.6 * s, 0.4 * s, fill="black", z=5); line(ax, [x - 0.5 * s, x + 0.5 * s], [head + 0.32 * s] * 2, lw=2)
    if "long hair" in wear:
        line(ax, [x - f * 0.1 * s, x - f * 0.45 * s, x - f * 0.5 * s], [head + 0.42 * s, head + 0.3 * s, head - 0.5 * s], lw=1.3)
    if "bald" not in wear and "hat" not in wear and "long hair" not in wear:
        line(ax, [x - 0.38 * s, x - 0.1 * s, x + 0.3 * s], [head + 0.12 * s, head + 0.42 * s, head + 0.32 * s], lw=1.3)
    if "crown" in wear:
        ax.add_patch(mp.Polygon([[x - 0.3 * s, head + 0.35 * s], [x - 0.3 * s, head + 0.75 * s], [x - 0.15 * s, head + 0.55 * s], [x, head + 0.8 * s],
                                 [x + 0.15 * s, head + 0.55 * s], [x + 0.3 * s, head + 0.75 * s], [x + 0.3 * s, head + 0.35 * s]], fc="white", ec=INK, lw=1.1, zorder=5))
    if name:
        label(ax, x, hip - 0.6 * s if not sit else hip + 0.6 * s, name, 7)
    return x, head + 0.45 * s


def desk(ax, x, y=1, w=2.2, text=None):
    rect(ax, x - w / 2, y + 1.0, w, 0.12, fill="white"); line(ax, [x - w / 2 + 0.1] * 2, [y, y + 1.0]); line(ax, [x + w / 2 - 0.1] * 2, [y, y + 1.0])
    rect(ax, x + 0.1, y + 0.2, w / 2 - 0.3, 0.8)
    if text:
        label(ax, x, y + 1.3, text, 7)


def chair(ax, x, y=1, facing="right"):
    f = 1 if facing == "right" else -1
    line(ax, [x - f * 0.35, x - f * 0.35, x + f * 0.35, x + f * 0.35], [y + 1.6, y + 0.85, y + 0.85, y]); line(ax, [x - f * 0.35] * 2, [y + 0.85, y])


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
        circle(ax, x - w / 4, y + h * 0.7, 0.22, fill="white", lw=0.5); ax.add_patch(mp.Circle((x - w / 4 + 0.1, y + h * 0.75), 0.2, fc="black", ec="black", zorder=4))
        ax.plot([x + w / 4], [y + h * 0.3], marker="*", color="white", ms=4, zorder=5)
    c = "white" if night else INK
    ax.plot([x, x], [y, y + h], color=c, lw=1, zorder=5); ax.plot([x - w / 2, x + w / 2], [y + h / 2] * 2, color=c, lw=1, zorder=5)


def podium(ax, x, y=1, text=None):
    ax.add_patch(mp.Polygon([[x - 0.6, y], [x + 0.6, y], [x + 0.75, y + 1.7], [x - 0.75, y + 1.7]], fc="white", ec=INK, lw=LW, zorder=6))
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
        ax.add_patch(mp.Wedge((px, py - 0.9), 0.5, 180, 360, fc="white", ec=INK, lw=LW, zorder=3))
        if t:
            label(ax, px, py - 1.6, t, 7)


def money_bag(ax, x, y=1, text="$"):
    circle(ax, x, y + 0.5, 0.5); line(ax, [x - 0.2, x, x + 0.2], [y + 1.05, y + 0.95, y + 1.05]); label(ax, x, y + 0.5, text, 9)


def globe(ax, x, y=3, r=0.8):
    circle(ax, x, y, r); line(ax, [x - r, x + r], [y, y], lw=0.9)
    ax.add_patch(mp.Ellipse((x, y), r, 2 * r, fill=False, ec=INK, lw=0.9, zorder=4))


def screen(ax, x, y=2.2, w=1.8, h=1.2, text=None, stand=True):
    rect(ax, x - w / 2, y, w, h, z=4); rect(ax, x - w / 2 + 0.1, y + 0.1, w - 0.2, h - 0.2, z=4)
    if stand:
        line(ax, [x, x], [y - 0.4, y]); line(ax, [x - 0.4, x + 0.4], [y - 0.4, y - 0.4])
    if text:
        fit_text(ax, x, y + h - 0.1, w - 0.2, h - 0.2, text, 7)


def building(ax, x, y=1, w=2.0, h=4.0, text=None, columns=False):
    rect(ax, x - w / 2, y, w, h)
    if columns:
        ax.add_patch(mp.Polygon([[x - w / 2 - 0.2, y + h], [x + w / 2 + 0.2, y + h], [x, y + h + 0.9]], fc="white", ec=INK, lw=LW, zorder=3))
        for cx in np.linspace(x - w / 2 + 0.3, x + w / 2 - 0.3, 4):
            line(ax, [cx, cx], [y, y + h - (0.55 if text else 0.1)], lw=1.2)
    else:
        for cy in np.arange(y + 0.6, y + h - 0.3, 0.8):
            for cx in np.linspace(x - w / 2 + 0.35, x + w / 2 - 0.35, 3):
                rect(ax, cx - 0.15, cy, 0.3, 0.4, z=3)
    if text:
        rect(ax, x - w / 2 + 0.1, y + h - 0.55, w - 0.2, 0.4, z=4); fit_text(ax, x, y + h - 0.12, w - 0.2, 0.42, text, 6.5)


def tree(ax, x, y=1, h=3):
    line(ax, [x - 0.1, x - 0.1], [y, y + h * 0.5]); line(ax, [x + 0.1, x + 0.1], [y, y + h * 0.5])
    for dx, dy, r in [(0, h * 0.7, 0.8), (-0.6, h * 0.6, 0.6), (0.6, h * 0.6, 0.6), (0, h * 0.95, 0.6)]:
        circle(ax, x + dx, y + dy, r)


def cliff(ax, x, y=1, h=2.5, side="right"):
    f = 1 if side == "right" else -1
    ax.add_patch(mp.Polygon([[x - f * 5, y + h], [x, y + h], [x + f * 0.3, y + h * 0.6], [x + f * 0.1, y], [x - f * 5, y]], fc="white", ec=INK, lw=LW, zorder=2))
    for k in range(4):
        line(ax, [x - f * (0.3 + 0.4 * k), x - f * (0.1 + 0.4 * k)], [y + h - 0.5 - 0.4 * k, y + h - 0.7 - 0.4 * k], lw=0.8)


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
    ax.add_patch(mp.Polygon([[x - 0.3, y], [x + 0.3, y], [x + 0.4, y + 0.6], [x - 0.4, y + 0.6]], fc="white", ec=INK, lw=LW, zorder=3))
    for a in (-40, -10, 20, 50):
        t = math.radians(90 + a); line(ax, [x, x + 0.9 * math.cos(t)], [y + 0.6, y + 0.6 + 0.9 * math.sin(t)], lw=1.1)


def crowd(ax, x, y=1, n=6, w=4, mood="neutral"):
    """A row of seated/standing figures seen from the front; mood: neutral | tired | angry | happy."""
    for k, cx in enumerate(np.linspace(x - w / 2, x + w / 2, n)):
        hy = y + 2.0 + 0.12 * (k % 2)
        line(ax, [cx - 0.32, cx - 0.28, cx + 0.28, cx + 0.32], [y, y + 1.65, y + 1.65, y], lw=1.2)
        circle(ax, cx, hy, 0.3)
        if mood == "tired":
            for dx in (-0.1, 0.1): line(ax, [cx + dx - 0.05, cx + dx + 0.05], [hy + 0.05] * 2, lw=0.9)
            line(ax, [cx - 0.08, cx + 0.08], [hy - 0.12] * 2, lw=0.9)
        else:
            ax.plot([cx - 0.1, cx + 0.1], [hy + 0.05] * 2, "o", color=INK, ms=1.4, zorder=5)
            c = {"happy": -0.05, "angry": 0.05}.get(mood, 0)
            line(ax, [cx - 0.08, cx, cx + 0.08], [hy - 0.12, hy - 0.12 + c, hy - 0.12], lw=0.9)


def arrow(ax, x, y, dx, dy, text=None):
    ax.annotate("", xy=(x + dx, y + dy), xytext=(x, y), arrowprops=dict(arrowstyle="-|>", lw=1.3, color=INK))
    if text:
        label(ax, x + dx / 2, y + dy / 2 + 0.3, text, 7)


OBJECTS = {"desk": desk, "chair": chair, "door": door, "sign": sign, "window": window, "podium": podium, "ladder": ladder,
           "scales": scales, "money_bag": money_bag, "globe": globe, "screen": screen, "building": building, "tree": tree,
           "cliff": cliff, "bed": bed, "box": box, "newspaper": newspaper, "plant": plant, "crowd": crowd, "arrow": arrow}


def bubble(ax, head, text, pos=None):
    """Speech bubble with a tail to the speaker's head. pos = (x, y) of its centre (default: above the head)."""
    lines = textwrap.wrap(text.upper(), 16)
    w = 0.16 * max(len(l) for l in lines) + 0.6; h = 0.32 * len(lines) + 0.45
    bx, by = pos or (head[0], head[1] + 0.6 + h / 2)
    rx, ry = w * 0.575, h * 0.65
    bx, by = min(max(bx, rx + 0.1), 9.9 - rx), min(max(by, ry + 0.1), 7.4 - ry)
    ax.add_patch(mp.Ellipse((bx, by), 2 * rx, 2 * ry, fc="white", ec=INK, lw=1.2, zorder=7, gid="bubble"))
    tx = bx + 0.25 * (1 if head[0] > bx else -1)
    ax.add_patch(mp.Polygon([[tx - 0.15, by - h * 0.55], [tx + 0.15, by - h * 0.55], [head[0], head[1] + 0.05]], fc="white", ec=INK, lw=1.2, zorder=6))
    ax.text(bx, by, "\n".join(lines), ha="center", va="center", fontsize=7.5, family="DejaVu Sans", fontweight="bold", zorder=9, linespacing=1.1, gid="speech")


def draw_panel(ax, panel, border=True):
    ax.set_xticks([]); ax.set_yticks([])
    ax.set_xlim(0, 10); ax.set_ylim(0, 7.5); ax.set_aspect("equal"); ax.axis("off")
    if border:
        line(ax, [0.05, 9.95, 9.95, 0.05, 0.05], [0.05, 0.05, 7.45, 7.45, 0.05], lw=1.2)
    if panel.get("floor", True):
        line(ax, [0.05, 9.95], [1, 1], lw=1.0)
    heads = []
    for el in panel.get("elements", []):
        el = dict(el); kind = el.pop("kind")
        if kind == "person":
            x = el.pop("x"); heads.append(person(ax, x, **el))
        else:
            OBJECTS[kind](ax, **el)
    for b in panel.get("bubbles", []):
        bubble(ax, heads[b["speaker"]], b["text"], tuple(b["pos"]) if b.get("pos") else None)
    if panel.get("signature"):
        ax.text(9.6, 0.35, panel["signature"], ha="right", va="center", fontsize=7, style="italic", family="DejaVu Serif", rotation=8)


def new_figure(w, h):
    fig = Figure(figsize=(w, h), dpi=DPI, facecolor="white")
    FigureCanvasAgg(fig)
    return fig


def save(fig, path):
    """Draw, save as greyscale PNG and return the list of issues found by check()."""
    fig.canvas.draw()
    Image.fromarray(np.asarray(fig.canvas.buffer_rgba())).convert("L").save(path, dpi=(DPI, DPI))
    return check(fig)


def render(panels, path, caption=None, border=True, panel_w=3.6):
    """Render one or more panels side by side with an optional italic caption below. Returns issues."""
    n = len(panels); W = panel_w * n + 0.15 * (n - 1)
    lines = textwrap.wrap(f"‘{caption}’", int(W * 14)) if caption else []
    cap_h = 0.25 + 0.2 * len(lines) if lines else 0.08
    H = panel_w * 0.75 + cap_h
    fig = new_figure(W, H)
    for i, p in enumerate(panels):
        ax = fig.add_axes([i * (panel_w + 0.15) / W, cap_h / H, panel_w / W, panel_w * 0.75 / H])
        draw_panel(ax, p, border=border or n > 1)
    if lines:
        fig.text(0.5, cap_h / H * 0.45, "\n".join(lines), ha="center", va="center", fontsize=10.5, style="italic", family="DejaVu Serif")
    return save(fig, path)


def _undrawn(fig):
    """Tick labels that matplotlib creates but does not draw: outside the view range, or on a hidden axis."""
    out = set()
    for ax in fig.axes:
        for axis in (ax.xaxis, ax.yaxis):
            lo, hi = sorted(axis.get_view_interval())
            for tick in axis.get_major_ticks() + axis.get_minor_ticks():
                if not ax.axison or not lo - 1e-9 <= tick.get_loc() <= hi + 1e-9:
                    out |= {tick.label1, tick.label2}
    return out


def _covers(a, b, px):
    return min(a.x1, b.x1) - max(a.x0, b.x0) > px and min(a.y1, b.y1) - max(a.y0, b.y0) > px


def check(fig):
    """Text must not overlap other text, cover a face or leave the figure; bubbles must not overlap; ≤ 15 words each."""
    issues = []
    renderer = fig.canvas.get_renderer()
    width, height, px = fig.bbox.width, fig.bbox.height, fig.dpi / 50
    undrawn = _undrawn(fig)
    texts = [(t, t.get_window_extent(renderer)) for t in fig.findobj(Text) if t.get_visible() and t.get_text().strip() and t not in undrawn]
    shapes = lambda gid: [p.get_window_extent(renderer) for p in fig.findobj(mp.Patch) if p.get_gid() == gid]
    heads, bubbles = shapes("head"), shapes("bubble")
    for i, (t, b) in enumerate(texts):
        name = t.get_text()[:25].replace("\n", " ")
        if b.x0 < -px or b.x1 > width + px or b.y0 < -px or b.y1 > height + px:
            issues.append(f"text outside figure: '{name}'")
        if t.get_gid() == "overflow":
            issues.append(f"text too long for its object: '{name}' (shorten it or enlarge the object)")
        if t.get_gid() == "speech" and len(t.get_text().split()) > 15:
            issues.append(f"bubble longer than 15 words: '{name}'")
        if any(_covers(b, h, 2 * px) for h in heads):
            issues.append(f"text covers a face: '{name}' (move the object, bubble or person)")
        issues += [f"overlap: '{name}' / '{t2.get_text()[:25]}'" for t2, b2 in texts[i + 1:] if _covers(b, b2, px)]
    for i, b in enumerate(bubbles):
        if any(_covers(b, other, 4 * px) for other in bubbles[i + 1:]):
            issues.append('two speech bubbles overlap (set "pos" on one, or move the speakers apart)')
    return issues
