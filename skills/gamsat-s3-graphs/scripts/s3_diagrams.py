"""Diagram-type Section 3 generators (circuits, optics, mechanics, structures, genetics, flow, rule systems)."""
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
        I, [(E / (R1 + R2 + R3 + r), "added R₂ and R₃ in series"), (E / (R1 + Rp), "ignored the internal resistance"), (E / R1, "used R₁ only")],
        2, "A", skill="rearrange formula", topic="physics – electricity",
        solution=f"R₂∥R₃ = {Rp:.2f} Ω; total = {R1:g} + {Rp:.2f} + {r:g} = {Rt:.2f} Ω; I = {E:g}/{Rt:.2f} = {I:.2f} A.",
        shortcut="Parallel pair is smaller than the smaller resistor; total ≈ a few ohms.",
        recompute="data['E']/(data['R1']+data['R2']*data['R3']/(data['R2']+data['R3'])+data['r'])"))
    u.questions.append(numeric_q("The current through R₂ is closest to",
        I2, [(I * R2 / (R2 + R3), "shared current in proportion to resistance instead of inversely"), (I, "gave the total current"), (I / 2, "split current equally")],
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
        v, [(1 / (1 / f + 1 / u_), "added the reciprocals instead of subtracting"), (u_ - f, "subtracted distances"), (f, "assumed the image forms at the focal point")],
        1, "cm", skill="rearrange formula", topic="physics – optics",
        solution=f"1/v = 1/{f:g} – 1/{u_:g} → v = {v:.1f} cm.",
        shortcut="If u = 2f, v = 2f; further objects give images between f and 2f.",
        recompute="1/(1/data['f']-1/data['u'])"))
    un.questions.append(numeric_q("The magnification of the image is closest to",
        M, [(1 / M, "used u/v"), (M * 2, "doubled"), (v - u_, "subtracted distances") if v > u_ else (u_ / f, "divided u by f")],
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
        N, [(m * g, "used the full weight"), (m * g * math.sin(t), "used sin instead of cos"), (N * mu, "gave the friction force")],
        1, "N", skill="rearrange formula", topic="physics – mechanics",
        solution=f"N = mg cos θ = {m:g} × 9.8 × {math.cos(t):.2f} = {N:.1f} N.", shortcut="N is a bit less than mg for a shallow slope.",
        recompute="data['m']*data['g']*math.cos(math.radians(data['th']))"))
    u.questions.append(numeric_q("The acceleration of the crate down the slope is closest to",
        a, [(g * math.sin(t), "ignored friction"), (g * (math.sin(t) + mu * math.cos(t)), "added friction"), (a * m, "gave a force, not acceleration")],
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
    picks = rng.sample(MOLS, 4); mols = [Chem.MolFromSmiles(s) for _, s in picks]
    opts = Draw.MolDrawOptions(); opts.useBWAtomPalette(); opts.legendFontSize = 18; opts.bondLineWidth = 2
    img = Draw.MolsToGridImage(mols, molsPerRow=2, subImgSize=(300, 240), legends=["I", "II", "III", "IV"], drawOptions=opts)
    page = Image.new("L", (img.width, img.height + 40), 255); page.paste(img.convert("L"))
    ImageDraw.Draw(page).text((img.width / 2, img.height + 18), "Figure 1", fill=0, anchor="mm",
                              font=ImageFont.truetype(findfont("DejaVu Sans:bold"), 24))
    f1 = os.path.join(out, "figure1.png"); page.save(f1)
    donors = [rdMolDescriptors.CalcNumHBD(m) for m in mols]
    stereo = [len(Chem.FindMolChiralCenters(m, includeUnassigned=True, useLegacyImplementation=False)) for m in mols]
    data = {"smiles": [s for _, s in picks], "names": [n for n, _ in picks], "donors": donors, "stereocentres": stereo}
    u = Unit("structures", "Small molecules in a drug-screening library", "chemistry – organic structure",
             "Figure 1 shows four molecules, I–IV, from a screening library. Hydrogen atoms bonded to carbon are not shown. "
             "In this unit a hydrogen-bond donor is an O–H or N–H group (each such H counts once), and a stereocentre is a carbon atom bonded to four different groups.",
             figures=[(f1, "Figure 1")], data=data, style=style)
    rom = ["I", "II", "III", "IV"]
    best = max(range(4), key=lambda i: (donors[i], -i))
    if donors.count(donors[best]) == 1:
        u.questions.append(text_q(rng, "Which molecule has the largest number of hydrogen-bond donors?",
            rom[best], [(rom[i], f"has {donors[i]} donor H atoms") for i in range(4) if i != best], sort="roman",
            skill="apply rule", topic="chemistry – organic structure",
            solution="Count O–H and N–H hydrogens: " + ", ".join(f"{r} {d}" for r, d in zip(rom, donors)) + ".",
            shortcut="NH₂ counts twice; ring N–H counts once; C=O counts zero.",
            recompute=f"['I','II','III','IV'][max(range(4), key=lambda i:(data['donors'][i],-i))]"))
    j = rng.randrange(4)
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
        0, "", skill="apply rule", topic="chemistry – organic structure",
        solution="A molecule with a stereocentre is chiral unless it is meso; stereocentres here: " + ", ".join(f"{r} {s}" for r, s in zip(rom, stereo)) + " (none here are meso).",
        shortcut="Count molecules with at least one stereocentre.", recompute="sum(1 for s in data['stereocentres'] if s>=1)"))
    return u


