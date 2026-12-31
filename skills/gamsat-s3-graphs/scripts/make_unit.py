"""Generate, check and hand over GAMSAT Section 3 units.

    python make_unit.py --type titration --out work/u1 --show outputs/u1     one unit of a given type
    python make_unit.py --n 5 --out work/set1 --show outputs/set1            a set, types drawn by ACER frequency, no repeats
    python make_unit.py --type titration spectrum --n 4 --out …              a set drawn from these types only
    python make_unit.py --type punnett --variant x_linked --out …            one version of a type; without --variant it is random
    python make_unit.py --list                                               list types, weights and versions
    options: --seed N (repeat an earlier unit; default: a new one each time), --style cbt|print

Each folder in --out holds figure PNGs, small check_ copies of them, unit.md (stimulus + questions, no answers), answers.md (key,
working, fast estimate, why each distractor is wrong, skill/topic tags) and unit.json (everything, incl. raw data). selfcheck.py then
runs, and if every unit passes, they are printed and unit.md and the figures are copied to --show. The answers are not.
"""
import argparse, os, random, re, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s3_diagrams, s3_exam, s3_exam_bio, s3_genetics, s3_graphs, s3_graphs2, s3_systems
import selfcheck, unit
from unit import write_unit

WEIGHTS = {"table_kinetics": 14, "structures": 8, "flow_feedback": 9, "multiseries_line": 9, "decay_points": 7, "free_body": 6,
           "spectrum": 5, "graph_options": 4, "two_panel": 4, "bar_errors": 4, "semilog_growth": 2, "loglog_allometry": 2,
           "rule_system": 4, "circuit": 3, "ray_optics": 2, "dual_axis": 2, "phase_diagram": 2, "pedigree": 2,
           "energy_profile": 2, "dose_response": 2, "scatter_trend": 2, "titration": 2, "lineweaver_burk": 2, "punnett": 2}
# Versions that test different concepts. A set uses each one once before any repeats.
VARIANTS = {"punnett": list(s3_genetics.PUNNETT), "pedigree": list(s3_genetics.MODES), "flow_feedback": list(s3_systems.FLOW),
            "rule_system": list(s3_systems.RULES), "phase_diagram": list(s3_systems.PHASE)}
EXAM = {**s3_exam.EXAM, **s3_exam_bio.EXAM}


def have_rdkit():
    try:
        import rdkit
    except ImportError:
        return False
    return bool(rdkit)


def make(type_, seed, out, style="cbt", first_q=1, variant=None):
    name = f"gen_{type_}"
    generator = next(getattr(m, name) for m in (s3_graphs, s3_graphs2, s3_diagrams, s3_genetics, s3_systems) if hasattr(m, name))
    os.makedirs(out, exist_ok=True)
    variant = variant or (random.Random(seed).choice(VARIANTS[type_]) if type_ in VARIANTS else None)
    unit.position.seed(f"{type_} {variant} {seed}")
    u = generator(random.Random(seed), out, style, **({"variant": variant} if variant else {}))
    unit.position.seed(f"exam {type_} {variant} {seed}")  # and its own generator: changes to a figure don't move the answers
    rng = random.Random(f"exam {seed}"); pool = EXAM[type_](rng, u, variant) if variant else EXAM[type_](rng, u)
    u.questions = s3_exam.choose(rng, pool, u.questions, keep_order=type_ == "pedigree")
    u.seed, u.style = seed, style
    write_unit(u, out, first_q)
    return u


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--type", nargs="+", default=[], help="one or more names from --list; default: any")
    ap.add_argument("--variant", help="with --type: one of the versions shown by --list")
    ap.add_argument("--seed", type=int, default=None)
    ap.add_argument("--n", type=int, help="how many units; default: one, or one of each --type")
    ap.add_argument("--out", default="gamsat_s3_out")
    ap.add_argument("--show", help="folder that the user can open")
    ap.add_argument("--style", default="cbt", choices=["cbt", "print"])
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args()
    if a.list:
        for t, w in sorted(WEIGHTS.items(), key=lambda kv: -kv[1]):
            print(f"{t:18s} weight {w:2d}  {', '.join(VARIANTS.get(t, []))}".rstrip())
        return
    if a.show and os.path.join(os.path.abspath(a.out), "").startswith(os.path.join(os.path.abspath(a.show), "")):
        sys.exit("--out holds the answers, so it must not be --show or a folder inside it")
    if unknown := [t for t in a.type if t not in WEIGHTS]:
        sys.exit(f"unknown type {', '.join(unknown)}; see --list")
    if a.variant and (len(a.type) != 1 or a.variant not in VARIANTS.get(a.type[0], [])):
        sys.exit(f"{' '.join(a.type) or 'a random type'} has no version {a.variant!r}; see --list")
    available = a.type or list(WEIGHTS)
    if "structures" in available and not have_rdkit():
        if a.type:
            sys.exit("RDKit not installed - try `pip install rdkit --break-system-packages`; if that fails, draw with references/svg-fallback.md.")
        print("RDKit not installed: random draws skip the structures type.")
        available.remove("structures")
    a.n = a.n or len(a.type) or 1
    seed = random.randrange(10 ** 6) if a.seed is None else a.seed
    rng = random.Random(seed)
    used, versions, q, faults, done = [], {t: [] for t in VARIANTS}, 1, [], []
    for i in range(a.n):
        if len(used) == len(available):
            used = []
        pool = [x for x in available if x not in used]
        t = rng.choices(pool, weights=[WEIGHTS[x] for x in pool])[0]
        used.append(t)
        variant = a.variant
        if t in versions and not variant:
            versions[t] = versions[t] or rng.sample(VARIANTS[t], len(VARIANTS[t]))
            variant = versions[t].pop()
        name = "" if a.n == 1 else f"unit{i+1:02d}_{t}"
        u = make(t, seed * 1000 + i, os.path.join(a.out, name), a.style, q, variant)
        q += len(u.questions)
        done.append(name); faults += [f"{name or t}: {f}" for f in selfcheck.check_unit(os.path.join(a.out, name))[1]]
    if faults:
        sys.exit("\n   ✗ ".join([f"{a.out} FAIL (seed {seed}): nothing shown, generate again", *faults]))
    print(f"{a.out} PASS (seed {seed})")
    for name in done:
        with open(os.path.join(a.out, name, "unit.md"), encoding="utf-8") as f:
            md = f.read()
        print(f"\n{md}")
        if a.show:
            os.makedirs(os.path.join(a.show, name), exist_ok=True)
            for shown in ["unit.md", *re.findall(r"\]\(([^()/\\]+\.png)\)", md)]:
                shutil.copy2(os.path.join(a.out, name, shown), os.path.join(a.show, name))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); sys.stderr.reconfigure(encoding="utf-8")
    main()
