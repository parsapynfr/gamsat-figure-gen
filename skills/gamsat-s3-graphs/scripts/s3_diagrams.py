"""Diagram-type Section 3 generators (circuits, optics, mechanics, structures)."""
import math, os
import matplotlib.patches as mp
from matplotlib.font_manager import findfont
from PIL import Image, ImageDraw, ImageFont
from gamsat_style import setup, new_fig, save
from unit import Unit, numeric_q, text_q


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
    Rp = R2 * R3 / (R2 + R3); Rt = R1 + Rp + r; I = E / Rt; I2 = I * R3 / (R2 + R3)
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
    u.questions.append(numeric_q("The current supplied by the cell is closest to",
        I, [(E / (R1 + R2 + R3 + r), "added R₂ and R₃ in series"), (E / (R1 + Rp), "ignored the internal resistance"), (E / R1, "used R₁ only"),
             (E / (R1 + R2 + r), "left out R₃"), (E / (R1 + R3 + r), "left out R₂"), (E / (Rp + r), "left out R₁")],
        2, "A", skill="rearrange formula", topic="physics – electricity",
        solution=f"R₂∥R₃ = {Rp:.2f} Ω; total = {R1:g} + {Rp:.2f} + {r:g} = {Rt:.2f} Ω; I = {E:g}/{Rt:.2f} = {I:.2f} A.",
        shortcut="Parallel pair is smaller than the smaller resistor; total ≈ a few ohms.",
        recompute="data['E']/(data['R1']+data['R2']*data['R3']/(data['R2']+data['R3'])+data['r'])"))
    u.questions.append(numeric_q("The current through R₂ is closest to",
        I2, [(I * R2 / (R2 + R3), "shared current in proportion to resistance instead of inversely"), (I, "gave the total current"), (I / 2, "split current equally"),
             (I2 / 2, "halved the current twice"), (E / (R1 + R2 + R3 + r), "treated all of the resistors as in series"), (E / R2, "put the whole e.m.f. across R₂"), (E / (R2 + r), "left out R₁")],
        2, "A", skill="rearrange formula", topic="physics – electricity",
        solution=f"Current divides inversely with resistance: I₂ = I × R₃/(R₂ + R₃) = {I:.2f} × {R3:g}/{R2+R3:g} = {I2:.2f} A.",
        shortcut="More current takes the smaller resistor.",
        recompute="data['E']/(data['R1']+data['R2']*data['R3']/(data['R2']+data['R3'])+data['r'])*data['R3']/(data['R2']+data['R3'])"))
    u.questions.append(text_q(rng, "If R₃ were removed (leaving a gap), the potential difference across the terminals of the cell would",
        "increase.", [("decrease.", "less current means less voltage lost inside the cell"), ("stay the same.", "terminal pd depends on current through r"),
                      ("fall to zero.", "current still flows through R₁ and R₂")],
        skill="trend/compare", topic="physics – electricity",
        solution="Removing R₃ raises total resistance, lowers I, so less is lost across r: V = E – Ir rises.",
        shortcut="Less current → terminal pd closer to E."))
    return u