PEDS = {
    "AR": {"I-1": ("M", 1, 1, 0, None), "I-2": ("F", 1, 2, 0, None), "I-3": ("M", 1, 5, 0, None), "I-4": ("F", 1, 6, 0, None),
           "II-1": ("F", 2, 0.5, 0, ("I-1", "I-2")), "II-2": ("M", 2, 1.5, 1, ("I-1", "I-2")), "II-3": ("F", 2, 2.5, 0, ("I-1", "I-2")),
           "II-4": ("M", 2, 4.5, 0, ("I-3", "I-4")), "II-5": ("F", 2, 5.5, 1, ("I-3", "I-4")),
           "III-1": ("M", 3, 1.5, 0, ("II-2", "II-1x")), "III-2": ("F", 3, 3, 0, ("II-3", "II-4")), "III-3": ("M", 3, 4, 1, ("II-3", "II-4"))},
    "AD": {"I-1": ("M", 1, 1, 1, None), "I-2": ("F", 1, 2, 0, None), "I-3": ("M", 1, 5, 1, None), "I-4": ("F", 1, 6, 0, None),
           "II-1": ("F", 2, 0.5, 0, ("I-1", "I-2")), "II-2": ("M", 2, 1.5, 1, ("I-1", "I-2")), "II-3": ("F", 2, 2.5, 1, ("I-1", "I-2")),
           "II-4": ("M", 2, 4.5, 1, ("I-3", "I-4")), "II-5": ("F", 2, 5.5, 0, ("I-3", "I-4")),
           "III-1": ("M", 3, 1.5, 1, ("II-2", "II-1x")), "III-2": ("F", 3, 3, 0, ("II-3", "II-4")), "III-3": ("M", 3, 4, 1, ("II-3", "II-4"))},
}


