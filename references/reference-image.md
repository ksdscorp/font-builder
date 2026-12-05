# Using a reference (OPTIONAL)

Run this step only when the user provides a specimen image, logo or font name as a
style reference. Without one, start from a preset and adjust it to the user's request.

## Rules

- A reference is for **style traits** only, never exact shapes. Do not trace, measure
  individual glyphs to imitate them, or import outlines from a font file.
- Do not use the reference font's name in the family name, metadata or specimen text.
- If the reference is a commercial font (™, a price or a licence shown), say once and
  briefly that the result is an original design inspired by that style, not a copy.
- If the reference is on the `PROTECTED` list in `build.py`, do not use it as a basis for
  a new font.
- Decide the genre first: sans, serif (slab, bracketed or hairline) or script. If the
  style is out of scope (connected script, blackletter, textured decorative), say so
  plainly and offer the closest genre.

## Genre from the reference

| What you see | Genre / preset |
|---|---|
| No feet, even strokes | `sans` |
| Square feet as thick as the strokes | `serif-slab` |
| Feet curving into the stem, moderate contrast | `serif-bracketed` |
| Extreme contrast, hairline feet, vertical stress | `serif-hairline` |
| Pen-like thick/thin, slanted, with tails | `script-broadnib` (tune `script.nib_angle`, `slant`) |

## Observed trait → config parameter

| Trait | Parameter | Direction |
|---|---|---|
| Very round O and bowls | `style.round_squareness` | 2.0–2.2 |
| Squarish O (squircle) | `style.round_squareness` | 2.5–3.2 |
| Square-looking counters | `style.counter_squareness` | round_squareness + 0.3 or more |
| Horizontals almost as thick as verticals (monoline) | `style.contrast` / `contrast_heavy` | 0.92–1.0 |
| Clearly thinner horizontals | `style.contrast` / `contrast_heavy` | 0.70–0.82 |
| Wide / extended | `style.width` | 1.05–1.15 |
| Narrow / condensed | `style.width` | 0.85–0.95 |
| Loose / tight spacing | `style.spacing` | 1.1 / 0.92 |
| Soft rounded corners | `style.corner_softness(_heavy)` | 6–12 |
| Sharp corners | `style.corner_softness(_heavy)` | 0–2 |
| Large / small x-height (relative to caps) | `metrics.xheight` | 540–560 / 470–500 |
| Heaviest weight in the reference | `weights[-1].stem` | stem thickness ÷ cap height × 700 |
| Italic slant | `italic.angle` | 8–14 |
| Long / short serifs | `serif.length` | 0.65 / 0.35 |
| Thick / thin serifs | `serif.thickness` | 1.0 / 0.35 |
| More contrast in a script pen | `script.nib_angle` (lower) and `script.hairline` | 25–30, 0.08 |
| More upright / more slanted script | `script.slant` | 4 / 14 |

To estimate a stem: measure the width of the vertical stroke of `I` or `H` against the
cap height in the image, and multiply the ratio by 700.

## Traits the config cannot express

Special forms such as a double-storey `g`, an `R` with a curved leg or a `t` with a tail
need edits to glyph functions (see `glyph-system.md`). Tell the user when a trait will
not carry over instead of silently dropping it.

## Report to the user

Before building, write 3–5 short points: traits taken from the reference, the parameter
values chosen, and traits that cannot be reproduced (with the reason). Then build.