def gen_ray_optics(rng, out, style):
    setup(style)
    f = rng.choice([10.0, 12.0, 15.0]); u_ = f * rng.choice([1.5, 2.0, 3.0]); v = 1 / (1 / f - 1 / u_); M = v / u_; h = 4.0
    fig, ax = _blank(3.8, 2.2)
    ax.axhline(0, color="black", lw=0.6)
    ax.add_patch(mp.Ellipse((0, 0), 1.2, 16, fill=False, lw=1.0))
    for x, off, va in ((-f, (0, -5), "top"), (f, (4, 4), "bottom")):
        ax.plot([x], [0], "k|", ms=6); ax.annotate("F", (x, 0), xytext=off, textcoords="offset points", ha="center", va=va, fontsize=8.5)
    ax.annotate("", xy=(-u_, h), xytext=(-u_, 0), arrowprops=dict(arrowstyle="-|>", lw=1.2, color="black"))
    ax.text(-u_, h + 0.8, "object", ha="center", fontsize=8)
    ax.annotate("", xy=(v, -h * M), xytext=(v, 0), arrowprops=dict(arrowstyle="-|>", lw=1.2, color="#4d4d4d", linestyle="--"))
    ax.text(v, -h * M - 1.6, "image", ha="center", fontsize=8)
    ax.plot([-u_, 0, v], [h, h, -h * M], color="black", lw=0.8); ax.plot([-u_, v], [h, -h * M], color="black", lw=0.8)
    ax.set_xlim(-u_ - 5, v + 6); ax.set_ylim(-h * M - 3, h + 3)
    f1 = os.path.join(out, "figure1.png"); iss = save(fig, f1, "Figure 1", kind="diagram")
    data = {"f": f, "u": u_, "v": v, "M": M}
    un = Unit("ray_optics", "A magnifier in a microscope camera", "physics – optics",
              f"Figure 1 (not to scale) shows an object standing {u_:g} cm in front of a converging lens (focal length {f:g} cm) and the real image it forms. Treat the lens as thin. "
              "For a thin lens, with u the object distance and v the image distance (both positive for a real object and real image):",
              formulas=["1/f = 1/u + 1/v        magnification m = v/u"], figures=[(f1, "Figure 1")], data=data, render_issues=iss, style=style)
    un.questions.append(numeric_q("The distance from the lens to the image is closest to",
        v, [(1 / (1 / f + 1 / u_), "added the reciprocals instead of subtracting"), (u_ - f, "subtracted distances"), (f, "assumed the image forms at the focal point"),
             (u_, "assumed that the image is as far away as the object"), (u_ + f, "added the distances"), (2 * f, "assumed that the image is always at twice the focal length"), (2 * v, "gained a factor of two")],
        1, "cm", skill="rearrange formula", topic="physics – optics",
        solution=f"1/v = 1/{f:g} – 1/{u_:g} → v = {v:.1f} cm.",
        shortcut="If u = 2f, v = 2f; further objects give images between f and 2f.",
        recompute="1/(1/data['f']-1/data['u'])"))
    un.questions.append(numeric_q("The magnification of the image is closest to",
        M, [(1 / M, "used u/v"), (M * 2, "doubled"), (v - u_, "subtracted distances") if v > u_ else (u_ / f, "divided u by f"),
             (M / 2, "halved"), (f / u_, "divided f by u"), (v / f, "divided v by f"), (M ** 2, "squared the ratio")],
        2, "", skill="rearrange formula", topic="physics – optics",
        solution=f"m = v/u = {v:.1f}/{u_:g} = {M:.2f}.", shortcut="Image farther than object → enlarged.",
        recompute="(1/(1/data['f']-1/data['u']))/data['u']"))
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
    a = g * (math.sin(t) - mu * math.cos(t)); N = m * g * math.cos(t)
    fig, ax = _blank(3.6, 2.4)
    L = 6; ax.plot([0, L * math.cos(t), L * math.cos(t), 0], [0, L * math.sin(t), 0, 0], color="black", lw=1)
    cx, cy = 3.2 * math.cos(t), 3.2 * math.sin(t)
    sq = mp.Rectangle((cx - 0.5, cy), 1.0, 0.7, angle=th, rotation_point=(cx, cy), fill=False, lw=1.0); ax.add_patch(sq)
    bx, by = cx - 0.15 * math.sin(t) + 0.0, cy + 0.35 / math.cos(t)
    arrow = lambda dx, dy, lab, off: (ax.annotate("", xy=(bx + dx, by + dy), xytext=(bx, by), arrowprops=dict(arrowstyle="-|>", lw=1.1)),
                                      ax.text(bx + dx + off[0], by + dy + off[1], lab, fontsize=8.5))
    n_ = 1.1 * math.cos(t)
    arrow(0, -1.1, "mg", (0.12, 0.0)); arrow(-n_ * math.sin(t), n_ * math.cos(t), "N", (-0.3, 0.1)); arrow(0.8 * math.cos(t), 0.8 * math.sin(t), "F", (0.1, 0))
    ax.text(L * math.cos(t) - 1.3, 0.15, f"θ = {th}°", fontsize=8.5)
    ax.set_xlim(-0.5, L * math.cos(t) + 0.8); ax.set_ylim(-0.5, L * math.sin(t) + 1.2)
    f1 = os.path.join(out, "figure1.png"); iss = save(fig, f1, "Figure 1", kind="diagram")
    data = {"th": th, "m": m, "mu": mu, "g": g}
    u = Unit("free_body", "A crate on a loading ramp", "physics – mechanics",
             f"A {m:g} kg crate slides down a ramp inclined at θ = {th}° to the horizontal (Figure 1). The forces on it are its weight mg, the normal force N "
             f"and friction F acting up the slope, where F = μN and μ = {mu}. Take g = 9.8 m s⁻²; sin {th}° = {math.sin(t):.2f}, cos {th}° = {math.cos(t):.2f}.",
             figures=[(f1, "Figure 1")], data=data, render_issues=iss, style=style)
    u.questions.append(numeric_q("The normal force on the crate is closest to",
        N, [(m * g, "used the full weight"), (m * g * math.sin(t), "used sin instead of cos"), (N * mu, "gave the friction force"),
             (N / g, "left out g"), (m * g / math.cos(t), "divided by cos instead of multiplying"), (m * g * (math.cos(t) + math.sin(t)), "added the two components of the weight")],
        1, "N", skill="rearrange formula", topic="physics – mechanics",
        solution=f"N = mg cos θ = {m:g} × 9.8 × {math.cos(t):.2f} = {N:.1f} N.", shortcut="N is a bit less than mg for a shallow slope.",
        recompute="data['m']*data['g']*math.cos(math.radians(data['th']))"))
    u.questions.append(numeric_q("The acceleration of the crate down the slope is closest to",
        a, [(g * math.sin(t), "ignored friction"), (g * (math.sin(t) + mu * math.cos(t)), "added friction"), (a * m, "gave a force, not acceleration"),
             (a / m, "divided by the mass, which has already cancelled"), (g * math.sin(t) * mu, "multiplied by μ instead of subtracting friction"), (g * mu * math.cos(t), "gave the slowing effect of friction only"), (a / 2, "lost a factor of two")],
        2, "m s⁻²", skill="rearrange formula", topic="physics – mechanics",
        solution=f"a = g(sin θ – μ cos θ) = 9.8({math.sin(t):.2f} – {mu}×{math.cos(t):.2f}) = {a:.2f} m s⁻².",
        shortcut="Mass cancels; it is g × (sin – μ cos).",
        recompute="data['g']*(math.sin(math.radians(data['th']))-data['mu']*math.cos(math.radians(data['th'])))"))
    u.questions.append(text_q(rng, "If a crate of twice the mass but the same material were used, its acceleration down the ramp would",
        "be unchanged.", [("double.", "the driving force doubles but so does the inertia"), ("halve.", "friction also doubles in proportion"), ("fall to zero.", "the ratio of forces is unchanged")],
        skill="rearrange formula", topic="physics – mechanics",
        solution="Every force is proportional to m, so a = g(sin θ – μ cos θ) is independent of mass.", shortcut="Look for m cancelling."))
    return u


