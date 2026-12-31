---
name: gamsat-s3-graphs
description: Generates GAMSAT Section 3 (Reasoning in Biological and Physical Sciences) practice questions with ACER-style graphs, tables and scientific diagrams — line, log, bar and dual-axis graphs, data tables, titration curves, energy profiles, phase diagrams, enzyme kinetics, dose–response, spectra, circuits, ray and free-body diagrams, chemical structures, pedigrees, Punnett squares, feedback diagrams — with a hidden computed answer key and worked solutions. Use for ANY request for GAMSAT Section 3 questions, including a plain "give me S3 questions" that never mentions graphs; also for GAMSAT chemistry/physics/biology stimulus questions, graph or data-interpretation practice, "make me a GAMSAT-style graph", or drilling a weak S3 skill, even if the user doesn't say "skill" or "ACER".
---

# GAMSAT Section 3 graphs and diagrams

A script draws the figure from a scientific model, writes the questions and computes the key from the same data.
For its 24 built-in types nothing else needs reading. Open a reference only when a step below names it.

## Setup (once per chat)

Shell variables may not survive between tool calls: set these at the start of each command or write full paths.

    SKILL_DIR=$(dirname "$(find /root/.claude /mnt/skills ~/.claude -path '*gamsat-s3-graphs/SKILL.md' 2>/dev/null | head -1)")
    WORK=/tmp/gamsat                 # scratch, hidden from the user; never write inside SKILL_DIR
    OUT=/mnt/user-data/outputs       # what the user sees; if it doesn't exist, use ./gamsat_out

If `SKILL_DIR` comes out as `.`, the skill is still loading: wait a few seconds and run the line again.
Use `python3` if `python` is not found. The scripts need numpy, matplotlib and Pillow. Only the `structures` type needs
RDKit: random draws skip it when RDKit is missing, so run `pip install rdkit --break-system-packages` only if the user
wants structure questions.

## Workflow

1. **Generate.** Default: one unit of a random type (weighted like the real exam), on-screen look, about 3 questions.
   Questions are at **exam level**: most need two or more linked steps.
   Honour any request for a type, topic, number of units or the older paper look (`--style print`). In a set, aim for
   about 40 % biology, 40 % chemistry, 20 % physics. Some types have versions that test different concepts, such as 15
   modes of inheritance for `punnett`: use `--variant` when the user names a concept. Otherwise leave it out, and a set
   uses every version once before any repeats. Across separate runs, pick versions the user has not had yet. For
   `pedigree` the version is the answer to its first question, so choose one only if the user asked for it.

       python $SKILL_DIR/scripts/make_unit.py --out $WORK/u1 --show $OUT/u1            # one unit; or: --type titration
       python $SKILL_DIR/scripts/make_unit.py --n 5 --out $WORK/set1 --show $OUT/set1  # --list shows types and versions
       python $SKILL_DIR/scripts/make_unit.py --type titration spectrum --n 4 --out …  # a set from these types only
       python $SKILL_DIR/scripts/make_unit.py --type punnett --variant recessive_epistasis --out …

   Use a new subfolder each time. The script checks its own work: if it prints FAIL, run it again. Otherwise it prints the text, tables
   and questions, and copies the figures, without answers, to `$OUT`.
2. **Look before showing anything.** Open every `check_*.png` in the `$WORK` folder (a small copy of each figure): nothing
   overlapping or cut off, series easy to tell apart, and the value each question needs can be read off. If you can't
   view images, say the figure was only machine-checked. Make sure that exactly one option is defensible.
3. **Present without answers.** Share the figure(s) from `$OUT` with your file-sharing tool if you have one, and put the whole
   unit in your reply: text, formulas, tables, figures, then the questions with options A–D.
   Before the reveal, never print, copy or quote `answers.md` or `unit.json`, not even to check them: the user can
   expand every command and see its output.
4. **Reveal** only when the user asks, answers, or finishes the set. Read `answers.md`, then give the key, full working,
   fast estimate, why each wrong option is wrong, and the skill tag. Mark any answers they gave and name the skills missed.
5. **Progress table.** Files don't survive between chats, so end each reveal with a short markdown table (date, unit type,
   skill per question, right/wrong) to paste into a later chat. If they paste one, add to it and favour the weakest skills.

## When the script can't do it

- **Type not covered** (contour plot, nomogram, physiological trace…): read `references/style-guide.md`, which explains
  how to add a generator. `references/stimulus-catalogue.md` lists what each type tests.
- **A question you wrote yourself**, whose key no script computed: before showing it, have it answered blind as
  `references/independent-check.md` says. Units from the script don't need this.
- **No code execution, or structures without RDKit**: follow `references/svg-fallback.md`.

All material is original. Never reproduce questions, passages or figures from ACER or any other publisher.