def gen_pedigree(rng, out, style):
    setup(style)
    mode = rng.choice(["AR", "AD"]); P = PEDS[mode]
    fig, ax = _blank(3.8, 2.6)
    pos = {k: (v[2], -v[1]) for k, v in P.items()}
    mates = [("I-1", "I-2"), ("I-3", "I-4"), ("II-3", "II-4")]
    for a, b in mates:
        ax.plot([pos[a][0], pos[b][0]], [pos[a][1], pos[b][1]], color="black", lw=0.8)
    for a, b in mates:
        kids = [k for k, v in P.items() if v[4] == (a, b)]
        mx = (pos[a][0] + pos[b][0]) / 2; y = pos[a][1]
        xs = [pos[k][0] for k in kids]
        ax.plot([mx, mx], [y, y - 0.55], color="black", lw=0.8); ax.plot([min(xs), max(xs)], [y - 0.55, y - 0.55], color="black", lw=0.8)
        for k in kids:
            ax.plot([pos[k][0], pos[k][0]], [y - 0.55, pos[k][1]], color="black", lw=0.8)
    ax.plot([pos["II-2"][0], pos["II-2"][0]], [pos["II-2"][1], pos["III-1"][1]], color="black", lw=0.8)
    for k, (sex, gen, x, aff, _) in P.items():
        y = -gen; fc = "black" if aff else "white"
        shape = mp.Rectangle((x - 0.15, y - 0.15), 0.3, 0.3, fc=fc, ec="black", lw=0.9, zorder=3) if sex == "M" else mp.Circle((x, y), 0.16, fc=fc, ec="black", lw=0.9, zorder=3)
        ax.add_patch(shape); ax.text(x + 0.2, y - 0.2, k.split("-")[1], ha="left", va="top", fontsize=7.5)
    for g, lab in [(1, "I"), (2, "II"), (3, "III")]:
        ax.text(-0.6, -g, lab, ha="right", va="center", fontsize=8.5)
    ax.set_xlim(-1.0, 6.6); ax.set_ylim(-3.6, -0.6)
    f1 = os.path.join(out, "figure1.png"); iss = save(fig, f1, "Figure 1", kind="diagram")
    data = {"mode": mode, "pedigree": {k: list(v[:4]) for k, v in P.items()}}
    u = Unit("pedigree", "Inheritance of a hearing disorder", "biology – genetics",
             "Figure 1 shows a family in which some members have an inherited form of deafness (shaded symbols; squares are males, circles females). "
             "The trait is controlled by a single autosomal gene with two alleles. Individual II-2's partner is unaffected and is not shown.",
             figures=[(f1, "Figure 1")], data=data, render_issues=iss, style=style)
    other = "dominant" if mode == "AR" else "recessive"
    u.questions.append(text_q(rng, "The allele causing deafness is",
        "recessive." if mode == "AR" else "dominant.", [(f"{other}.", "contradicted by the family pattern"), ("X-linked.", "the stem states the gene is autosomal"),
                                                      ("indeterminable from Figure 1.", "a decisive pair of parents is present")],
        skill="inference/assumption", topic="biology – genetics",
        solution=("Unaffected I-1 × I-2 have an affected son II-2, so the allele must be recessive." if mode == "AR"
                  else "Affected II-3 × affected II-4 have an unaffected daughter III-2; two aa parents could not, so the allele is dominant."),
        shortcut="Two unaffected parents with an affected child → recessive." if mode == "AR" else "Two affected parents with an unaffected child → dominant.",
        recompute="{'AR':'recessive.','AD':'dominant.'}[data['mode']]"))
    if mode == "AR":
        u.questions.append(numeric_q("The probability that II-1 is a heterozygous carrier is closest to",
            2 / 3, [(0.5, "ignored that II-1 is known to be unaffected"), (0.25, "gave the chance of being affected"), (1.0, "assumed certainty")],
            2, "", skill="apply rule", topic="biology – genetics",
            solution="Parents I-1 × I-2 are both carriers (Aa × Aa). Among unaffected children, AA : Aa = 1 : 2, so P(carrier) = 2/3.",
            shortcut="Unaffected sibling of an affected child → 2/3.", recompute="2/3 if data['pedigree']['II-2'][3] and not any(data['pedigree'][k][3] for k in ('I-1', 'I-2', 'II-1')) else -1"))
        u.questions.append(text_q(rng, "The genotypes of II-3 and II-4 must be",
            "both heterozygous.", [("both homozygous recessive.", "they are unaffected"), ("one heterozygous, one homozygous dominant.", "their son III-3 is affected, so each passed a recessive allele"),
                                   ("indeterminable.", "III-3 settles it")],
            skill="apply rule", topic="biology – genetics",
            solution="III-3 is aa, so each unaffected parent carries a; both Aa.", shortcut="An affected child pins both parents."))
    else:
        u.questions.append(numeric_q("If III-1 has children with an unaffected partner, the probability that their first child is affected is closest to",
            0.5, [(0.25, "treated the trait as recessive"), (0.75, "assumed III-1 is homozygous"), (1.0, "assumed every child inherits it")],
            2, "", skill="apply rule", topic="biology – genetics",
            solution="III-1 is Aa (his mother is unaffected, aa); Aa × aa gives ½ affected.", shortcut="Affected heterozygote × unaffected → ½.", recompute="0.5 if data['pedigree']['III-1'][3] and data['mode'] == 'AD' else -1"))
        u.questions.append(text_q(rng, "Which individual must be heterozygous?",
            "II-2", [("II-1", "unaffected, so homozygous recessive"), ("II-5", "unaffected, so homozygous recessive"), ("I-2", "unaffected, so homozygous recessive")],
            skill="apply rule", topic="biology – genetics",
            solution="II-2 is affected but has an unaffected mother (aa), so he is Aa.", shortcut="Affected child of an unaffected parent is heterozygous."))
    return u


