"""Diagram-type Section 3 generators (circuits, optics, mechanics, structures)."""
import math, os
from gamsat_style import setup, new_fig, patch, save, save_png
from unit import Unit, text_q


def _blank(w=3.6, h=2.6):
    fig, ax = new_fig(w, h)
    ax.set_aspect("equal"); ax.axis("off"); ax.grid(False)
    return fig, ax


def _resistor(ax, x0, y0, x1, y1, label):
    L = math.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / L, (y1 - y0) / L; nx, ny = -uy, ux
    a, b = 0.5 * L - 0.35, 0.5 * L + 0.35
    pts = [(x0, y0), (x0 + ux * a, y0 + uy * a)]
    for k in range(7):
        s = a + (k + 0.5) * (b - a) / 7; sgn = 1 if k % 2 == 0 else -1
        pts.append((x0 + ux * s + nx * 0.12 * sgn, y0 + uy * s + ny * 0.12 * sgn))
    pts += [(x0 + ux * b, y0 + uy * b), (x1, y1)]
    ax.plot(*zip(*pts), color="black", lw=1.0)
    ax.text((x0 + x1) / 2 + nx * 0.3, (y0 + y1) / 2 + ny * 0.3, label, ha="center", va="center", fontsize=8.5)


def _cell(ax, x, y0, y1, label):
    ym = (y0 + y1) / 2
    ax.plot([x, x], [y0, ym - 0.08], color="black", lw=1.0); ax.plot([x, x], [ym + 0.08, y1], color="black", lw=1.0)
    ax.plot([x - 0.25, x + 0.25], [ym + 0.08, ym + 0.08], color="black", lw=1.2)
    ax.plot([x - 0.12, x + 0.12], [ym - 0.08, ym - 0.08], color="black", lw=2.4)
    ax.text(x - 0.35, ym, label, ha="right", va="center", fontsize=8.5)


def gen_circuit(rng, out, style):
    setup(style)
    E = rng.choice([6.0, 9.0, 12.0]); r = rng.choice([0.5, 1.0]); R1 = rng.choice([2.0, 3.0, 4.0]); R2, R3 = rng.choice([(6.0, 3.0), (12.0, 6.0), (4.0, 4.0), (10.0, 15.0)])
    fig, ax = _blank(3.6, 2.6)
    _cell(ax, 0, 0, 2, f"E = {E:g} V\nr = {r:g} Ω")
    ax.plot([0, 0, 1], [2, 2.6, 2.6], color="black", lw=1); _resistor(ax, 1, 2.6, 2.6, 2.6, f"R₁ = {R1:g} Ω")
    k = dict(color="black", lw=1)
    ax.plot([2.6, 3.2, 3.2], [2.6, 2.6, 2.0], **k)
    ax.plot([2.4, 4.0], [2.0, 2.0], **k); ax.plot([2.4, 4.0], [0.6, 0.6], **k)
    _resistor(ax, 2.4, 2.0, 2.4, 0.6, ""); _resistor(ax, 4.0, 2.0, 4.0, 0.6, "")
    ax.text(2.05, 1.3, f"R₃ = {R3:g} Ω", fontsize=8.5, va="center", ha="right")
    ax.text(4.35, 1.3, f"R₂ = {R2:g} Ω", fontsize=8.5, va="center", ha="left")
    ax.plot([3.2, 3.2, 0, 0], [0.6, -0.2, -0.2, 0], **k)
    ax.set_xlim(-1.6, 5.8); ax.set_ylim(-0.5, 3.0)
    f1 = os.path.join(out, "figure1.png"); iss = save(fig, f1, "Figure 1", kind="diagram")
    data = {"E": E, "r": r, "R1": R1, "R2": R2, "R3": R3}
    u = Unit("circuit", "A sensor heater circuit", "physics – electricity",
             f"Figure 1 shows a cell of emf E and internal resistance r connected to three resistors. For resistors in series and in parallel:",
             formulas=["R_series = R₁ + R₂ + …        1/R_parallel = 1/R₁ + 1/R₂ + …        V = IR"], figures=[(f1, "Figure 1")],
             data=data, render_issues=iss, style=style)
    return u


