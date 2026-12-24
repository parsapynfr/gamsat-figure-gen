# Unit spec for `scripts/make_unit.py`

A unit is one JSON file (no comments allowed inside it). Decide the concept and questions first, then express the scene.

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
    {"stem": "The joke in this cartoon is that", "options": ["…", "…", "…", "…"], "answer": "A", "skill": "irony/humour",
     "explanation": "why the key is right", "why_wrong": {"B": "literal reading: …", "C": "…", "D": "…"}}
  ]
}
```

The script mixes the options, so the letters in the finished unit differ from the ones here. In explanations, name an
option by its words, never by its letter. Options that are numerals or numbers (`I and IV only`, `12 %`) keep their order:
for those, write the list so that the key's letter varies from question to question.

| key | use |
|---|---|
| `format` | K1 single panel · KS strip (one cartoon, 2–4 panels) · KP paired (two cartoons) · KT cartoon with passage · SG graph · ST table · CD conceptual diagram · AB abstract system · IM image |
| `context` | optional italic line above the stimulus |
| `passage` | original text, 80–250 words (KT, or rules for AB) |
| `cartoons` | each has `panels`, and optionally `caption`, `label` ("Cartoon I") and `border` (default true) |
| `chart` | see below |
| `table` | `{"caption": "Table 1 …", "header": […], "rows": [[…]], "note": "…"}` |
| `image` | `{"library": "<id>"}` for a bundled real cartoon (ids in `public-domain-sources.md`; fills in `context`, caption and credit, and anything you give yourself wins). For the user's own file: `{"path": "…", "credit": "Artist, Title, Publication, date. Source, identifier. Public domain."}`, plus an optional `caption` |

A unit needs at least one of `cartoons`, `chart`, `table` or `image`.

## Panel world
x runs 0–10 left to right, y 0–7.5 upwards, floor at y = 1. A standing adult (`s` 1) is about 3.9 units tall.
**Fill the frame:** use `s` 1.1–1.25 for one or two main figures, 0.7–0.9 for more, 0.6 for children. Later elements are
drawn in front, so list a desk after the person behind it. Every element needs `x`.

A panel takes `elements`, `bubbles`, `signature`, `floor` (default true) and `setting`: `office`, `clinic`, `street`, `home`,
`classroom`, `stage` or `none` (default). A setting is a thin-lined room with only neutral things in it. Choose one unless
emptiness is the point. **Add on purpose** anything a question will rest on (a clock, a second cup, a picture).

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

**Check the mood against the key.** A sincere but oblivious speaker is `smile`; `smug` looks knowing and changes the answer.
`tired` and `surprised` have open mouths, so in a captioned cartoon don't give them to someone who isn't the speaker
unless they are meant to be trying to talk.

### Objects
| kind | parameters (defaults) | notes |
|---|---|---|
| `desk` | `y` 1, `w` 2.2, `text` | text sits on the front; top surface is at y 2.2 |
| `chair` | `facing` | pair with a seated person at the same x |
| `door` | `text` (door sign) | |
| `sign` | `y` 4.5, `text`, `w`, `post` true | |
| `window` | `y` 3.5, `w`, `h`, `night` false | night = black pane with moon |
| `podium` | `text` | always in front; put the speaker at the same x with `y0` about 1.5 |
| `ladder` | `h` 4.5 | success, hierarchy |
| `scales` | `tilt` 0.3 (+ = left heavier), `left`, `right` labels | justice, trade-offs |
| `money_bag` | `y`, `text` "$" | |
| `globe` | `y` 3, `r` | the world, environment |
| `screen` | `y` 2.2, `w`, `h`, `text`, `stand` | TV, laptop, phone (small w and h) |
| `building` | `w`, `h`, `text`, `columns` | columns = court, parliament, museum |
| `tree`, `plant`, `bed`, `cliff` | `cliff` takes `side` | |
| `box` | `y`, `w`, `h`, `text` | any labelled object |
| `newspaper` | `y`, `text` (headline) | |
| `crowd` | `n` 6, `w` 4, `mood` (any mood, or happy), `facing` (towards the middle) | the public, staff, voters: varied people in two rows |
| `clock` | `y` 5.6, `time` "10:10", `r` | |
| `picture` | `y` 4.6, `w`, `h`, `subject` landscape/portrait/blank | |
| `papers`, `cup` | `y` 2.3 | sit on a desk |
| `bag`, `lamp`, `eye_chart` | | |
| `sofa` | `w` 3.4 | list it before the person sitting on it |
| `dog` | `facing` | |
| `arrow` | `y`, `dx`, `dy`, `text` | all required except `text` |

## Bubbles and captions
- `{"speaker": 0, "text": "…", "pos": [5, 6]}`: `speaker` counts the `person` elements from 0; `pos` is the bubble's centre
  and defaults to just above the speaker's head. At most 15 words, set in capitals automatically.
- Prefer one caption (quotation marks are added) **or** 1–2 bubbles, not both.
- The tail is short and points at the speaker, so keep the bubble within about 2 units of the head.
- Two speakers need about 4 units between them, or different `pos` heights.

## Charts
```json
"chart": {"kind": "bar", "caption": "Figure 1 Hours of unpaid care per week by age group, 2019",
          "categories": ["15–24", "25–44", "45–64", "65+"], "series": {"women": [6, 14, 17, 11], "men": [3, 7, 9, 8]},
          "ylabel": "hours per week"}
```
Up to 4 series, one value per category. `kind`: `bar` (needs `ylabel`), `dotplot` (needs `xlabel`), `radar`, or `quadrant`
(only `caption` and `"axes": [left, right, bottom, top]`; quadrants are numbered I–IV).
