"""Section 1 charts in print style. Loaded only when a unit has a chart, because matplotlib is slow to start."""
import textwrap
import matplotlib
import numpy as np
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from matplotlib.text import Text
from PIL import Image
from cartoon import DPI, _covers, save

DASHES = ["-", (0, (6, 3)), (0, (1, 2)), (0, (6, 2, 1, 2))]
FILLS = [("black", None), ("white", None), ("#999999", "///"), ("#d9d9d9", "...")]
POINTS = [("o", "black"), ("o", "white"), ("s", "black"), ("s", "white")]


def new_figure(w, h):
    fig = Figure(figsize=(w, h), dpi=DPI, facecolor="white")
    FigureCanvasAgg(fig)
    return fig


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


def check(fig):
    """Text must not overlap other text or leave the figure."""
    issues, px, undrawn = [], DPI / 50, _undrawn(fig)
    texts = [(t.get_text()[:25].replace("\n", " "), t.get_window_extent().extents) for t in fig.findobj(Text) if t.get_visible() and t.get_text().strip() and t not in undrawn]
    for i, (name, b) in enumerate(texts):
        if min(b[:2]) < -px or b[2] > fig.bbox.width + px or b[3] > fig.bbox.height + px:
            issues.append(f"text outside figure: '{name}'")
        issues += [f"overlap: '{name}' / '{other}'" for other, b2 in texts[i + 1:] if _covers(b, b2, px)]
    return issues


def _radar(spec):
    fig = new_figure(4.4, 3.6); ax = fig.add_subplot(polar=True)
    angles = np.linspace(0, 2 * np.pi, len(spec["categories"]), endpoint=False).tolist()
    for (name, values), dash in zip(spec["series"].items(), DASHES):
        ax.plot(angles + angles[:1], values + values[:1], color="black", lw=1.1, ls=dash, label=name)
    ax.set_xticks(angles, [textwrap.fill(c, 12, break_long_words=False) for c in spec["categories"]], fontsize=8); ax.tick_params(axis="x", pad=3)
    for text, angle in zip(ax.get_xticklabels(), angles):
        side = np.cos(angle)
        text.set(ha="left" if side > 0.1 else "right" if side < -0.1 else "center")
    ax.set_yticklabels([]); ax.grid(color="#bbbbbb", lw=0.5)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, -0.32), ncol=2, fontsize=8, frameon=False)
    return fig


def _quadrant(spec):
    fig = new_figure(3.8, 3.4); ax = fig.add_subplot(); ax.axis("off")
    for a, b in (((1, 0), (-1, 0)), ((0, 1), (0, -1))):
        ax.annotate("", a, b, arrowprops=dict(arrowstyle="<|-|>", lw=1))
    left, right, bottom, top = spec["axes"]
    wrap = lambda s: textwrap.fill(s, 14, break_long_words=False)
    ax.text(1.05, 0, wrap(right), ha="left", va="center", fontsize=8); ax.text(-1.05, 0, wrap(left), ha="right", va="center", fontsize=8)
    ax.text(0, 1.05, top, ha="center", va="bottom", fontsize=8); ax.text(0, -1.05, bottom, ha="center", va="top", fontsize=8)
    for name, x, y in (("I", -0.5, 0.5), ("II", 0.5, 0.5), ("III", -0.5, -0.5), ("IV", 0.5, -0.5)):
        ax.text(x, y, name, ha="center", va="center", fontsize=10)
    ax.set_xlim(-2.1, 2.1); ax.set_ylim(-1.25, 1.25)
    return fig


def _bar(spec):
    fig = new_figure(3.8, 2.8); ax = fig.add_subplot(); cats, series = spec["categories"], spec["series"]
    width = 0.8 / len(series); x = np.arange(len(cats))
    for i, ((name, values), (fill, hatch)) in enumerate(zip(series.items(), FILLS)):
        ax.bar(x + (i - (len(series) - 1) / 2) * width, values, width, color=fill, edgecolor="black", lw=0.6, label=name, hatch=hatch)
    ax.set_xticks(x, [textwrap.fill(c, max(6, 52 // len(cats)), break_long_words=False) for c in cats], fontsize=8)
    ax.set_ylabel(spec["ylabel"])
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1), ncol=2 if len(series) > 2 else len(series), fontsize=8, frameon=False)
    return fig


def _dotplot(spec):
    fig = new_figure(3.8, 2.8); ax = fig.add_subplot(); cats, series = spec["categories"], spec["series"]
    y = np.arange(len(cats))[::-1]
    values = np.array(list(series.values()), float)
    ax.hlines(y, values.min(axis=0), values.max(axis=0), color="black", lw=0.6, ls=":")
    for name, row, (shape, fill) in zip(series, values, POINTS):
        ax.plot(row, y, shape, ms=5, mfc=fill, mec="black", label=name)
    ax.set_yticks(y, [textwrap.fill(c, 20) for c in cats], fontsize=8)
    ax.set_xlabel(spec["xlabel"])
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1), ncol=2 if len(series) > 2 else len(series), fontsize=8, frameon=False)
    return fig


CHARTS = {"bar": _bar, "dotplot": _dotplot, "radar": _radar, "quadrant": _quadrant}


def chart(spec, path):
    """S1 chart in print style with its titled caption above."""
    matplotlib.rcParams.update({"font.family": "serif", "font.serif": ["DejaVu Serif", "Times New Roman"], "font.size": 9,
                                "axes.linewidth": 0.6, "axes.spines.top": False, "axes.spines.right": False})
    fig = CHARTS[spec["kind"]](spec)
    caption = textwrap.wrap(spec["caption"], 44)
    fig.tight_layout(rect=(0, 0, 1, 0.97 - 0.055 * len(caption)))
    fig.text(0.5, 0.985, "\n".join(caption), ha="center", va="top", fontsize=9.5, fontweight="bold")
    fig.canvas.draw(); save(Image.fromarray(np.asarray(fig.canvas.buffer_rgba())).convert("L"), path)
    return check(fig)
