# Cleaning and typesetting

## Coordinates

All boxes are in the **1333-px-wide preview** that `grid.py` writes. Scale to the source
is automatic (source width ÷ 1333). **Measure every box on the grid preview.** Guessed boxes
on screentone pages wiped art and smeared a face, and several `NO FIT` warnings on one page
mean the boxes are wrong, not the text.

## Batch file

```json
{"page010": [
   ["s", 1030, 258, 1155, 425, "مجرد ليلة كئيبة لعينة أخرى."],
   ["x", 1100, 1302, 1100, 1302, "طب!", {"size": 46, "ellipse": [1100,1302,62,30,-6], "skip_clean": true}]],
 "page011": {"inpaint": [{"rect": [55,90,490,210], "mode": "all"}],
             "keep": [[305,160,435,222]], "whiten": [[1200,0,1333,240]],
             "blocks": [ ... ]},
 "page012": []}
```

- **Kinds:** `s` speech (Almarai), `n` narration (Scheherazade New), `x` shout or sound effect (Lalezar), `f` sfx.
- **Box:** `[x0,y0,x1,y1]` is the area the text was in. The cleaner removes the letters it
  finds there, and the text fits into the bubble's white area around it.
- **Wordless pages:** an empty list renders them, so every page reaches `output/`.

### Block options

| Option | Effect |
|---|---|
| `"size": n` | fixed font size; with `x` and no `\|`, draws a single unwrapped line centred on the box |
| `"a\|b"` in the text | forced line breaks |
| `rotate: 90`, `tilt: deg` | vertical or tilted lettering (sound effects, spine titles) |
| `stroke: n`, `strokecolor`, `color` | outlined lettering, e.g. white with a black stroke over art |
| `ellipse: [cx,cy,rx,ry,angle]` + `fillcolor` | paints a blob first: a new bubble, or a label background |
| `fill: true` + `fillcolor` | flood-fills the box (captions, title bars); the text gets the whole box |
| `skip_clean: true` | don't erase anything (labels beside drawn sound effects) |
| `pad: n` | how far the cleaner searches around the box (default 170). Lower it when it eats nearby art |
| `erode: n` | margin inside the bubble (default 11). Lower it for tiny bubbles |
| `grow: n` | how far beyond the box the text may spread inside the bubble |
| `maxdim: n` | largest letter the cleaner removes (raise it for big lettering) |

### Page keys

- `inpaint`: LaMa repaint regions. `mode: "all"` repaints the whole rectangle;
  `"bright"` repaints only white lettering blobs (min_area); `"red"` repaints red lettering.
- `keep`: rectangles protected from inpainting.
- `whiten`: rectangles painted plain white (margins, gutters).

## Sound effects

1. **Plain or simple background:** inpaint the lettering and redraw it in Arabic at a
   similar size and angle (Lalezar, stroke, tilt).
2. **Dense art (crowds, foliage, hatching, rooftops):** **don't erase.** Inpainting
   smears it, which is worse than leftover English. Keep the drawn letters and add a small
   Arabic label beside them: `skip_clean` plus a small `ellipse` with `fillcolor`.
3. Keep one Arabic term per sound across the book and record it in the glossary:
   طق طق (rails or knocking), لهاث! (panting), طخ (impact), ووووش (whoosh), خشخشة (rustle),
   دق دق (heartbeat), ششش (rain), هيااا (crowd roar).

## Text that isn't speech

- **Chapter titles:** match the original's position and style. Vertical spine titles use `rotate: 90` with a `fill` bar.
- **Signs and notes:** redraw in place on plain backgrounds; otherwise add a «اللافتة: …» caption on a `fill` strip near the sign.
- **Footnotes:** a `fill` strip in the margin, size 20–24, text beginning with `*`.
- **Covers and logos:** inpaint the logo, redraw it large in Lalezar with a stroke, and check at full size for leftover letter shapes.
- **Back covers:** sample the background colour for `fillcolor`, so boxes don't look pasted on.

## Pitfalls (each one happened)

- **Neighbouring text:** cleaning one bubble used to erase a neighbour's new text. The engine now cleans all bubbles before typesetting any; keep it that way.
- **Digits and Latin in Arabic lines** (1949, GHQ, CIA) need their own direction, which the engine handles; check their order in the render.
- **Text clipped at the page edge:** tilted or vertical text near the edge used to clip; the engine handles that, but look at edges anyway.
- **Bubbles with art inside or nearby:** the cleaner can take nearby marks. Lower `pad` or narrow the box; if the bubble still has a leftover letter, raise `pad` slightly. Look at the face next to every bubble.
- **Tiny bubbles** (gasps, «هاه؟»): use `erode: 2–3`, a small fixed size, or a `fill` box.
- **`LEFTOVER marks` in the report:** usually screentone or art inside the bubble. Confirm it by eye; it's a hint, not proof.
- **Review sheets are small:** crop and view at full size before calling a page clean.
- **Colour pages:** `fill` needs the real background colour, or the default (median of the box's edges).