def gen_punnett(rng, out, style):
    setup(style)
    fig, ax = _blank(3.0, 3.0)
    gam = ["BE", "Be", "bE", "be"]
    for i in range(5):
        ax.plot([i, i], [0, 4], color="black", lw=0.8); ax.plot([0, 4], [i, i], color="black", lw=0.8)
    counts = {"black": 0, "brown": 0, "golden": 0, "golden_with_B": 0}
    for r, g1 in enumerate(gam):
        ax.text(-0.25, 3.5 - r, g1, ha="right", va="center", fontsize=9)
        for c, g2 in enumerate(gam):
            if r == 0:
                ax.text(c + 0.5, 4.25, g2, ha="center", va="bottom", fontsize=9)
            geno = "".join(sorted(g1[0] + g2[0])) + "".join(sorted(g1[1] + g2[1]))
            show = (r + c) % 3 == 0
            ax.text(c + 0.5, 3.5 - r, geno if show else "", ha="center", va="center", fontsize=8.5)
            ph = "golden" if "E" not in geno else ("black" if "B" in geno else "brown")
            counts[ph] += 1
            counts["golden_with_B"] += ph == "golden" and "B" in geno
    ax.set_xlim(-1, 4.3); ax.set_ylim(-0.3, 4.7)
    f1 = os.path.join(out, "figure1.png"); iss = save(fig, f1, "Figure 1", kind="diagram")
    data = {"counts": counts}
    u = Unit("punnett", "Coat colour in retrievers", "biology – genetics",
             "In a breed of dog, coat colour depends on two genes on different chromosomes. At gene B, allele B (black pigment) is dominant to b (brown). "
             "At gene E, at least one E allele is needed for pigment to be deposited in the hair; ee dogs are golden whatever their B genotype. "
             "Figure 1 is a partly completed Punnett square for a cross between two BbEe dogs.", figures=[(f1, "Figure 1")], data=data, render_issues=iss, style=style)
    u.questions.append(text_q(rng, "The expected ratio of black : brown : golden puppies is",
        "9 : 3 : 4", [("9 : 3 : 3 : 1", "ignores that ee masks B"), ("12 : 3 : 1", "treats B as the masking gene"), ("3 : 1 : 0", "considers one gene only")],
        skill="apply rule", topic="biology – genetics",
        solution=f"Count the 16 cells: black (B_E_) {counts['black']}, brown (bbE_) {counts['brown']}, golden (__ee) {counts['golden']}.",
        shortcut="Standard 9:3:3:1, then merge the two ee classes.",
        recompute="f\"{data['counts']['black']} : {data['counts']['brown']} : {data['counts']['golden']}\""))
    u.questions.append(numeric_q("The fraction of golden puppies that carry at least one B allele is closest to",
        0.75, [(0.25, "gave the fraction that are bb"), (0.5, "assumed half"), (0.1875, "gave 3/16 of all puppies")],
        2, "", skill="apply rule", topic="biology – genetics",
        solution="Golden = __ee: BBee 1, Bbee 2, bbee 1 → 3 of 4 carry B.", shortcut="Within ee, B_ : bb = 3 : 1.", recompute="data['counts']['golden_with_B'] / data['counts']['golden']"))
    u.questions.append(text_q(rng, "A golden dog crossed with a brown dog produces only black puppies. The golden parent's genotype is most likely",
        "BBee", [("bbee", "would give no B alleles, so no black puppies"), ("Bbee", "would give some brown puppies"), ("BbEe", "would not be golden")],
        skill="apply rule", topic="biology – genetics",
        solution="Brown parent is bbEE (only black pups means every pup gets E and B): golden parent supplies B every time → BBee.",
        shortcut="All offspring black → each parent supplies the missing dominant allele every time."))
    return u


