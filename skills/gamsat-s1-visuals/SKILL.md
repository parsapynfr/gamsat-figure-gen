---
name: gamsat-s1-visuals
description: Creates GAMSAT Section 1 (Reasoning in Humanities and Social Sciences) questions with ACER-style visuals — black-and-white editorial cartoons (single panel, comic strip, paired cartoons, cartoon with a passage or quotation), social-science graphs and tables, conceptual diagrams and rule-based abstract systems — with a hidden answer key and an explanation of why every distractor is wrong. Includes 18 real public-domain cartoons (1881–1902) for reading posture, expression and background detail. Use for ANY request for GAMSAT Section 1 questions, including a plain "give me S1 questions" that never mentions cartoons or visuals (it then makes a mixed set of passages and visuals); also for S1 cartoon practice, "a cartoon question", visual interpretation questions, real or historical cartoons, humanities stimulus practice, or help interpreting cartoons for the exam, even if they don't name the skill.
---

# GAMSAT Section 1 visuals

The reasoning in a GAMSAT cartoon lives in the **idea**, not the drawing: an ordinary scene plus a caption or label that
turns it into a comment, open to more than one reading.

## Setup (once per chat)

Shell variables may not survive between tool calls: set these at the start of each command or write full paths.

    SKILL_DIR=$(dirname "$(find /root/.claude /mnt/skills ~/.claude -path '*gamsat-s1-visuals/SKILL.md' 2>/dev/null | head -1)")
    WORK=/tmp/gamsat                 # scratch, hidden from the user; never write inside SKILL_DIR
    OUT=/mnt/user-data/outputs       # what the user sees; if it doesn't exist, use ./gamsat_out

If `SKILL_DIR` comes out as `.`, the skill is still loading: wait a few seconds and run the line again.
Use `python3` if `python` is not found. The scripts need numpy, matplotlib and Pillow.

## Workflow

1. **Choose format and theme.** For a plain "S1 questions" request, choose without asking and make 3 units:
   (a) one original prose or poetry passage with 3–4 questions, because most of the real paper is text; (b) one cartoon;
   (c) one table, graph, conceptual diagram or abstract system. Vary (c) and the themes between requests, and scale the
   same mix for other numbers. Write (a) straight into the chat; it needs no script, but steps 3, 6 and 7 still apply.
   For "a visual" or "a cartoon", default to a single panel. Honour any requested format, theme or skill to drill.
   **Draw or use a real one?** Draw for modern topics and by default. Use the bundled library
   (`references/public-domain-sources.md`) when the user asks for real, historical or detailed cartoons, or for practice
   at visual detail, posture or expression, and now and then as the cartoon in a plain "S1 questions" set. Vary the
   themes, people and library pictures; don't repeat one in a chat.
   Themes: society, politics, medicine, technology, environment, work and money, human nature, art and culture.
2. **Design the concept before drawing**: the surface situation; the comment it makes (target and attitude); the irony
   mechanism (self-revealing remark, image contradicting words, symbol, absurd extension); at least one *other*
   defensible reading; and which symbols, postures or faces could be asked about. It must be original: never reproduce,
   paraphrase or redraw a published cartoon. For a library cartoon, open the picture first and design the questions from
   what you see.
3. **Write the questions**: 1–2 per drawn cartoon, 2–4 for library cartoons, graphs, tables, paired cartoons or a cartoon with a passage. Give
   four short parallel options of similar length and one key. Build each distractor on a named pattern: literal reading; right topic, wrong
   attitude; too extreme; reversed target; true in the world but not the point; detail, not point. Tag each question with
   one skill: main point, tone/attitude, symbol, cartoonist's view, irony/humour, compare, visual detail, inference,
   limits of data, apply rule. Read `references/style-guide.md` once per chat for stems and what makes a cartoon work.
4. **Write the spec and render.** `references/scene-spec.md` lists the settings, people (poses, moods,
   `look`s), objects and chart types. Pick each on purpose: posture and face carry as much as the caption. Save the spec as
   `$WORK/u1.json`, then:

       python $SKILL_DIR/scripts/make_unit.py $WORK/u1.json --out $WORK/u1

   For a later unit in the same reply, add `--first-q 3` (or whichever number comes next) so the numbering runs on.
   This writes the PNG(s), `unit.md` (no answers), and `answers.md` and `unit.json`, which hold the key. Mistakes in the
   spec are listed together; fix them and rerun.
5. **Check before showing anything.**
   - Run `python $SKILL_DIR/scripts/selfcheck.py $WORK/u1` and fix every ✗.
   - Open the PNG with your image viewer: key labels legible, nothing important hidden, faces clear. If you can't view
     images, say the drawing was only machine-checked.
   - Reread it cold. Does the joke land without explanation? Is the key clearly best, with at least one tempting rival?
     If not, change the caption or a label.
6. **Present without answers.** Run `python $SKILL_DIR/scripts/present.py $WORK/u1 $OUT/u1`, which copies only the
   stimulus. Share the image(s) with your file-sharing tool if you have one, and put the whole unit in your reply:
   context line, passage, image(s), questions with options A–D.
   Before the reveal, never print, copy or quote `answers.md` or `unit.json`: the user can expand every command and see
   its output. The spec you write is visible there too, so suggest they don't expand the steps.
7. **Reveal** only when the user asks, answers, or finishes the set. Read `answers.md` (the script mixed the options, so
   the letters in your spec are out of date), then give the key, the
   explanation and why each distractor fails. Mark any answers they gave and name the skills missed.
8. **Progress table.** Files don't survive between chats, so end each reveal with a short markdown table (date, format,
   skill per question, right/wrong) to paste into a later chat. If they paste one, add to it and favour the weakest skills.

## Other paths

- **Choosing a less common format** (strip, paired cartoons, abstract system, image): `references/stimulus-catalogue.md`.
- **Real historical cartoons:** `references/public-domain-sources.md` (bundled library, the user's own upload, or a search).
- **No code execution:** draw the cartoon as SVG: black 1.5 px strokes, `stroke-linecap="round"`, white fills, simple
  figures with clear postures and faces, labels in bold capitals, italic serif caption below in single quotes.
  Spread the right answers over A–D.

Questions, passages and drawings are original. The only pictures reused are the bundled public-domain cartoons and the
user's own upload. Never reproduce anything from ACER or another publisher.
