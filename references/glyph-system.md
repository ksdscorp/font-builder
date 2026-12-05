# Glyph system and config

## Config (`config.json`)

| Field | Meaning |
|---|---|
| `family` | Family name (ASCII). Used in every file name and in metadata. |
| `genre` | `sans`, `serif` or `script`. |
| `version`, `designer`, `vendor_id` (4 letters), `copyright` | Metadata. Leave empty if the user gives none. |
| `weights[]` | `name` (standard weight name), `class` (100–900), `stem` (thickness of a capital vertical stroke, font units). |
| `italic.enabled`, `italic.angle` | Make an oblique italic for each weight, angle in degrees. Ignored for script. |
| `formats` | Any of `ttf`, `otf`, `woff2`. |
| `metrics.cap/xheight/ascender/descender` | Vertical proportions (UPM 1000). Keep cap at 700. |
| `metrics.line_ascent/line_descent` | Line height (hhea/typo); total around 1180–1220. |
| `style.contrast`, `contrast_heavy` | Horizontal/vertical stroke ratio at the lightest and heaviest weight (interpolated). |
| `style.round_squareness` | Superellipse exponent of outer bowls: 2 = ellipse, 3 = squircle. |
| `style.counter_squareness` | Exponent of inner counters; slightly above the outer value keeps diagonals from getting heavy. |
| `style.corner_softness(_heavy)` | Radius for rounding convex corners, interpolated per weight. |
| `style.width` | Horizontal scale of all glyphs (0.85–1.15). Vertical stems thin with it, so raise `stem` slightly below 0.95. |
| `style.spacing` | Sidebearing multiplier. |
| `style.kerning` | Build a basic `kern` feature. |
| `serif.style` | `slab`, `bracketed` or `hairline`. |
| `serif.length`, `serif.thickness` | Serif projection (× stem) and foot thickness (× horizontal stroke). |
| `serif.bracket` | Bracket radius for `bracketed` (× stem). |
| `serif.a_form` | `double` (double-storey a, typical for serifs) or `single`. |
| `script.nib_angle` | Pen angle from horizontal. Lower = more contrast between horizontals and verticals. |
| `script.hairline` | Nib thickness relative to its length: the thinnest possible line. |
| `script.slant`, `script.width` | Letter slant and width multiplier. |
| `specimen.*` | Specimen text and colours (`sample`, `waterfall`, `tagline`, `ink`, `paper`, `accent`). |

The guard (`check_guard` in `build.py`) compares `contrast`, `contrast_heavy`,
`round_squareness`, `counter_squareness`, `width`, `xheight` and `italic.angle` with each
`PROTECTED` entry. At least two must differ meaningfully. The list is empty by default.

## Serif genre (`genre_serif.py`)

Serifs are added automatically after the sans glyphs are built. The script finds flat
stroke ends lying exactly on the baseline, descender, x-height, cap height or ascender:
- an end about one stem wide gets a foot on both sides. Lowercase vertical stem heads get
  a serif to the left only.
- a wide end (a bar) on a capital gets a serif outward where a stem meets it, and a
  vertical beak at a free end (E, F, L, T, Z).
- exceptions: the apex of A, the bottoms of V/W/v/w, the middle apex of W, and figures
  other than 1 and 4.
Change `SKIP_TOP`, `SKIP_BOTTOM` and the rules in `serifize()` for other behaviour.

## Script genre (`genre_script.py`)

Each glyph is a list of strokes (centre-line points). `Pen.stroke()` sweeps a rectangular
angled nib along the stroke using a convex hull per segment. Helpers:
- `arc(cx,cy,rx,ry,a0,a1)`: arc points (may run downward for clockwise)
- `tail(x, ty, rt, y_from)`: down, then an exit flick to the right
- `hook_left(x, y_bot, ty, r)`: descender hook to the left (g, j, f, y)
- `Pen.dot()`: a pen dot (i, j, punctuation, accents)
Glyphs not defined in `SGL` fall back to the sans version. Script letters are spaced by
their body above the baseline, so descender hooks may tuck under neighbours.