FLOW_CONTEXTS = [
    dict(org="a coral-reef fish", stim="handling stress", top="brain centre", mid="anterior gland", gland="interrenal gland",
         H="cortisol", R1="CRF", R2="ACTH", side="P cells", S="peptide S"),
    dict(org="a freshwater snail", stim="lengthening day", top="cerebral ganglion", mid="neurohaemal lobe", gland="dorsal body",
         H="hormone D", R1="factor R", R2="factor T", side="Q cells", S="peptide Q"),
    dict(org="a desert lizard", stim="dehydration", top="hypothalamic centre", mid="neural lobe", gland="nasal salt gland",
         H="hormone N", R1="factor V", R2="factor W", side="K cells", S="peptide K"),
]


def gen_flow_feedback(rng, out, style):
    setup(style); c = rng.choice(FLOW_CONTEXTS)
    fig, ax = _blank(3.8, 3.4)
    B = {"stim": (2.2, 5.3), "top": (2.2, 4.2), "mid": (2.2, 2.9), "gland": (2.2, 1.6), "target": (2.2, 0.3), "side": (5.0, 1.6)}
    lab = {"stim": c["stim"], "top": c["top"], "mid": c["mid"], "gland": c["gland"], "target": "target tissues", "side": c["side"]}
    left, right = {}, {}
    for k, (x, y) in B.items():
        w = max(1.9 if k != "side" else 1.3, 0.13 * len(lab[k]) + 0.3)
        left[k], right[k] = x - w / 2, x + w / 2
        ax.add_patch(mp.Rectangle((x - w / 2, y - 0.25), w, 0.5, fill=False, lw=0.9, ls="--" if k == "stim" else "-"))
        ax.text(x, y, lab[k], ha="center", va="center", fontsize=8)
    def arr(p, q, text, dashed=False, rad=0.0):
        ax.annotate("", xy=q, xytext=p, arrowprops=dict(arrowstyle="-|>", lw=1.0, facecolor="black", shrinkA=0, shrinkB=1, linestyle="--" if dashed else "-", connectionstyle=f"arc3,rad={rad}"))
        if text:
            ax.text((p[0] + q[0]) / 2 + 0.1, (p[1] + q[1]) / 2, text, fontsize=7.5, va="center")
    arr((2.2, 5.05), (2.2, 4.45), "(+)")
    arr((2.2, 3.95), (2.2, 3.15), f"{c['R1']} (+)"); arr((2.2, 2.65), (2.2, 1.85), f"{c['R2']} (+)")
    arr((2.2, 1.35), (2.2, 0.55), f"{c['H']} (+)")
    arr((right["gland"], 1.7), (left["side"], 1.7), None); ax.text(right["gland"] + 0.1, 1.93, f"{c['H']} (+)", fontsize=7)
    arr((5.0, 1.35), (right["gland"], 1.45), None, dashed=True, rad=-0.2); ax.text(4.3, 0.95, f"{c['S']} (–)", fontsize=7)
    arr((left["gland"], 1.6), (left["mid"], 2.9), None, dashed=True, rad=-0.5); ax.text(min(left["gland"], left["mid"]) - 0.65, 2.25, f"{c['H']} (–)", fontsize=7, rotation=90, va="center")
    ax.set_xlim(-0.2, 6.0); ax.set_ylim(-0.1, 5.7)
    f1 = os.path.join(out, "figure1.png"); iss = save(fig, f1, "Figure 1", kind="diagram")
    data = {**c, "edges": [("stim", "top", 1), ("top", "mid", 1), ("mid", "gland", 1), ("gland", "target", 1),
                           ("gland", "side", 1), ("side", "gland", -1), ("gland", "mid", -1)]}
    u = Unit("flow_feedback", f"Control of {c['H']} in {c['org']}", "biology – endocrinology",
             f"Figure 1 shows a proposed model for the control of {c['H']} release in {c['org']}. Solid arrows show stimulation (+) and dashed arrows "
             f"inhibition (–). In this model {c['H']} acts back on the {c['mid']} only, not on the {c['top']}. Answer according to the model.",
             figures=[(f1, "Figure 1")], data=data, render_issues=iss, style=style)
    H, R1, R2, S = c["H"], c["R1"], c["R2"], c["S"]
    u.questions.append(text_q(rng, f"A drug blocks the {c['gland']}'s receptors for {R2}. According to the model, which set of changes is expected?",
        f"{H} falls, {R2} rises, {R1} unchanged", [(f"{H} falls, {R2} rises, {R1} rises", f"the model has no feedback from {H} to the {c['top']}"),
                                                    (f"{H} falls, {R2} falls, {R1} falls", "ignores the loss of negative feedback"),
                                                    (f"{H} rises, {R2} falls, {R1} unchanged", "reverses the effect of blocking the receptor")],
        skill="apply rule", topic="biology – endocrinology",
        solution=f"Blocking the receptor lowers {H}; less {H} removes inhibition of the {c['mid']}, so {R2} rises; {R1} has no input from {H} in this model.",
        shortcut="Trace only the arrows drawn; ignore what you know about real hormone axes."))
    u.questions.append(text_q(rng, f"If the {c['side']} were destroyed, {H} and {R2} would most likely",
        f"both change: {H} rises and {R2} falls.", [(f"stay the same, because the {c['side']} are not on the main pathway.", f"{S} inhibits the {c['gland']}"),
                                                     (f"both fall.", f"losing {S} removes an inhibition, so {H} rises"),
                                                     (f"both rise.", f"higher {H} inhibits the {c['mid']}, lowering {R2}")],
        skill="apply rule", topic="biology – endocrinology",
        solution=f"No {S} → less inhibition of the {c['gland']} → more {H} → stronger feedback on the {c['mid']} → less {R2}.",
        shortcut="Remove the inhibitor, then follow the consequences one arrow at a time."))
    u.questions.append(text_q(rng, "How many separate negative-feedback loops does the model contain?",
        "2", [("1", f"misses the loop through the {c['side']}"), ("3", "counts the stimulus arrow as a loop"), ("0", "dashed arrows are inhibitory loops")],
        sort="num", skill="read-off", topic="biology – endocrinology",
        solution=f"{H} → {c['mid']} (–), and {H} → {c['side']} → {S} → {c['gland']} (–).", shortcut="A loop must return to where it started; count those.",
        recompute="str(sum(s < 0 and [b, a, 1] in data['edges'] for a, b, s in data['edges']))"))
    return u


