# Unit spec for `scripts/make_unit.py`

A unit is one JSON file (no comments allowed inside it). Decide the concept and questions first, then express the scene.

```json
{
  "format": "K1",
  "theme": "work and wellbeing",
  "context": "The following cartoon appeared in a business magazine.",
  "cartoons": [
    {"caption": "Attendance at the mindfulness workshop is compulsory. It will run from six until midnight.",
     "panels": [{"signature": "Wren",
                 "elements": [{"kind": "person", "x": 2.2, "y0": 1.7, "s": 0.8, "arm": "point", "wear": ["tie"]},
                              {"kind": "podium", "x": 2.2, "text": "HR"},
                              {"kind": "crowd", "x": 7.2, "n": 6, "mood": "tired"}],
                 "bubbles": []}]}
  ],
  "questions": [
    {"stem": "The joke in this cartoon is that", "options": ["…", "…", "…", "…"], "answer": "A", "skill": "irony/humour",
     "explanation": "why the key is right", "why_wrong": {"B": "literal reading: …", "C": "…", "D": "…"}}
  ]
}
```

| key | use |
|---|---|
| `format` | K1 single panel · KS strip (one cartoon, 2–4 panels) · KP paired (two cartoons) · KT cartoon with passage · SG graph · ST table · CD conceptual diagram · AB abstract system · IM image |
| `context` | optional italic line above the stimulus |
| `passage` | original text, 80–250 words (KT, or rules for AB) |
| `cartoons` | each has `panels`, and optionally `caption`, `label` ("Cartoon I") and `border` (default true) |
| `chart` | see below |
| `table` | `{"caption": "Table 1 …", "header": […], "rows": [[…]], "note": "…"}` |
| `image` | `{"path": "…", "credit": "Artist, Title, Publication, date. Source, identifier. Public domain."}` |

A unit needs at least one of `cartoons`, `chart`, `table` or `image`.

## Panel world
x runs 0–10 left to right, y 0–7.5 upwards, floor at y = 1. A standing adult (`s` 1) is about 4.3 units tall. Use `s`
0.7–0.9 for crowded scenes and 0.6 for children. Later elements are drawn in front. Every element needs `x`.

| kind | parameters (defaults) | notes |
|---|---|---|
| `person` | `pose` stand/sit, `facing` right/left, `mood` neutral/smile/frown/worried/smug, `s` 1, `wear` [tie, glasses, hat, long hair, bald, dark coat, crown], `arm` down/point/up/hold, `y0` 1 (feet), `name` (label under the figure) | |
| `desk` | `y` 1, `w` 2.2, `text` | text sits above the desk top |
| `chair` | `facing` | pair with a seated person at the same x |
| `door` | `text` (door sign) | |
| `sign` | `y` 4.5, `text`, `w`, `post` true | |
| `window` | `y` 3.5, `w`, `h`, `night` false | night = black pane with moon |
| `podium` | `text` | put the speaker at the same x with `y0` about 1.6 and `s` 0.8 |
| `ladder` | `h` 4.5 | success, hierarchy |
| `scales` | `tilt` 0.3 (+ = left heavier), `left`, `right` labels | justice, trade-offs |
| `money_bag` | `y`, `text` "$" | |
| `globe` | `y` 3, `r` | the world, environment |
| `screen` | `y` 2.2, `w`, `h`, `text`, `stand` | TV, laptop, phone (small w and h) |
| `building` | `w`, `h`, `text`, `columns` | columns = court, parliament, museum |
| `tree`, `plant`, `bed`, `cliff` | `cliff` takes `side` | |
| `box` | `y`, `w`, `h`, `text` | any labelled object |
| `newspaper` | `y`, `text` (headline) | |
| `crowd` | `n`, `w`, `mood` neutral/tired/angry/happy | the public, staff, voters |
| `arrow` | `y`, `dx`, `dy`, `text` | all required except `text` |

## Bubbles and captions
- `{"speaker": 0, "text": "…", "pos": [5, 6]}`: `speaker` counts the `person` elements from 0; `pos` is the bubble's centre
  and defaults to just above the speaker's head. At most 15 words, set in capitals automatically.
- Prefer one caption (quotation marks are added) **or** 1–2 bubbles, not both.
- Two speakers need about 4 units between them, or different `pos` heights.

## Charts
```json
"chart": {"kind": "bar", "caption": "Figure 1 Hours of unpaid care per week by age group, 2019",
          "categories": ["15–24", "25–44", "45–64", "65+"], "series": {"women": [6, 14, 17, 11], "men": [3, 7, 9, 8]},
          "ylabel": "hours per week"}
```
Up to 4 series, one value per category. `kind`: `bar` (needs `ylabel`), `dotplot` (needs `xlabel`), `radar`, or `quadrant`
(only `caption` and `"axes": [left, right, bottom, top]`; quadrants are numbered I–IV).