def gen_ray_optics(rng, out, style):
    setup(style)
    f = rng.choice([10.0, 12.0, 15.0]); u_ = f * rng.choice([1.5, 2.0, 3.0]); v = 1 / (1 / f - 1 / u_); M = v / u_; h = 4.0
    fig, ax = _blank(3.8, 2.2)
    ax.axhline(0, color="black", lw=0.6)
    half = max(h, h * M) + 2.5; patch(ax, "Ellipse", (0, 0), 1.2, 2 * half, fill=False, lw=1.0)
    for x, off, va in ((-f, (0, -5), "top"), (f, (4, 4), "bottom")):  # each on the side without rays
        ax.plot([x], [0], "k|", ms=6); ax.annotate("F", (x, 0), xytext=off, textcoords="offset points", ha="center", va=va, fontsize=8.5)
    ax.annotate("", xy=(-u_, h), xytext=(-u_, 0), arrowprops=dict(arrowstyle="-|>", lw=1.2, color="black", shrinkA=0, shrinkB=0))
    ax.text(-u_, h + 0.8, "object", ha="center", fontsize=8)
    ax.annotate("", xy=(v, -h * M), xytext=(v, 0), arrowprops=dict(arrowstyle="-|>", lw=1.2, color="#4d4d4d", shrinkA=0, shrinkB=0))
    ax.text(v, -h * M - 1.6, "image", ha="center", fontsize=8)
    ax.plot([-u_, 0, v], [h, h, -h * M], color="black", lw=0.8); ax.plot([-u_, v], [h, -h * M], color="black", lw=0.8)
    ax.set_xlim(-u_ - 5, v + 6); ax.set_ylim(-half - 0.5, half + 0.5)
    f1 = os.path.join(out, "figure1.png"); iss = save(fig, f1, "Figure 1", kind="diagram")
    data = {"f": f, "u": u_, "v": v, "M": M}
    un = Unit("ray_optics", "A magnifier in a microscope camera", "physics – optics",
              f"Figure 1 shows an object standing {u_:g} cm in front of a converging lens (focal length {f:g} cm) and the real image it forms. Treat the lens as thin. "
              "For a thin lens, with u the object distance and v the image distance (both positive for a real object and real image):",
              formulas=["1/f = 1/u + 1/v        magnification m = v/u"], figures=[(f1, "Figure 1")], data=data, render_issues=iss, style=style)
    un.questions.append(text_q(rng, "If the object were moved to a point between F and the lens, the image would be",
        "virtual, upright and enlarged.", [("real, inverted and diminished.", "true only for u > 2f"), ("real, inverted and enlarged.", "true for f < u < 2f"),
                                          ("not formed at all.", "only at u = f is the image at infinity")],
        skill="apply rule", topic="physics – optics",
        solution="With u < f, 1/v = 1/f – 1/u is negative: a virtual image on the object's side, upright and magnified.",
        shortcut="Inside F, a converging lens is a magnifying glass."))
    return un


def gen_free_body(rng, out, style):
    setup(style)
    th = rng.choice([20, 25, 30, 35]); m = rng.choice([2.0, 4.0, 5.0]); mu = rng.choice([0.20, 0.25, 0.30]); g = 9.8
    t = math.radians(th)
    fig, ax = _blank(3.6, 2.4)
    L = 6; ax.plot([0, L * math.cos(t), L * math.cos(t), 0], [0, L * math.sin(t), 0, 0], color="black", lw=1)
    cx, cy = 4 * math.cos(t), 4 * math.sin(t); size = 1.4  # length of mg; N and F are drawn to the same scale
    patch(ax, "Rectangle", (cx - 0.5, cy), 1.0, 0.7, angle=th, rotation_point=(cx, cy), fill=False, lw=1.0)
    bx, by = cx - 0.15 * math.sin(t) + 0.0, cy + 0.35 / math.cos(t)
    arrow = lambda dx, dy, lab, off: (ax.annotate("", xy=(bx + dx, by + dy), xytext=(bx, by), arrowprops=dict(arrowstyle="-|>", lw=1.1, facecolor="black", shrinkA=0, shrinkB=0, mutation_scale=7)),
                                      ax.text(bx + dx + off[0], by + dy + off[1], lab, fontsize=8.5, va="center"))
    n_, f_ = size * math.cos(t), size * mu * math.cos(t)
    arrow(0, -size, "mg", (0.12, 0.05)); arrow(-n_ * math.sin(t), n_ * math.cos(t), "N", (-0.3, 0.2)); arrow(f_ * math.cos(t), f_ * math.sin(t), "F", ((0.65 - f_) * math.cos(t), (0.65 - f_) * math.sin(t)))  # just clear of the crate
    patch(ax, "Arc", (0, 0), 2, 2, theta1=0, theta2=th, lw=0.8); ax.text(1.1, 0.12, f"θ = {th}°", fontsize=8.5)
    ax.set_xlim(-0.5, L * math.cos(t) + 0.8); ax.set_ylim(-0.5, max(L * math.sin(t), by + n_ * math.cos(t)) + 0.5)
    f1 = os.path.join(out, "figure1.png"); iss = save(fig, f1, "Figure 1", kind="diagram")
    data = {"th": th, "m": m, "mu": mu, "g": g}
    u = Unit("free_body", "A crate on a loading ramp", "physics – mechanics",
             f"A {m:g} kg crate is released from rest and slides down a ramp inclined at θ = {th}° to the horizontal (Figure 1). The forces on it are its weight mg, the normal force N "
             f"and friction F acting up the slope, where F = μN and μ = {mu}. Take g = 9.8 m s⁻²; sin {th}° = {math.sin(t):.2f}, cos {th}° = {math.cos(t):.2f}.",
             figures=[(f1, "Figure 1")], data=data, render_issues=iss, style=style)
    return u


