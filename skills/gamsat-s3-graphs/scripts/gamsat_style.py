"""ACER-style matplotlib helpers for GAMSAT Section 3 figures (rules in references/style-guide.md).

    setup("cbt")                                   or "print"
    fig, ax = new_fig()
    ax.plot(x, y, **series(0)); axis_titles(ax, "time (min)", "concentration (mmol L⁻¹)")
    issues = save(fig, "fig1.png", "Figure 1")     [] when every automatic check passes
"""
import os, re
import numpy as np

DPI, CHECK_DPI = 300, 100  # the user's copy, and the small copy that Claude looks at
STYLE = {"name": "cbt"}
GREYS = ["#000000", "#4d4d4d", "#000000", "#808080", "#b3b3b3"]
DASHES = ["-", (0, (6, 3)), (0, (1, 2)), (0, (6, 2, 1, 2)), "-"]
MARKERS = [("o", "black"), ("o", "white"), ("s", "black"), ("s", "white"), ("^", "black")]
AXIS_TITLE = re.compile(r".+\(.+\)\s*$|(%|relative|fraction|pH|log|ln|1/|absorbance|response)", re.I)
NONE = (None, "None", "none", " ", "")


def setup(style="cbt"):
    """Choose the CBT (sans-serif, grey series, light grid) or print (serif, black) look."""
    STYLE["name"] = style


def new_fig(w=3.6, h=2.6, ncols=1, nrows=1):
    import matplotlib  # here, because it is slow to start and units without a figure don't need it
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.figure import Figure
    serif = STYLE["name"] == "print"
    matplotlib.rcParams.update({
        "font.family": "serif" if serif else "sans-serif",
        "font.serif": ["DejaVu Serif", "Times New Roman"],
        "font.sans-serif": ["DejaVu Sans", "Arial", "Helvetica"],
        "mathtext.fontset": "stix" if serif else "dejavusans",
        "font.size": 9, "axes.labelsize": 9.5, "xtick.labelsize": 8.5, "ytick.labelsize": 8.5,
        "legend.fontsize": 8.5, "axes.linewidth": 0.6, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
        "xtick.major.size": 3, "ytick.major.size": 3, "xtick.direction": "out", "ytick.direction": "out",
        "axes.spines.top": serif, "axes.spines.right": serif, "lines.linewidth": 1.2,
        "legend.frameon": not serif, "legend.edgecolor": "black", "legend.fancybox": False,
        "legend.framealpha": 1, "figure.facecolor": "white",
    })
    fig = Figure(figsize=(w, h), dpi=DPI)
    FigureCanvasAgg(fig)
    ax = fig.subplots(nrows, ncols)
    if STYLE["name"] == "cbt":
        for a in np.atleast_1d(ax).ravel():
            a.grid(True, color="#d0d0d0", linestyle=(0, (3, 3)), linewidth=0.5)
            a.set_axisbelow(True)
    return fig, ax


def patch(ax, kind, *args, **kw):
    """Add a matplotlib patch, such as "Rectangle", and return it."""
    import matplotlib.patches
    return ax.add_patch(getattr(matplotlib.patches, kind)(*args, **kw))


def markers(i):
    """Marker kwargs for measured points of series i."""
    shape, fill = MARKERS[i]
    return {"marker": shape, "markerfacecolor": fill, "markeredgecolor": "black", "markersize": 4.5, "markeredgewidth": 0.8}


def series(i, points=False):
    """Line kwargs for series i in ACER order (solid, dashed, dotted, dash-dot, light); points=True adds markers."""
    kw = {"color": GREYS[i] if STYLE["name"] == "cbt" else "black", "linestyle": DASHES[i], "linewidth": 1.2}
    return kw | markers(i) if points else kw


def axis_titles(ax, xlabel, ylabel):
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)


def marks(axis, major, minor=None):
    """Labelled marks at every `major` units (every decade on a log axis), so that the values a question needs can be read."""
    from matplotlib.ticker import LogLocator, MultipleLocator, NullFormatter
    if axis.get_scale() == "log":
        axis.set_major_locator(LogLocator(numticks=20)); axis.set_minor_locator(LogLocator(subs=range(2, 10), numticks=20)); axis.set_minor_formatter(NullFormatter())
    else:
        axis.set_major_locator(MultipleLocator(major))
        if minor:
            axis.set_minor_locator(MultipleLocator(minor))


def _texts(fig):
    """Every text that is actually drawn; tick labels outside the view range are not."""
    out = list(fig.texts)
    for ax in fig.axes:
        out += ax.texts + [ax.title, ax._left_title]
        legend = ax.get_legend()
        if legend:
            out += legend.get_texts()
        if not ax.axison:
            continue
        for axis in (ax.xaxis, ax.yaxis):
            out.append(axis.label)
            lo, hi = sorted(axis.get_view_interval())
            slack = 1e-9 * (hi - lo)
            for tick in axis.get_major_ticks():
                if lo - slack <= tick.get_loc() <= hi + slack:
                    out += [tick.label1, tick.label2]
    return [t for t in out if t.get_visible() and t.get_text().strip()]


