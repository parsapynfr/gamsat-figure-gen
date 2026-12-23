"""Make the claude.ai upload files: python build.py  ->  dist/<skill>.zip for each folder in skills/."""
import os, shutil

ROOT = os.path.dirname(os.path.abspath(__file__))
SKILLS, DIST = os.path.join(ROOT, "skills"), os.path.join(ROOT, "dist")

os.makedirs(DIST, exist_ok=True)
for skill in sorted(os.listdir(SKILLS)):
    shutil.rmtree(os.path.join(SKILLS, skill, "scripts", "__pycache__"), ignore_errors=True)
    print(shutil.make_archive(os.path.join(DIST, skill), "zip", SKILLS, skill))
