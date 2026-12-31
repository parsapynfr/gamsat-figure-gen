---
name: gamsat-s1-visuals
description: Creates GAMSAT Section 1 (Reasoning in Humanities and Social Sciences) questions with ACER-style visuals — black-and-white editorial cartoons (single panel, comic strip, paired cartoons, cartoon with a passage or quotation), social-science graphs and tables, conceptual diagrams and rule-based abstract systems — with a hidden answer key and explanations of what separates the two closest options. Includes 18 real public-domain cartoons (1881–1902) for reading posture, expression and background detail. Use for ANY request for GAMSAT Section 1 questions, including a plain "give me S1 questions" that never mentions cartoons or visuals (it then makes a mixed set of passages and visuals); also for S1 cartoon practice, "a cartoon question", visual interpretation questions, real or historical cartoons, humanities stimulus practice, or help interpreting cartoons for the exam, even if they don't name the skill.
---

# GAMSAT Section 1 visuals

## Setup (once per chat)

Shell variables may not survive between tool calls: set these at the start of each command or write full paths.

    SKILL_DIR=$(dirname "$(find /root/.claude /mnt/skills ~/.claude -path '*gamsat-s1-visuals/SKILL.md' 2>/dev/null | head -1)")
    WORK=/tmp/gamsat                 # scratch, hidden from the user; never write inside SKILL_DIR
    OUT=/mnt/user-data/outputs       # what the user sees; if it doesn't exist, use ./gamsat_out

If `SKILL_DIR` comes out as `.`, the skill is still loading: wait a few seconds and run the line again.
Use `python3` if `python` is not found. The scripts need numpy, matplotlib and Pillow.

## Workflow

1. **Choose.** For a plain "S1 questions" request, make 3 units without asking: (a) an original prose or poetry text (`TX`) with 4–6
   questions, because most of the real paper is text; (b) a cartoon; (c) a table, graph, conceptual diagram or abstract system. Scale the same
   mix for other numbers. "A visual" or "a cartoon" means a single panel. Honour any format, theme or skill they name, and vary
   the rest: society, politics, medicine, technology, environment, work and money, human nature, art.
   Draw cartoons by default. Use the bundled library (`references/public-domain-sources.md`) for real, historical or detailed
   ones, for practice at posture and expression, and now and then in a plain set.
2. **Design the stimulus.** For a cartoon: the surface situation, the comment it makes, what makes it ironic, and a second defensible
   reading. It must be original: never reproduce, paraphrase or redraw a published cartoon. Open a library picture before
   writing about it.
3. **Write the questions**: 4–6 for a text, 1–2 for a drawn cartoon, 2–4 for anything else. Read `references/style-guide.md` once per chat, and
   `references/examples/passage.json` for the level and the format (never reuse its ideas).
   **In almost every question a good reader must be torn between two options.** Write those two first, both supported by the stimulus,
   and make one fit better; then add two weaker ones. Work at this level unless the user wants a warm-up (`"level": "basic"`).
   Tag each question with one skill: main point, tone/attitude, symbol, cartoonist's view, irony/humour, compare, visual detail,
   inference, limits of data, apply rule.
4. **Test them before you build.** Hide the stimulus and answer from the options alone: if you can, the wording gives the key away. Then argue
   for each runner-up. If it wins, or needs more than a sentence to beat, fix the pair; if it loses at once, bring it closer.
5. **Build.** Save the spec as `$WORK/u1.json`. Read `references/scene-spec.md` for anything drawn, a chart, a table or a picture; a text needs
   only the example. Then:

       python $SKILL_DIR/scripts/make_unit.py $WORK/u1.json --out $WORK/u1 --show $WORK/blind1

   It checks the unit and lists every fault: fix them and rerun. When all is well it prints the finished questions, with the options in
   their final order, and copies the unit, without answers, to `$WORK/blind1`. For a later unit in the same reply add
   `--first-q 6` (the next number).
   For a cartoon or chart, open `$WORK/u1/check_*.png`: labels legible, nothing important hidden, faces clear, joke plain without
   explanation. If you can't view images, say that it was only machine-checked.
6. **Check it blind, every time,** as `references/independent-check.md` says (read it once per chat). A subagent that hasn't seen the key answers the
   unit from `$WORK/blind1`; without subagents, do it yourself as a separate pass. If the answer differs from the key, or nothing in the
   stimulus rules out a second option, fix or replace the question and check it again. Do the same when it is **too easy**: the solver gives the
   runner-up less than 10 in 100. Only one question in three may be like that. Only then run the build with `--show $OUT/u1`.
7. **Present without answers.** Share the image(s) with your file-sharing tool if you have one, and put the whole unit in your reply:
   context line, passage, image(s), and the questions as printed.
   Before the reveal, never print, copy or quote `answers.md` or `unit.json`: the user can expand every command and see its
   output. The spec you write is visible there too, so suggest that they don't expand the steps.
8. **Reveal** only when the user asks, answers, or finishes the set. Read `answers.md`: the key, the runner-up and what tips it. Write the
   explanation from the stimulus: why the key fits, **why the runner-up was tempting and what tips it**, and a few words on each other
   option. Say so when it was close, and weigh a good argument for the runner-up honestly. Mark their answers and name the skills missed.
9. **Progress table.** End each reveal with a short markdown table (date, format, skill per question, right/wrong) to paste into a later chat,
   because files don't survive. If they paste one, add to it and favour the weakest skills.

**Less common formats** (strip, paired cartoons, abstract system, image): `references/stimulus-catalogue.md`.
**No code execution:** draw the cartoon as SVG: black 1.5 px strokes with round caps, white fills, simple figures with clear postures
and faces, labels in capitals, an italic serif caption below in single quotes. Spread the right answers over A–D.

Never reproduce anything from ACER or another publisher. The only pictures reused are the bundled ones and the user's own upload.