MOLS = [("serotonin", "NCCc1c[nH]c2ccc(O)cc12"), ("ephedrine", "CNC(C)C(O)c1ccccc1"), ("salicylic acid", "OC(=O)c1ccccc1O"),
        ("threonine", "CC(O)C(N)C(=O)O"), ("menthol", "CC(C)C1CCC(C)CC1O"), ("lactic acid", "CC(O)C(=O)O"), ("dopamine", "NCCc1ccc(O)c(O)c1"),
        ("citric acid", "OC(=O)CC(O)(CC(=O)O)C(=O)O"), ("isoleucine", "CCC(C)C(N)C(=O)O"), ("paracetamol", "CC(=O)Nc1ccc(O)cc1")]


def gen_structures(rng, out, style):
    try:
        from rdkit import Chem
        from rdkit.Chem import Draw, rdMolDescriptors
        from matplotlib.font_manager import findfont
        from PIL import Image, ImageDraw, ImageFont
    except ImportError as e:
        raise RuntimeError("RDKit not installed: use the hand-drawn SVG route in references/svg-fallback.md") from e
    while True:  # one molecule must have the most donors
        picks = rng.sample(MOLS, 4); mols = [Chem.MolFromSmiles(s) for _, s in picks]
        donors = [rdMolDescriptors.CalcNumLipinskiHBD(m) for m in mols]
        if donors.count(max(donors)) == 1:
            break
    opts = Draw.MolDrawOptions(); opts.useBWAtomPalette(); opts.legendFontSize = 36; opts.bondLineWidth = 4; opts.maxFontSize = 80
    img = Draw.MolsToGridImage(mols, molsPerRow=2, subImgSize=(600, 480), legends=["I", "II", "III", "IV"], drawOptions=opts)
    page = Image.new("L", (img.width, img.height + 80), 255); page.paste(img.convert("L"))
    ImageDraw.Draw(page).text((img.width / 2, img.height + 36), "Figure 1", fill=0, anchor="mm",
                              font=ImageFont.truetype(findfont("DejaVu Sans:bold"), 48))
    f1 = os.path.join(out, "figure1.png"); save_png(page, f1, 0.5)
    stereo = [len(Chem.FindMolChiralCenters(m, includeUnassigned=True, useLegacyImplementation=False)) for m in mols]
    data = {"smiles": [s for _, s in picks], "names": [n for n, _ in picks], "donors": donors, "stereocentres": stereo}
    u = Unit("structures", "Small molecules in a drug-screening library", "chemistry – organic structure",
             "Figure 1 shows four molecules, I–IV, from a screening library. Hydrogen atoms bonded to carbon are not shown. "
             "In this unit a hydrogen-bond donor is an O–H or N–H group (each such H counts once), and a stereocentre is a carbon atom bonded to four different groups.",
             figures=[(f1, "Figure 1")], data=data, style=style)
    return u
