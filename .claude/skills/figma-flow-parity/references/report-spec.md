# report.json

`.claude/skills/figma-flow-parity/scripts/parity_report.py` (this skill's script, run from the hub root) turns
this file into `report.html` and the PDF. Image paths are relative to the folder
holding report.json. `example-report.json` beside this file is the complete check-out report (English) that produced
the reference PDF: copy its shape.

## Pages

1. **Flow** (one tall page): title, subtitle + marker legend, the verdict box top right, then one lane per platform,
   stacked: Figma, Android, iPad. Each lane is a grid of `columns` (default 6) × rows. Row 1 is the main path with
   larger thumbnails; rows 2+ are branches. Nodes carry their markers underneath. A node whose markers include a
   `functional` difference gets an orange border in the app lanes.
2. **Screen by screen**, three blocks per page: Figma | Android | iPad screenshots, then the block's numbered
   descriptions on the right.
3. **Functional table**, then "How it was tested".

## Top level

| Key | Type | Notes |
|---|---|---|
| `title` | string | also the footer |
| `lang` | `"en"` or `"pt-BR"` | picks the fixed labels; `labels` overrides any of them |
| `pdfName` | string | file name without `.pdf`; default `report` |
| `subtitle` | string | the sources and the date, one or two lines |
| `verdict` | `{tone, title, text}` | `tone`: `warn` (orange, functional differences found) or `ok` (green, none) |
| `columns` | int | grid columns per lane; 6 fits 6 main-path screens |
| `lanes` | array | in order `figma`, `android`, `ios`; leave a lane out if that platform was not run |
| `differences` | object | `"<n>": {kind, title, text, rule?, ipad?}` |
| `blocks` | array | the screen-by-screen pages |
| `functional` | object | `{title, intro, rows, howTested}` |

## lanes[]

```json
{ "key": "android", "title": "Android", "subtitle": "native app, emulator 1920×1200, STG data",
  "allScreens": [1, 2],
  "nodes": {
    "search": {"col": 0, "row": 1, "img": "android/a02-search.png", "title": "Empty search", "sub": "keyboard open", "marks": [3, 4]},
    "home":   {"col": 5, "row": 1, "placeholder": "Outside this Figma section", "title": "Home"}
  },
  "edges": [
    {"type": "right", "from": "search", "to": "results", "label": "Types 3+\nletters"},
    {"type": "down-left", "from": "confirm", "to": "error", "label": "Error 500", "error": true}
  ] }
```

- `allScreens`: markers for differences that apply to every screen (shown at the lane's right edge).
- A node with no `img` shows `placeholder` in a dashed box: use it for a screen that exists outside the section or
  could not be captured, and say which.
- Edge types: `right` (same row, from left to right; `note` adds italic text under the pill), `down` (to the node
  below), `down-left` (the same, 34 px left, for a second arrow out of one node), `elbow` (down, across, down: to a
  branch in another column), `up` (from a branch up to a main-row node, e.g. cancel → Home). `error: true` draws it
  red. `\n` in a label breaks the line; keep labels to about two short lines.
- Keep the same node ids and columns in every lane so the three flows line up; a step that exists only in the app
  (a confirmation modal) takes a column the Figma lane leaves empty, and the Figma edge skips it with a `note`.

## differences

```json
"17": { "kind": "functional",
        "title": "Confirmation modal on Check Out",
        "text": "Android opens \"Check Out?\" and checks out only after Confirm. Figma checks out at once.",
        "rule": "In the app's screen map (check-out)",
        "ipad": "also opens the modal, with another look (26)" }
```

- `kind`: `ui` (red), `functional` (orange), `platform` (teal, iPad × Android). Every number used anywhere must be
  described here; the script stops on one that is not.
- `rule`: the repo rule the app follows, with its section. Leave it out when none applies.
- `ipad`: how the iPad does the same thing. Leave it out for `platform` items.
- `text` may use `<b>`, `<i>`, `<br>`; everything else is escaped.

## blocks[]

```json
{ "title": "API error on check-out",
  "figma":   {"img": "figma/f07-api-error-toast.png", "caption": "Toast \"Failed to Check Out\""},
  "android": {"img": "android/b03-error-500.png", "caption": "Simulated 500"},
  "ios":     {"placeholder": "Not captured: the keyboard cannot be opened on the simulator"},
  "marks": [18, 19],
  "same": "Optional green note: no difference in behaviour here." }
```

A missing side (no key) renders an empty dashed box; prefer a `placeholder` that says why.

## functional

```json
{ "title": "Functionality: one difference, the confirmation modal",
  "intro": "Every path drawn in the Figma flow was walked on Android and iPad…",
  "rows": [
    {"path": "Search by name", "figma": "Lists checked-in visitors matching the name.",
     "android": "\"testing\" listed the test visitors.", "ios": "\"testing\" listed the test visitor.",
     "result": "Same", "kind": "same"}
  ],
  "howTested": [["Android", "emulator …"], ["iPad", "simulator …"], ["Failures", "fault proxy …"], ["Figma", "file …, node …"]] }
```

`kind`: `same` (green), `different` (orange row), `no-design` or `untested` (blue). The `android` and `ios` cells
say what was done on the device, with the data used.