MOLS = [("serotonin", "NCCc1c[nH]c2ccc(O)cc12"), ("ephedrine", "CNC(C)C(O)c1ccccc1"), ("salicylic acid", "OC(=O)c1ccccc1O"),
        ("threonine", "CC(O)C(N)C(=O)O"), ("menthol", "CC(C)C1CCC(C)CC1O"), ("lactic acid", "CC(O)C(=O)O"), ("dopamine", "NCCc1ccc(O)c(O)c1"),
        ("citric acid", "OC(=O)CC(O)(CC(=O)O)C(=O)O"), ("isoleucine", "CCC(C)C(N)C(=O)O"), ("paracetamol", "CC(=O)Nc1ccc(O)cc1")]


def gen_structures(rng, out, style):
    try:
        from rdkit import Chem
        from rdkit.Chem import Draw, rdMolDescriptors
    except ImportError as e:
        raise RuntimeError("RDKit not installed: use the hand-drawn SVG route in references/svg-fallback.md") from e
    while True:  # one molecule must have the most donors
        picks = rng.sample(MOLS, 4); mols = [Chem.MolFromSmiles(s) for _, s in picks]
        donors = [rdMolDescriptors.CalcNumLipinskiHBD(m) for m in mols]
        if donors.count(max(donors)) == 1:
            break
    opts = Draw.MolDrawOptions(); opts.useBWAtomPalette(); opts.legendFontSize = 18; opts.bondLineWidth = 2
    img = Draw.MolsToGridImage(mols, molsPerRow=2, subImgSize=(300, 240), legends=["I", "II", "III", "IV"], drawOptions=opts)
    page = Image.new("L", (img.width, img.height + 40), 255); page.paste(img.convert("L"))
    ImageDraw.Draw(page).text((img.width / 2, img.height + 18), "Figure 1", fill=0, anchor="mm",
                              font=ImageFont.truetype(findfont("DejaVu Sans:bold"), 24))
    f1 = os.path.join(out, "figure1.png"); page.save(f1)
    stereo = [len(Chem.FindMolChiralCenters(m, includeUnassigned=True, useLegacyImplementation=False)) for m in mols]
    data = {"smiles": [s for _, s in picks], "names": [n for n, _ in picks], "donors": donors, "stereocentres": stereo}
    u = Unit("structures", "Small molecules in a drug-screening library", "chemistry – organic structure",
             "Figure 1 shows four molecules, I–IV, from a screening library. Hydrogen atoms bonded to carbon are not shown. "
             "In this unit a hydrogen-bond donor is an O–H or N–H group (each such H counts once), and a stereocentre is a carbon atom bonded to four different groups.",
             figures=[(f1, "Figure 1")], data=data, style=style)
    rom = ["I", "II", "III", "IV"]
    best = donors.index(max(donors))
    u.questions.append(text_q(rng, "Which molecule has the largest number of hydrogen-bond donors?",
        rom[best], [(rom[i], f"has {donors[i]} donor H atoms") for i in range(4) if i != best], sort="roman",
        skill="apply rule", topic="chemistry – organic structure",
        solution="Count O–H and N–H hydrogens: " + ", ".join(f"{r} {d}" for r, d in zip(rom, donors)) + ".",
        shortcut="NH₂ counts twice; ring N–H counts once; C=O counts zero.",
        recompute=f"['I','II','III','IV'][max(range(4), key=lambda i:(data['donors'][i],-i))]"))
    j = rng.choices(range(4), weights=[1 + 2 * s for s in stereo])[0]  # half of the library has none, and 0 can only be option A
    u.questions.append(numeric_q(f"The number of stereocentres in molecule {rom[j]} is",
        stereo[j], [(stereo[j] + 1, "counted a carbon with two identical groups"), *([(stereo[j] - 1, "missed one")] if stereo[j] else []), (stereo[j] + 2, "counted every carbon bearing a heteroatom"),
                    (stereo[j] + 3, "counted ring carbons")],
        0, "", skill="apply rule", topic="chemistry – organic structure",
        solution=f"Check each sp³ carbon for four different groups: {stereo[j]} in {data['names'][j]}.",
        shortcut="Skip CH₂, CH₃, ring CH₂ and carbons in double bonds.", recompute=f"data['stereocentres'][{j}]"))
    total = sum(1 for s in stereo if s >= 1)
    u.questions.append(numeric_q("How many of the four molecules can exist as a pair of mirror-image isomers that are not superimposable?",
        total, [(k, "missed a stereocentre" if k < total else "assumed every molecule is chiral" if k == 4 else "counted a molecule without a stereocentre")
                for k in (total + 1, total - 1, 4, 0, 3, 2) if 0 <= k <= 4],
        0, "", top=4, skill="apply rule", topic="chemistry – organic structure",
        solution="A molecule with a stereocentre is chiral unless it is meso; stereocentres here: " + ", ".join(f"{r} {s}" for r, s in zip(rom, stereo)) + " (none here are meso).",
        shortcut="Count molecules with at least one stereocentre.", recompute="sum(1 for s in data['stereocentres'] if s>=1)"))
    return u
