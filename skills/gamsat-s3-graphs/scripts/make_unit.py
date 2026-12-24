"""Generate GAMSAT Section 3 units.

    python make_unit.py --type titration --out out/unit1        one unit of a given type
    python make_unit.py --n 5 --out out/set1                    a set, types drawn by ACER frequency, no repeats
    python make_unit.py --type punnett --variant x_linked       one version of a type; without --variant it is random
    python make_unit.py --list                                  list types, weights and versions
    options: --seed N (repeat an earlier unit; default: a new one each time), --style cbt|print

Each unit folder holds figure PNGs, unit.md (stimulus + questions, no answers), answers.md (key, working,
fast estimate, why each distractor is wrong, skill/topic tags) and unit.json (everything, incl. raw data).
Run selfcheck.py on the folder before showing anything.
"""
import argparse, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s3_diagrams, s3_genetics, s3_graphs, s3_graphs2, s3_systems
import unit
from unit import write_unit

WEIGHTS = {"table_kinetics": 14, "structures": 8, "flow_feedback": 9, "multiseries_line": 9, "decay_points": 7, "free_body": 6,
           "spectrum": 5, "graph_options": 4, "two_panel": 4, "bar_errors": 4, "semilog_growth": 2, "loglog_allometry": 2,
           "rule_system": 4, "circuit": 3, "ray_optics": 2, "dual_axis": 2, "phase_diagram": 2, "pedigree": 2,
           "energy_profile": 2, "dose_response": 2, "scatter_trend": 2, "titration": 2, "lineweaver_burk": 2, "punnett": 2}
# Versions that test different concepts. A set uses each one once before any repeats.
VARIANTS = {"punnett": list(s3_genetics.PUNNETT), "pedigree": list(s3_genetics.MODES), "flow_feedback": list(s3_systems.FLOW),
            "rule_system": list(s3_systems.RULES), "phase_diagram": list(s3_systems.PHASE)}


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
    unit.position.seed(f"{type_} {variant} {seed}")
    u = generator(random.Random(seed), out, style, **({"variant": variant} if variant else {}))
    u.seed, u.style = seed, style
    write_unit(u, out, first_q)
    return u


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--type", default="random")
    ap.add_argument("--variant", help="with --type: one of the versions shown by --list")
    ap.add_argument("--seed", type=int, default=None)
    ap.add_argument("--n", type=int, default=1)
    ap.add_argument("--out", default="gamsat_s3_out")
    ap.add_argument("--style", default="cbt", choices=["cbt", "print"])
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args()
    if a.list:
        for t, w in sorted(WEIGHTS.items(), key=lambda kv: -kv[1]):
            print(f"{t:18s} weight {w:2d}  {', '.join(VARIANTS.get(t, []))}".rstrip())
        return
    if a.type not in ("random", *WEIGHTS):
        sys.exit(f"unknown type {a.type!r}; see --list")
    if a.variant and a.variant not in VARIANTS.get(a.type, []):
        sys.exit(f"{a.type} has no version {a.variant!r}; see --list")
    available = list(WEIGHTS)
    if a.type in ("random", "structures") and not have_rdkit():
        if a.type == "structures":
            sys.exit("RDKit not installed - try `pip install rdkit --break-system-packages`; if that fails, draw with references/svg-fallback.md.")
        print("RDKit not installed: random draws skip the structures type.")
        available.remove("structures")
    seed = random.randrange(10 ** 6) if a.seed is None else a.seed
    rng = random.Random(seed)
    used, versions, q = set(), {t: [] for t in VARIANTS}, 1
    for i in range(a.n):
        t = a.type
        if t == "random":
            pool = [x for x in available if x not in used] or available
            t = rng.choices(pool, weights=[WEIGHTS[x] for x in pool])[0]
            used.add(t)
        variant = a.variant
        if t in versions and not variant:
            versions[t] = versions[t] or rng.sample(VARIANTS[t], len(VARIANTS[t]))
            variant = versions[t].pop()
        out = a.out if a.n == 1 else os.path.join(a.out, f"unit{i+1:02d}_{t}")
        u = make(t, seed * 1000 + i, out, a.style, q, variant)
        q += len(u.questions)
        print(f"{out}  [{t}]  {len(u.questions)} questions  seed {seed}  render issues: {u.render_issues or 'none'}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