## Units and per-weight parameters (`P` in `geom.py`)

- `p.w`: capital stem, `p.h`: capital horizontal stroke (`w × contrast`)
- `p.lw`, `p.lh`: lowercase stem and horizontal (`0.94 × w`)
- `p.ov`: overshoot of round letters, `p.S`: base sidebearing, `p.dw`: `w - 86`, used to
  widen glyphs as weight increases
- `p.t`: 0 at stem 86 and 1 at stem 204, for interpolation

## Geometry helpers (`geom.py`)

- `rect(x0,y0,x1,y1)`: rectangle for stems and bars
- `ring(cx,cy,rx,ry,wx,wy)`: superellipse bowl (outer minus inner), side thickness `wx`,
  top/bottom `wy`
- `keep/cut(shape,cx,cy,a0,a1)`: keep or remove the angular sector a0→a1 (degrees,
  counter-clockwise). Used for c, e, s, J, hooks and terminals.
- `dg(xb,yb,xt,yt,d)`: diagonal with horizontal cuts (A, V, W, X, Y, N, Z, 7); `hwid()`
  gives its horizontal width
- `sl(p0,p1,d)`: straight stroke with perpendicular ends (Q tail, Ø slash)
- `path(pts,d)`: stroked polyline (chevrons, braces)
- `ept(...)`: point on a ring's centre line at a given angle, for joining diagonals
- `U(...)`: union; `mv/sc/flipx/flipy/rot180`: transforms

## Writing or changing a glyph (`glyphs.py`)

```python
@G('x', ('D', 'D'))          # character, (left side type, right side type)
def x_(p):
    return X_shape(520 + 0.5 * p.dw, XH, p.lw * 0.95)
```
- Draw with the ink's left edge around x=0 and the baseline at y=0. Spacing comes from
  the bounding box.
- Side types: `S` straight, `R` round, `D` diagonal/open, `T` punctuation, `N` zero.
- Write widths as `base + k × p.dw` so they widen in heavier weights.
- Use `p.w/p.h` for capitals and `p.lw/p.lh` for lowercase.
- Figures are tabular; `Wd(p)` sets their width.

Ideas for new variants: double-storey `g`, `R` with a curved leg (keep a ring sector for
the leg), `t` with a tail (an upturned `J` hook), rounded terminals (`path(..., join=1)`
with round caps).

## Accented letters

Composed automatically in `build.py → compose()` from `unicodedata.decomposition` for
U+00C0–U+017F and Ș ș Ț ț. Mark shapes live in `mark()` (`glyphs.py`, or
`genre_script.py` for script). Placement:
- top marks: centred over the x-height or cap part, `gap` above the ink
- cedilla and comma below: centred under the bottom; for t/T under the stem
- ogonek: bottom right (centred on i/I, slightly right on e)
- ď ľ Ľ ť use a comma-shaped caron; Latvian ģ ķ ļ ņ ŗ use a comma below or above.

## Adding characters

1. New glyph: add an `@G('char')` function in `glyphs.py` (or `@S` in `genre_script.py`).
2. Accented letters outside the range: extend `rng` in `composites()` and, if needed,
   add a mark to `MARKS` and `mark()`.
3. Other scripts (Greek, Cyrillic, Vietnamese) need new base glyphs; Vietnamese also
   needs horns (ơ ư) and stacked accents.
4. Rebuild one style and check with `grid.py` before a full build.

## Kerning

`KERN` in `build.py` holds pairs per base letter with values at Regular weight.
`LEFT_GROUP/RIGHT_GROUP` extend them to accented and similar letters. Values scale by
about +20% at the heaviest weight and follow `style.width`.

## Common problems in heavy weights

- Counters of e/a/8/B/@/% closing: lower `contrast_heavy`, reduce the heaviest `stem`,
  or widen that glyph.
- « » chevrons touching: adjust spacing in `guil()`.
- i/j dots too close to the x-height: raise `metrics.ascender` or lower `p.df` (dot size
  factor).