def _line_hits(line, text, box):
    """True if a line or marker runs through a label, which makes the label unreadable."""
    if text.get_bbox_patch() is not None and text.get_zorder() > line.get_zorder():
        return False
    box = box.padded(-0.18 * box.height)
    if line.get_clip_on():
        box = box.intersection(box, line.axes.bbox)
    if box is None:
        return False
    path = line.get_path().transformed(line.get_transform())
    if line.get_linestyle() in NONE:
        return any(box.contains(*v) for v in path.vertices)
    return path.intersects_bbox(box, filled=False)


def check_figure(fig, kind="graph"):
    """Automatic checks on a drawn figure. kind='graph' also checks axis titles."""
    issues = []
    px = fig.dpi / 100
    renderer = fig.canvas.get_renderer()
    width, height = fig.bbox.width, fig.bbox.height
    boxes = [(t, t.get_window_extent(renderer)) for t in _texts(fig)]
    for i, (t, b) in enumerate(boxes):
        name = t.get_text()[:20]
        if t.get_fontsize() < 7:
            issues.append(f"font below 7 pt: '{name}'")
        if b.x0 < -px or b.y0 < -px or b.x1 > width + px or b.y1 > height + px:
            issues.append(f"text outside figure: '{name}'")
        for t2, b2 in boxes[i + 1:]:
            if min(b.x1, b2.x1) - max(b.x0, b2.x0) > 1.5 * px and min(b.y1, b2.y1) - max(b.y0, b2.y0) > 1.5 * px:
                issues.append(f"overlap: '{name}' / '{t2.get_text()[:20]}'")
    for ax in fig.axes:
        for line in ax.lines:
            if line.get_visible():
                issues += [f"line through text: '{t.get_text()[:20]}'" for t, b in boxes if _line_hits(line, t, b)]
    for ax in fig.axes:
        if ax.get_legend():
            box = ax.get_legend().get_window_extent(renderer)
            drawn = [(path.transformed(x.get_transform()), x in a.lines and x.get_linestyle() in NONE) for a in fig.axes for x in [*a.lines, *a.collections] for path in (x.get_paths() if x in a.collections else [x.get_path()])]
            hidden = any(any(box.contains(*v) for v in path.vertices) if points else path.intersects_bbox(box, filled=False) for path, points in drawn)
            issues += ["legend covers data"] * (hidden or any(p.get_window_extent(renderer).overlaps(box) for p in ax.patches))
    if kind == "graph":
        place = lambda ax: tuple(np.round(ax.get_position().bounds, 3))
        xlabels = {place(ax): ax.get_xlabel() for ax in fig.axes if ax.get_xlabel()}
        for ax in fig.axes:
            for title in (ax.get_xlabel() or xlabels.get(place(ax), ""), ax.get_ylabel()):
                if not title:
                    issues.append("missing axis title")
                elif not AXIS_TITLE.match(title):
                    issues.append(f"axis title without '(unit)': '{title}'")
    return issues


def _unclip_edge_markers(ax):
    """Markers sitting on the axis limits would otherwise be cut in half."""
    (x0, x1), (y0, y1) = sorted(ax.get_xlim()), sorted(ax.get_ylim())
    for line in ax.lines:
        x, y = np.asarray(line.get_xdata(), float), np.asarray(line.get_ydata(), float)
        if line.get_marker() not in NONE and line.get_transform() == ax.transData and x.size \
                and x.min() >= x0 and x.max() <= x1 and y.min() >= y0 and y.max() <= y1:
            line.set(clip_on=False, zorder=3)


def save_png(im, path, small=1):
    """Save a greyscale picture for the user, and a copy shrunk by this factor as check_<name> for Claude to look at."""
    im = im.convert("L"); im.save(path, dpi=(DPI, DPI))
    im.resize((round(im.width * small), round(im.height * small)), 1).save(os.path.join(os.path.dirname(path), "check_" + os.path.basename(path)))


def save(fig, path, caption=None, kind="graph"):
    """Add a bold centred caption below, run the checks, save as 8-bit greyscale PNG. Returns the list of issues."""
    fig.tight_layout(rect=(0, 0.07 if caption else 0, 1, 1))
    if caption:
        fig.text(0.5, 0.012, caption, ha="center", va="bottom", fontsize=10, fontweight="bold")
    for ax in fig.axes:
        _unclip_edge_markers(ax)
    fig.canvas.draw()
    from PIL import Image
    save_png(Image.fromarray(np.asarray(fig.canvas.buffer_rgba())), path, CHECK_DPI / DPI)
    return check_figure(fig, kind)


def round_sig(x, sig=2):
    return float(f"{x:.{sig}g}")