def _parse(code):
    n, rest = code[1:].split("(") if "(" in code else (code[1:], ")")
    br = [tuple(map(int, b.split(":"))) for b in rest.rstrip(")").split(",") if b]
    return int(n), br


def _longest_chain(code):
    n, br = _parse(code)
    adj = {i: set() for i in range(1, n + 1)}
    for i in range(1, n):
        adj[i].add(i + 1); adj[i + 1].add(i)
    nid = n
    for pos, ln in br:
        prev = pos
        for _ in range(ln):
            nid += 1; adj[nid] = {prev}; adj[prev].add(nid); prev = nid
    def far(s):
        dist = {s: 1}; q = [s]
        for x in q:
            for y in adj[x]:
                if y not in dist:
                    dist[y] = dist[x] + 1; q.append(y)
        k = max(dist, key=dist.get); return k, dist[k]
    a, _ = far(1); _, L = far(a)
    return L, nid


def gen_rule_system(rng, out, style):
    n = rng.choice([6, 7, 8])
    valid = f"C{n}(2:1,{n-3}:2)"
    over = f"C{n-1}(3:{n-1})"
    same_a, same_b = f"C{n}(2:1,4:1)", f"C{n}({n-3}:1,{n-1}:1)"
    _, Cv = _longest_chain(valid); Hv = 2 * Cv + 2
    data = {"valid": valid, "C": Cv, "H": Hv, "over_long": _longest_chain(over)[0]}
    u = Unit("rule_system", "A shorthand for branched alkanes", "chemistry – organic structure",
             "A laboratory records branched alkanes with a shorthand code. The code Cn(a:b, …) means: a main chain of n carbon atoms, with a straight-chain branch of "
             "b carbon atoms attached to main-chain carbon a. Two rules apply: (1) the main chain must be the longest chain in the molecule; (2) the main chain is "
             "numbered from the end that gives the lower number at the first point of difference. For example, C5(2:1) is 2-methylbutane, C₅H₁₂. Every alkane has formula CₓH₂ₓ₊₂.",
             data=data, style=style)
    u.questions.append(numeric_q(f"How many hydrogen atoms are in the molecule coded {valid}?",
        Hv, [(2 * n + 2, "counted the main chain only"), (Hv - 2, "used CₓH₂ₓ"), (Hv + 4, "added two H for each branch")],
        0, "", skill="apply rule", topic="chemistry – organic structure",
        solution=f"Carbons = {n} + 1 + 2 = {Cv}; H = 2 × {Cv} + 2 = {Hv}.", shortcut="Total carbons first, then 2x + 2.",
        recompute="2*data['C']+2"))
    u.questions.append(text_q(rng, f"The code {over} breaks rule 1 because",
        f"the longest chain has {data['over_long']} carbon atoms, not {n-1}.",
        [("a branch cannot be attached to carbon 3.", "position 3 is allowed; length is the problem"),
         ("branches must be one carbon long.", "the stem allows any length"),
         (f"the main chain should be numbered from the other end.", "that is rule 2, not rule 1")],
        skill="apply rule", topic="chemistry – organic structure",
        solution=f"Tracing from the branch tip through carbon 3 to the far end gives {data['over_long']} carbons > {n-1}.",
        shortcut="Add the branch length to the longer arm of the main chain.", recompute="data['over_long']"))
    u.questions.append(text_q(rng, f"Which code describes the same molecule as {same_b}?",
        same_a, [(f"C{n}(2:1,3:1)", "moves a branch"), (f"C{n-1}(2:1,4:1)", "shortens the main chain"), (f"C{n}(2:2,4:1)", "lengthens a branch")],
        skill="apply rule", topic="chemistry – organic structure",
        solution=f"Renumber {same_b} from the other end: position p becomes {n+1} – p, giving branches at 2 and 4: {same_a} (and rule 2 prefers this numbering).",
        shortcut="Mirror the positions: p → n + 1 – p."))
    return u
