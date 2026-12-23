"""Black-and-white editorial line-art cartoons from a scene spec (format: references/scene-spec.md).
World coordinates of a panel: x 0–10, y 0–7.5, floor at y = 1."""
import math, textwrap
import matplotlib
import matplotlib.patches as mp
import numpy as np
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from matplotlib.text import Text
from PIL import Image
from people import INK, LW, hatch, person, rng, shape, stroke

matplotlib.rcParams["text.parse_math"] = False
DPI = 200


def line(ax, xs, ys, lw=LW, zorder=4, color=INK):
    stroke(ax, list(zip(xs, ys)), lw, color, smooth=False, z=zorder)


def circle(ax, x, y, r, fill="white", lw=LW):
    return shape(ax, [(x + r * math.cos(t), y + r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 16, endpoint=False)], fill, lw, z=3)


def rect(ax, x, y, w, h, fill="white", lw=LW, z=2):
    return shape(ax, [(x, y), (x + w, y), (x + w, y + h), (x, y + h)], fill, lw, smooth=False, z=z)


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


def desk(ax, x, y=1, w=2.2, text=None):
    l, r = x - w / 2, x + w / 2
    hatch(ax, [(l, y - 0.25), (r + 0.3, y - 0.25), (r + 0.1, y + 0.02), (l + 0.1, y + 0.02)], 8, 0.09, 0.7)
    front = rect(ax, l + 0.12, y, w - 0.24, 1.0)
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


def eye_chart(ax, x, y=4.2):
    rect(ax, x - 0.6, y, 1.2, 1.9)
    for text, dy, size in (("E", 1.5, 12), ("F P", 0.98, 8), ("T O Z", 0.6, 6), ("L P E D", 0.3, 4.5)):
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
           "cliff": cliff, "bed": bed, "box": box, "newspaper": newspaper, "plant": plant, "crowd": crowd, "arrow": arrow, "eye_chart": eye_chart}


def clinic(ax):
    stroke(ax, [(0.1, 1.95), (9.9, 1.95)], 0.7, smooth=False); stroke(ax, [(0.1, 1.8), (9.9, 1.8)], 0.7, smooth=False)
    rect(ax, 8.2, 1.35, 1.45, 4.4, lw=0.9); rect(ax, 8.33, 1.35, 1.19, 4.27, lw=0.7); circle(ax, 8.5, 3.4, 0.07, lw=0.8)
    stroke(ax, [(0.1, 6.5), (2.6, 6.5)], 1.0, smooth=False)
    folds = [(0.15, 6.5), (0.12, 1.5), (0.5, 1.35), (0.85, 1.5), (1.2, 1.35), (1.55, 1.5), (1.9, 1.38), (2.0, 6.5)]
    shape(ax, folds, w=0.8, smooth=False)
    for k in range(6):
        stroke(ax, [(0.42 + 0.27 * k, 6.45), (0.38 + 0.28 * k, 4), (0.44 + 0.27 * k, 1.6)], 0.7)


SETTINGS = {"clinic": clinic}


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


def _layer(ax, base, draw, *args, **kw):
    """Run draw and keep everything it adds in one layer, so a whole element is in front of or behind another."""
    old = set(ax.get_children())
    out = draw(ax, *args, **kw)
    for a in ax.get_children():
        if a not in old:
            a.set_zorder(base + a.get_zorder() / 100)
    return out


def draw_panel(ax, panel, border=True):
    ax.set_xticks([]); ax.set_yticks([])
    ax.set_xlim(0, 10); ax.set_ylim(0, 7.5); ax.set_aspect("equal"); ax.axis("off")
    rng.seed("panel")
    if border:
        _layer(ax, 100, line, [0.05, 9.95, 9.95, 0.05, 0.05], [0.05, 0.05, 7.45, 7.45, 0.05], lw=1.2)
    if panel.get("setting", "none") != "none":
        _layer(ax, 1, SETTINGS[panel["setting"]])
    if panel.get("floor", True):
        _layer(ax, 0, line, [0.05, 9.95], [1.35 if panel.get("setting", "none") != "none" else 1] * 2, lw=1.0)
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
