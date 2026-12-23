"""Copy only what the user may see (unit.md and the PNGs it shows) from a work folder to the user-visible outputs folder.

    python present.py WORKDIR OUTDIR      WORKDIR = one unit folder or a set folder of unit subfolders

answers.md and unit.json hold the key, so they are never copied: that keeps answers hidden until the reveal.
"""
import os, re, shutil, sys


def present(work, out):
    work, out = os.path.abspath(work), os.path.abspath(out)
    if out == work or out.startswith(work + os.sep):
        sys.exit("present.py: OUTDIR must not be inside WORKDIR")
    copied = []
    for root, _, files in os.walk(work):
        if "unit.md" not in files:
            continue
        with open(os.path.join(root, "unit.md"), encoding="utf-8") as f:
            shown = re.findall(r"\]\(([^()/\\]+\.png)\)", f.read())
        dest = os.path.join(out, os.path.relpath(root, work))
        os.makedirs(dest, exist_ok=True)
        for name in ["unit.md", *shown]:
            copied.append(os.path.normpath(shutil.copy2(os.path.join(root, name), dest)))
    if not copied:
        sys.exit(f"present.py: no unit.md found under {work}")
    print("\n".join(copied))
    return copied


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    present(sys.argv[1], sys.argv[2])
