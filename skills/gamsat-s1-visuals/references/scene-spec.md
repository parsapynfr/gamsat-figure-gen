# Unit spec for `scripts/make_unit.py`

A unit is one JSON file, without comments. Unknown words and impossible values are reported, so choose freely from the lists.

```json
{
  "format": "K1",
  "theme": "work and wellbeing",
  "context": "The following cartoon appeared in a business magazine.",
  "cartoons": [
    {"caption": "Attendance at the mindfulness workshop is compulsory. It will run from six until midnight.",
     "panels": [{"setting": "office", "signature": "Wren",
                 "elements": [{"kind": "person", "x": 1.9, "y0": 1.5, "s": 1.15, "look": 4, "mood": "smile", "arm": "point", "wear": ["tie"]},
                              {"kind": "podium", "x": 2.15, "text": "HR"},
                              {"kind": "crowd", "x": 7.2, "n": 6, "mood": "tired"}],
                 "bubbles": []}]}
  ],
  "questions": [
    {"stem": "The speaker is best described as", "options": ["oblivious.", "hypocritical.", "ruthless.", "anxious."], "answer": "A", "rival": "B",
     "skill": "tone/attitude", "for_key": "seen: his open smile", "for_rival": "mindfulness workshop is compulsory",
     "edge": "A hypocrite knows that his words and acts differ, and this face shows no such knowledge.", "flip": "Draw him smug."},
    {"stem": "The cartoon is mainly a comment on", "options": ["wellbeing imposed as a duty.", "wellbeing used as a disguise.", "the length of working days.", "staff who resist new ideas."], "answer": "A", "rival": "B",
     "skill": "main point", "for_key": "is compulsory", "for_rival": "from six until midnight",
     "edge": "The caption announces the compulsion openly, so nothing is being hidden.", "flip": "Have him call the session a gift to the staff."}
  ]
}
```

| question key | meaning |
|---|---|
| `rival` | letter of the runner-up |
| `for_key`, `for_rival` | the words in the stimulus that support each, copied exactly (join pieces with `…`). Begin with `seen:` for something in a picture, chart or table |
| `edge` | one sentence: why the key fits better. Not "the text contradicts it" |
| `flip` | a small change to the stem or stimulus that would make the runner-up right |

An easy way-in question leaves out `rival`, `for_rival` and `flip`. The script mixes the options, so name them by their words, never by
letter. Options that are numerals or numbers (`I and IV only`, `12 %`) keep their order: vary the key's letter yourself.

| key | use |
|---|---|
| `format` | K1 single panel · KS strip (one cartoon, 2–4 panels) · KP paired (two cartoons) · KT cartoon with passage · SG graph · ST table · CD conceptual diagram · AB abstract system · IM image · TX text only |
| `context` | optional italic line above the stimulus |
| `level` | `basic` for a warm-up: only the keys up to `skill` are needed |
| `passage` | the text: 250–450 words for TX, 80–250 for KT, or the rules for AB. `\n\n` between paragraphs or extracts (I, II, III), two spaces and `\n` between lines of verse |
| `cartoons` | each has `panels`, and optionally `caption`, `label` ("Cartoon I") and `border` |
| `table` | `{"caption": "Table 1 …", "header": […], "rows": [[…]], "note": "…"}` |
| `image` | `{"library": "<id>"}` for a bundled cartoon (context, caption and credit are filled in), or `{"path": "…", "credit": "Artist, Title, Publication, date. Source. Public domain."}` with an optional `caption` |

## Panel world
x runs 0–10 left to right, y 0–7.5 upwards, floor at y = 1. A standing adult (`s` 1) is about 3.9 units tall.
**Fill the frame:** `s` 1.1–1.25 for one or two main figures, 0.7–0.9 for more, 0.6 for children. Later elements are in front, so
list a desk after the person behind it. Every element needs `x`.

A panel takes `elements`, `bubbles`, `signature`, `floor` and `setting`: `office`, `clinic`, `street`, `home`, `classroom`, `stage` or `none`
(default). A setting holds only neutral things: add on purpose anything that a question rests on (a clock, a second cup).

