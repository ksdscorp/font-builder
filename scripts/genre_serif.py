"""Serif genre: adds serifs automatically to the sans skeleton.

Serifs are placed wherever a stroke ends flat on a vertical-metric line
(baseline, descender, x-height, cap height, ascender). Free ends of
horizontal bars on capitals get vertical beaks (E, F, L, T, Z).

config.serif:
  style      "slab" | "bracketed" | "hairline"
  length     serif projection, × stem          (default 0.5)
  thickness  serif thickness, × horizontal stroke (slab 0.9, bracketed 0.6, hairline 0.35)
  bracket    bracket radius, × stem (bracketed only, default 0.35)
  a_form     "single" | "double"   (default double)
"""
from geom import *

SC = CFG.get('serif', {})
STYLE = SC.get('style', 'slab')
LENGTH = SC.get('length', 0.5)
THICK = SC.get('thickness', {'slab': 0.9, 'bracketed': 0.6, 'hairline': 0.35}.get(STYLE, 0.8))
BRACKET = SC.get('bracket', 0.35)
A_FORM = SC.get('a_form', 'double')

SKIP_TOP = set('AÆΛ')
SKIP_BOTTOM = set('VWvw')
OUTER_TOP_ONLY = set('Ww')
DIGIT_BOTTOM = set('14')


def _segments(sh, y, end):
    """Flat stroke ends lying on line y. end='bottom': ink above y; 'top': ink below y.
    Parts of the band where ink continues past the line (round overshoots) are removed."""
    if end == 'bottom':
        band = sh.intersection(box(-1e4, y, 1e4, y + 3))
        beyond = sh.intersection(box(-1e4, y - 8, 1e4, y - 0.5))
    else:
        band = sh.intersection(box(-1e4, y - 3, 1e4, y))
        beyond = sh.intersection(box(-1e4, y + 0.5, 1e4, y + 8))
    cols = [box(pg.bounds[0] - 3, -1e4, pg.bounds[2] + 3, 1e4) for pg in polys(beyond) if pg.area > 1]
    flat = band.difference(U(cols)) if cols else band
    out = []
    for pg in polys(flat):
        x0, _, x1, _ = pg.bounds
        if x1 - x0 < 12:
            continue
        out.append((x0, x1))
    return sorted(out)


def _is_vertical(sh, x0, x1, y, end, depth):
    yy = y + depth if end == 'bottom' else y - depth
    seg = sh.intersection(box(-1e4, yy - 1, 1e4, yy + 1))
    for pg in polys(seg):
        a, _, b, _ = pg.bounds
        if abs(a - x0) < 6 and abs(b - x1) < 6:
            return True
    return False


def _has_ink(sh, x, y):
    return sh.intersection(box(x - 2, y - 2, x + 2, y + 2)).area > 4


def _bracketize(shape, serif, win, rb):
    if STYLE != 'bracketed' or rb <= 1:
        return serif
    local = U(shape, serif).intersection(win)
    closed = local.buffer(rb, join_style=1, quad_segs=6).buffer(-rb, join_style=1, quad_segs=6)
    return U(serif, closed.intersection(win))


def serifize(ch, sh, p):
    if sh.is_empty or not (ch.isalpha() or ch in DIGIT_BOTTOM):
        return sh
    is_digit = ch.isdigit()
    lower = ch.islower() or ch in 'ıȷĸß'
    stem = p.lw if lower else p.w
    th = max(10.0, (p.lh if lower else p.h) * THICK)
    if STYLE == 'hairline':
        th = max(th, 14.0, stem * 0.16)
    ext = stem * LENGTH
    rb = stem * BRACKET
    limit = stem * 1.75
    beak_t = max(th, stem * 0.45)
    beak_l = (CAP if not lower else XH) * 0.2
    add = []

    def serif_rect(x0, x1, y, end, left=True, right=True):
        a = x0 - (ext if left else 0)
        b = x1 + (ext if right else 0)
        if end == 'bottom':
            r = rect(a, y, b, y + th)
            win = box(a - 1, y, b + 1, y + th + rb * 2.2)
        else:
            r = rect(a, y - th, b, y)
            win = box(a - 1, y - th - rb * 2.2, b + 1, y)
        add.append(_bracketize(sh, r, win, rb))

    levels = [(0, 'bottom'), (DESC, 'bottom')]
    if not is_digit:
        levels += [(CAP, 'top'), (XH, 'top'), (ASC, 'top')]
    for y, end in levels:
        if end == 'bottom' and ch in SKIP_BOTTOM:
            continue
        if end == 'top' and ch in SKIP_TOP:
            continue
        segs = _segments(sh, y, end)
        if end == 'top' and ch in OUTER_TOP_ONLY and len(segs) > 2:
            segs = [segs[0], segs[-1]]
        for x0, x1 in segs:
            w = x1 - x0
            if w <= limit:
                if end == 'top' and lower and _is_vertical(sh, x0, x1, y, end, 60):
                    serif_rect(x0, x1, y, end, left=True, right=False)   # lowercase head serif
                else:
                    serif_rect(x0, x1, y, end)
            elif not lower and not is_digit:
                # wide bar: serif outward where a stem meets the end, beak where the end is free
                dy = th * 2.5 + 6
                yy = y + dy if end == 'bottom' else y - dy
                for side, xe in (('L', x0), ('R', x1)):
                    xin = xe + stem * 0.3 if side == 'L' else xe - stem * 0.3
                    if _has_ink(sh, xin, yy):
                        if side == 'L':
                            serif_rect(x0, x0 + 1, y, end, left=True, right=False)
                        else:
                            serif_rect(x1 - 1, x1, y, end, left=False, right=True)
                    else:
                        if end == 'top':
                            bk = rect(xe - beak_t, y - beak_l, xe, y) if side == 'R' else rect(xe, y - beak_l, xe + beak_t, y)
                        else:
                            bk = rect(xe - beak_t, y, xe, y + beak_l) if side == 'R' else rect(xe, y, xe + beak_t, y + beak_l)
                        add.append(bk)
    return U([sh] + add)


def a_double(p, Wo):
    """Double-storey a for serif faces."""
    lw, lh = p.lw, p.lh
    W = Wo(p) - 20
    # top hook
    rxh = W / 2
    ryh = XH * 0.30
    cyh = XH + p.ov - ryh
    hook = keep(ring(W / 2, cyh, rxh, ryh, lw, lh), W / 2, cyh, 0, 150)
    stem = rect(W - lw, 0, W, cyh + 1)
    # lower bowl
    top_b = XH * 0.58
    ryb = (top_b + p.ov) / 2
    cyb = -p.ov + ryb
    rxb = (W - lw * 0.4) / 2
    bowl_ = ring(rxb, cyb, rxb, ryb, lw * 0.95, lh)
    return U(hook, stem, bowl_)


def apply(raw, p, GL):
    import glyphs as gs
    if A_FORM == 'double':
        raw['a'] = a_double(p, gs.Wo)
        raw['æ'] = U(raw['a'], mv(gs.e_(p), gs.Wo(p) - 20 - p.lw))
        raw['ª'] = mv(sc(a_double(gs.small(p, 0.56), gs.Wo), 0.56), 0, CAP - 0.56 * XH)
    for ch in list(raw.keys()):
        raw[ch] = serifize(ch, raw[ch], p)
    return raw
