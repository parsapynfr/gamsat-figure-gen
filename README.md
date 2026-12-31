# GAMSAT practice skills for Claude

Two Claude skills that write original GAMSAT-style practice questions with proper figures. Answers stay hidden until you
ask for them.

| Skill | Makes |
|---|---|
| `gamsat-s3-graphs` | Section 3 units: 24 types of graph, table and scientific diagram, with keys computed from the same data as the figure |
| `gamsat-s1-visuals` | Section 1 units: passages, black-and-white cartoons (drawn by the skill, or real ones from before 1929), social-science graphs, tables and conceptual diagrams |

## Samples

| Section 3 | Section 1 |
|---|---|
| ![Oxygen saturation curves at three temperatures](docs/s3-graph.png) | ![Cartoon about a compulsory mindfulness workshop](docs/s1-cartoon.png) |
| ![Hormone feedback diagram](docs/s3-feedback.png) | ![Radar chart comparing three invented cities](docs/s1-radar.png) |
| | ![Waiters standing behind guests at a banquet, drawn by Phil May in 1897](skills/gamsat-s1-visuals/library/banquet-waiters.jpg) |

A question from the first graph:

> At 15 °C and an oxygen partial pressure of 12 kPa, the saturation of haemocyanin is closest to
>
> **A** 30 %  **B** 48 %  **C** 70 %  **D** 86 %

<details>
<summary>Answer</summary>

**C.** Go up from 12 kPa to the 15 °C curve (dashed) and across: 70 %.

- A: read down from 100 %, so it is the unsaturated fraction
- B: read from the 25 °C curve
- D: read from the 5 °C curve

</details>

Questions are written at **exam level**, on the model of published GAMSAT papers. In Section 3 most need two or more linked steps. In
Section 1 most leave you choosing between two close options, and Claude answers each new unit blind, without the key, before you see it.

## Install in claude.ai

1. Download `gamsat-s3-graphs.zip` and `gamsat-s1-visuals.zip` from the
   [latest release](https://github.com/parsapynfr/gamsat-figure-gen/releases/latest). Don't unzip them.
2. In claude.ai, turn on code execution in the settings, then upload each zip on the Skills page.

Nothing else is needed. To build the zips yourself, run `python build.py` and look in `dist/`.

## Install in Claude Code

You need Python 3.10 or newer.

```
git clone https://github.com/parsapynfr/gamsat-figure-gen.git
cd gamsat-figure-gen
pip install -r requirements.txt
```

Then copy the two folders inside `skills/` into `.claude/skills/` in your home folder, and start a new session.

## Use

Just ask:

- "Give me GAMSAT S3 questions"
- "Give me GAMSAT S1 questions"
- "Five Section 3 units, mostly chemistry"
- "A titration curve question"
- "A cartoon about technology"
- "A real historical cartoon to practise visual detail"
- "A Punnett square question on epistasis"

Say "answers" when you're ready. Claude then gives the key, the working, and what separates the closest options.

You can also make Section 3 units without Claude:

```
python skills/gamsat-s3-graphs/scripts/make_unit.py --list
python skills/gamsat-s3-graphs/scripts/make_unit.py --type titration --out out/unit1
```

The questions are in `out/unit1/unit.md` and the answers in `out/unit1/answers.md`.

## Limits

- Section 3 keys that depend on numbers are recomputed automatically. Conceptual Section 3 questions and all Section 1
  questions rely on Claude's judgement, so query anything that looks wrong.
- This is practice material, not a prediction of the real exam. The level is modelled on published papers but has not been
  tested on people who have sat the exam.
- Chemical structure questions need RDKit. Without it, random sets leave that type out.
- Cartoons the skill draws are simple line drawings built from a fixed set of people and objects.

## Development

`python tests/test_skills.py` renders every type and checks it. Add a number for more random seeds.

## Licence and disclaimer

[MIT](LICENSE) for the code and text: free to use, change and share, with no warranty.

The 18 real cartoons in `skills/gamsat-s1-visuals/library/` are in the public domain. Each one's artist, source and date
are in `index.json` there. The Kalam font used for lettering has its own licence, the
[SIL Open Font License](skills/gamsat-s1-visuals/fonts/Kalam-OFL.txt).

GAMSAT is a trademark of its owner and is used here only to say what the practice is for. This project is independent and
is not affiliated with, endorsed by or approved by ACER. Apart from the public-domain cartoons,
the questions, passages, data and drawings are original or computer-generated. Please don't post real exam questions in issues or pull requests.