### People
`{"kind": "person", "x": 2.6, "pose": "slump", "mood": "worried", "look": 3, "arm": "head", "s": 1.2}`

| parameter | values (default first) |
|---|---|
| `mood` | neutral, smile (open, sincere), smug (heavy lids, one brow up, half smile), worried, sad, tired, bored, frown, angry, surprised |
| `pose` | stand, sit, slump (seated and hunched), lean (standing, bent forward), walk |
| `arm`, `arm2` | down, point, up, hold, crossed, hips, head (hand to the face), reach (hand on a desk when sitting or leaning). `arm2` is the arm further from the reader |
| `facing` | right, left |
| `wear` | list of: tie, glasses, hat, cap, crown, beard, bald, long hair, dark coat, white coat, apron, dress. A hat or cap hides the brows, so avoid it when a question rests on the face |
| `look` | which person it is, see below. Default: 0 for the first person listed in the panel, 1 for the second, … |
| `s`, `y0`, `name` | size 1 · height of the feet 1 · label on the body |

`look`: 0 spiky hair · 1 dark bob, striped dress · 2 short dark hair, long nose · 3 older, bun, spotted dress · 4 older, bald,
stout · 5 curly hair, hooked nose · 6 fair side parting, thin · 7 long dark hair · 8 quiff, striped top · 9 older, fair hair,
stout. In a strip, give a returning character the same explicit `look` in every panel.

**Check the mood against the key.** A sincere but oblivious speaker is `smile`; `smug` looks knowing and changes the answer. `tired` and
`surprised` have open mouths, so they look as if they are speaking.

### Objects
`kind` (its parameters; `y` is the height, `w` and `h` the size, and all are optional):
- `desk` (`w` 2.2, `text` on the front; its top is at y 2.2), with `papers` and `cup` (`y` 2.3) on it; `podium` (`text`): speaker at the same x, `y0` about 1.5
- `chair` (`facing`), `sofa` (`w` 3.4), `bed`: list before the person sitting there, at the same x
- `sign` (`text`, `y`, `w`, `post`), `door` (`text`), `box` (`text`, `y`, `w`, `h`: any labelled object), `newspaper` (`text`, `y`), `money_bag` (`text`, `y`)
- `window` (`y`, `w`, `h`, `night`), `picture` (`y`, `w`, `h`, `subject` landscape/portrait/blank), `clock` (`time` "10:10", `y`, `r`), `lamp`, `plant`, `eye_chart`
- `screen` (`text`, `y`, `w`, `h`, `stand`): television, laptop or phone; `building` (`text`, `w`, `h`, `columns` for a court or museum)
- `scales` (`left`, `right`, `tilt` 0.3, where + means that the left is heavier), `ladder` (`h`), `globe` (`y`, `r`), `cliff` (`side`), `tree`, `bag`, `dog` (`facing`)
- `crowd` (`n` 6, `w` 4, `mood` as above or happy, `facing`): the public, staff or voters in two rows
- `arrow` (`y`, `dx`, `dy` required, `text`)

## Bubbles
`{"speaker": 0, "text": "…", "pos": [5, 6]}`: `speaker` counts the people from 0; `pos` is the bubble's centre, within 2 units of the
head (default: just above it). Use one caption (quotation marks are added) **or** 1–2 bubbles. Two speakers need about 4
units between them, or different heights.

## Charts
```json
"chart": {"kind": "bar", "caption": "Figure 1 Hours of unpaid care per week by age group, 2019",
          "categories": ["15–24", "25–44", "45–64", "65+"], "series": {"women": [6, 14, 17, 11], "men": [3, 7, 9, 8]},
          "ylabel": "hours per week"}
```
Up to 4 series, one value per category. `kind`: `bar` (needs `ylabel`), `dotplot` (needs `xlabel`), `radar`, or `quadrant`
(only `caption` and `"axes": [left, right, bottom, top]`; quadrants are numbered I–IV).
