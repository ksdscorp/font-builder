"""Build a typeface family from config.json.

usage: python3 build.py --config config.json --out out [--only Regular BlackItalic]
"""
import sys, os, math, unicodedata, argparse
# config must be visible to geom before it is imported
_ap = argparse.ArgumentParser()
_ap.add_argument('--config', default=None)
_ap.add_argument('--out', default='out')
_ap.add_argument('--only', nargs='*', default=None)
ARGS, _ = _ap.parse_known_args()
if ARGS.config:
    os.environ['FONT_CONFIG'] = os.path.abspath(ARGS.config)
from shapely.geometry.polygon import orient
from shapely import affinity
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.agl import UV2AGL
from fontTools.ttLib import TTFont

from geom import *
from glyphs import GL, MARKS, SPACING_MARKS, DIGITS, mark, Wd

GENRE = CFG.get('genre', 'sans')          # sans | serif | script
if GENRE not in ('sans', 'serif', 'script'):
    sys.exit('genre must be one of: sans, serif, script')
if GENRE == 'serif':
    import genre_serif
if GENRE == 'script':
    import genre_script
    GL = {**GL, **genre_script.SGL}
    mark = genre_script.mark

FAMILY = CFG.get('family', 'MyTypeface')
VERSION = CFG.get('version', '1.000')
DESIGNER = CFG.get('designer', '')
VENDOR = (CFG.get('vendor_id', 'NONE') + '    ')[:4]
COPYRIGHT = CFG.get('copyright', '')
WEIGHTS = [(w['name'], w['class'], w['stem']) for w in CFG.get('weights', [
    {'name': 'Regular', 'class': 400, 'stem': 94}, {'name': 'Bold', 'class': 700, 'stem': 157}])]
_IT = CFG.get('italic', {'enabled': True, 'angle': 11})
ITALIC = _IT.get('enabled', True)
ITALIC_ANGLE = float(_IT.get('angle', 11))
SLANT = 0.0
if CFG.get('genre') == 'script':
    ITALIC = False                         # script is already slanted
    SLANT = float(CFG.get('script', {}).get('slant', 10))
FORMATS = [f.lower() for f in CFG.get('formats', ['ttf', 'otf', 'woff2'])]
_ST = CFG.get('style', {})
WIDTH = _ST.get('width', 0.94)
SPACING = _ST.get('spacing', 1.06)
SOFT_L = _ST.get('corner_softness', 0)
SOFT_H = _ST.get('corner_softness_heavy', 2)
KERNING = _ST.get('kerning', True)
_LM = CFG.get('metrics', {})
LINE_ASC = _LM.get('line_ascent', 940)
LINE_DESC = _LM.get('line_descent', -260)

COMMA_BELOW_CEDILLA = set('ĢģĶķĻļŅņŖŗ')  # Latvian: cedilla drawn as comma below
CARON_V = set('ďľĽť')


# ---------------------------------------------------------------- guard ---
# Protected designs (optional): finished fonts whose owner wants them kept
# unique. A new font must not reuse an entry's name or parameter fingerprint.
# Empty by default; add an entry per font to protect it.
PROTECTED = [
    # {'name': 'MyFamily', 'contrast': 0.80, 'contrast_heavy': 0.70, 'round_squareness': 2.4,
    #  'counter_squareness': 2.8, 'width': 0.95, 'xheight': 500, 'italic_angle': 10.0},
]
# minimum difference needed on at least TWO of these to count as a new design
GUARD_TOL = {'contrast': 0.04, 'contrast_heavy': 0.04, 'round_squareness': 0.2, 'counter_squareness': 0.2,
             'width': 0.04, 'xheight': 20, 'italic_angle': 2.0}


def check_guard():
    cur = {'contrast': CONTRAST, 'contrast_heavy': CONTRAST_HEAVY, 'round_squareness': N_OUT,
           'counter_squareness': N_IN, 'width': WIDTH, 'xheight': XH, 'italic_angle': ITALIC_ANGLE}
    for pr in PROTECTED:
        if FAMILY.strip().lower().replace(' ', '') == pr['name'].lower():
            sys.exit('GUARD: "%s" is a protected font name. Choose another family name.' % FAMILY)
        diff = [k for k, tol in GUARD_TOL.items() if abs(cur[k] - pr[k]) >= tol]
        if len(diff) < 2:
            sys.exit('GUARD: parameters are too close to protected font "%s" (meaningful difference only in: %s). '
                     'Change at least two of: %s.' % (pr['name'], ', '.join(diff) or '-', ', '.join(GUARD_TOL)))


def gname(ch):
    cp = ord(ch)
    if ch == ' ':
        return 'space'
    n = UV2AGL.get(cp)
    if n:
        return n
    return 'uni%04X' % cp


def sbv(p, t):
    straight = p.S * (0.42 if GENRE == 'serif' else 1.0)   # serifs already project past the stem
    return SPACING * {'S': straight, 'R': p.S * 0.72, 'D': p.S * 0.2, 'T': p.S * 0.8, 'N': 0}[t]


def band_center(sh, y0, y1):
    b = sh.intersection(rect(-3000, y0, 5000, y1))
    if b.is_empty:
        b = sh
    bb = b.bounds
    return (bb[0] + bb[2]) / 2, bb


def composites():
    """Return dict ch -> (base_ch, [mark codes])."""
    out = {}
    rng = list(range(0xC0, 0x180)) + [0x218, 0x219, 0x21A, 0x21B]
    for cp in rng:
        ch = chr(cp)
        if ch in GL:
            continue
        dec = unicodedata.decomposition(ch)
        if not dec or dec.startswith('<'):
            continue
        parts = dec.split()
        base = chr(int(parts[0], 16))
        marks = parts[1:]
        # recursive decompositions (none expected in this range beyond 1 level)
        if base not in GL:
            d2 = unicodedata.decomposition(base)
            if d2 and not d2.startswith('<'):
                p2 = d2.split()
                base = chr(int(p2[0], 16))
                marks = p2[1:] + marks
        if base not in GL or any(m not in MARKS for m in marks):
            continue
        out[ch] = (base, marks)
    return out


COMPS = composites()


def compose(p, ch, raw):
    base, marks = COMPS[ch]
    if base == 'i' and any(MARKS[m] not in ('ogonek', 'cedilla', 'commabelow') for m in marks):
        base = 'ı'
    if base == 'j':
        base = 'ȷ'
    sh = raw[base]
    is_cap = base.isupper()
    gap = (45 + 0.05 * p.dw) if is_cap else (60 + 0.12 * p.dw)
    top_y = sh.bounds[3] + gap
    if not is_cap and base in 'ıȷ':
        top_y = XH + gap
    zone_top = CAP if is_cap else XH
    parts = [sh]
    for m in marks:
        name = MARKS[m]
        if name == 'caron' and ch in CARON_V:
            mk = mark(p, 'caronv')
            bb = sh.bounds
            if base == 'L':
                x = p.w + 40
                y = CAP
            else:
                stem_right = bb[2] if base in 'dl' else (sh.intersection(rect(-1000, XH + 20, 3000, 2000)).bounds[2])
                x = stem_right + 45
                y = bb[3]
            parts.append(mv(mk, x, y))
            continue
        if name == 'cedilla' and ch in COMMA_BELOW_CEDILLA:
            if base == 'g':
                mk = mark(p, 'commaabove')
                cx, _ = band_center(sh, 0, zone_top)
                parts.append(mv(mk, cx, XH + gap))
                continue
            name = 'commabelow'
        if name in ('cedilla', 'commabelow'):
            cx, _ = band_center(sh, 0, p.lh * 1.5)
            if base in 'tT':
                cx, _ = band_center(sh, 0, 60)
            mk = mark(p, name, is_cap)
            parts.append(mv(mk, cx, 0))
            continue
        if name == 'ogonek':
            cx, bb = band_center(sh, 0, p.lh * 1.2)
            tt = min(p.lh * 0.88 * 0.8, 95)
            if base in 'iIį':
                x = cx + tt * 0.5
            elif base == 'e':
                x = cx + (bb[2] - bb[0]) * 0.12
            else:
                x = bb[2] - tt * 0.15
            parts.append(mv(mark(p, 'ogonek', is_cap), x, 0))
            continue
        # top marks
        cx, _ = band_center(sh, 0, zone_top)
        if base in 'ȷ':
            cx = sh.bounds[2] - p.lw / 2
        mk = mark(p, name, is_cap)
        parts.append(mv(mk, cx, top_y))
        top_y = U(parts).bounds[3] + gap * 0.6
    return U(parts), base


def build_shapes(w):
    p = P(w)
    raw = {}
    for ch, (f, sb) in GL.items():
        raw[ch] = f(p)
    if GENRE == 'serif':
        raw = genre_serif.apply(raw, p, GL)
    for ch, mk in SPACING_MARKS.items():
        m = mark(p, mk)
        if mk in ('cedilla', 'ogonek'):
            raw[ch] = m
        else:
            raw[ch] = mv(m, 0, XH + 60 + 0.12 * p.dw)
    sbmap = {ch: GL[ch][1] for ch in GL}
    for ch in SPACING_MARKS:
        sbmap[ch] = ('T', 'T')
    if WIDTH != 1.0:
        for ch in raw:
            if not raw[ch].is_empty:
                raw[ch] = affinity.scale(raw[ch], xfact=WIDTH, yfact=1, origin=(0, 0))
    basemap = {}
    for ch in COMPS:
        sh, base = compose(p, ch, raw)
        raw[ch] = sh
        basemap[ch] = base
    return p, raw, sbmap, basemap


def soften(sh, r):
    if sh.is_empty or r <= 0:
        return sh
    try:
        s2 = sh.buffer(-r, join_style=1, quad_segs=3).buffer(r, join_style=1, quad_segs=3)
        if s2.is_empty or s2.area < sh.area * 0.9:
            return sh
        return s2
    except Exception:
        return sh


def place(p, raw, sbmap, basemap):
    """Apply spacing. Returns ch -> (shape, advance)."""
    out = {}
    base_off = {}
    for ch in list(GL.keys()) + list(SPACING_MARKS.keys()):
        sh = raw[ch]
        if ch in (' ', ' '):
            out[ch] = (sh, 230 + 0.25 * p.dw)
            continue
        minx, miny, maxx, maxy = sh.bounds
        if GENRE == 'script' and ch.isalpha():
            # space script letters by their body; descender hooks may tuck under neighbours
            core = sh.intersection(rect(-3000, 0, 5000, 3000))
            if not core.is_empty:
                minx, _, maxx, _ = core.bounds
        if ch in DIGITS:
            W = (genre_script.Wd_s(p) if GENRE == 'script' else Wd(p)) * WIDTH
            adv = W + 2 * p.S * 0.72
            dx = (adv - (maxx - minx)) / 2 - minx
        else:
            l, r = (sbv(p, t) for t in sbmap[ch])
            adv = (maxx - minx) + l + r
            dx = l - minx
        out[ch] = (mv(sh, dx), adv)
        base_off[ch] = (dx, adv)
    for ch, base in basemap.items():
        dx, adv = base_off[base]
        sh = mv(raw[ch], dx)
        mx = sh.bounds[2]
        if ch in CARON_V:
            adv = max(adv, mx + sbv(p, 'T') * 0.6)
        out[ch] = (sh, adv)
    return out


def finalize_shape(sh, p, italic):
    sh = soften(sh, SOFT_L + (SOFT_H - SOFT_L) * p.t)
    ang = ITALIC_ANGLE if italic else SLANT
    if ang:
        sh = affinity.skew(sh, xs=ang, origin=(0, XH / 2))
    return sh.simplify(0.4, preserve_topology=True)


def draw(sh, pen, cff):
    for poly in polys(sh):
        poly = orient(poly, sign=1.0 if cff else -1.0)
        for rg in [poly.exterior] + list(poly.interiors):
            pts = [(int(round(x)), int(round(y))) for x, y in rg.coords[:-1]]
            outp = []
            for q in pts:
                if not outp or outp[-1] != q:
                    outp.append(q)
            while len(outp) > 1 and outp[0] == outp[-1]:
                outp.pop()
            if len(outp) < 3:
                continue
            pen.moveTo(outp[0])
            for q in outp[1:]:
                pen.lineTo(q)
            pen.closePath()


def notdef(p):
    t = 50
    return U(rect(50, 0, 450, CAP)).difference(rect(50 + t, t, 450 - t, CAP - t))


# --------------------------------------------------------------- kerning --
KERN = {
    'A': {'T': -55, 'V': -55, 'W': -40, 'Y': -65, 'v': -25, 'w': -20, 'y': -25, 'Q': -15, 'O': -15, 'C': -15,
          'G': -15, 'U': -12, 't': -10, "'": -50, '"': -50, '’': -50, '”': -50},
    'T': {'A': -55, 'a': -70, 'o': -75, 's': -65, 'u': -55, 'r': -55, 'v': -50, 'z': -50, 'J': -60,
          ',': -80, '.': -80, '-': -60, ':': -40, ';': -40},
    'V': {'A': -55, 'a': -50, 'o': -55, 'u': -30, ',': -70, '.': -70, '-': -40, 'O': -15},
    'W': {'A': -40, 'a': -35, 'o': -40, 'u': -20, ',': -55, '.': -55, '-': -30},
    'Y': {'A': -65, 'a': -70, 'o': -75, 'u': -55, 's': -55, ',': -80, '.': -80, '-': -60, 'O': -25},
    'L': {'T': -75, 'V': -65, 'W': -50, 'Y': -75, "'": -90, '"': -90, '’': -90, '”': -90, 'v': -35,
          'O': -15, '-': -40},
    'P': {'A': -50, ',': -100, '.': -100, 'a': -25, 'o': -25, 'J': -50},
    'F': {'A': -40, ',': -85, '.': -85, 'a': -30, 'o': -30, 'J': -45},
    'R': {'T': -15, 'V': -15, 'Y': -25, 'o': -10},
    'K': {'O': -30, 'o': -25, '-': -40, 'v': -25},
    'X': {'O': -25, 'o': -20},
    'O': {'A': -15, 'T': -20, 'V': -20, 'Y': -30, 'X': -25, ',': -30, '.': -30},
    'J': {'A': -15},
    'r': {',': -60, '.': -60, 'a': -10, '-': -20},
    'v': {',': -50, '.': -50, 'a': -10, 'o': -12},
    'k': {'o': -20},
    'f': {',': -40, '.': -40, '’': 30, '”': 30},
    'o': {'v': -12, 'x': -15, 'T': -75, 'V': -55, 'Y': -75, 'W': -40},
    'a': {'T': -65, 'V': -45, 'Y': -70, 'W': -35},
    '‘': {'A': -55}, '“': {'A': -55},
    ',': {'’': -70, '”': -70, 'T': -80, 'V': -70, 'Y': -80, 'W': -50},
    '.': {'’': -70, '”': -70, 'T': -80, 'V': -70, 'Y': -80, 'W': -50},
}
# group expansion: key letter -> member base chars
LEFT_GROUP = {'A': 'AÆ', 'O': 'ODQØ', 'v': 'vwy', 'o': 'obpø', 'a': 'a', 'T': 'TŦ', 'L': 'LŁ'}
RIGHT_GROUP = {'A': 'A', 'O': 'OCGQØŒ', 'o': 'ocdegqøœð', 'a': 'aæ', 'u': 'u', 'r': 'mnpr',
               'v': 'vwy', 's': 's', 'z': 'z', 'J': 'J'}


def kern_fea(names_by_base, scale):
    def members(chars):
        out = []
        for c in chars:
            out.extend(names_by_base.get(c, []))
        return sorted(set(out))

    classes = {}
    rules = []
    for l, d in KERN.items():
        lm = members(LEFT_GROUP.get(l, l))
        if not lm:
            continue
        lc = '@L_%d' % len(classes)
        classes[lc] = lm
        for r, v in d.items():
            rm = members(RIGHT_GROUP.get(r, r))
            if not rm:
                continue
            rc = '@R_%d' % len(classes)
            classes[rc] = rm
            rules.append('    pos %s %s %d;' % (lc, rc, round(v * scale)))
    txt = '\n'.join('%s = [%s];' % (k, ' '.join(v)) for k, v in classes.items())
    txt += '\nfeature kern {\n' + '\n'.join(rules) + '\n} kern;\n'
    return txt


def build_font(wname, wclass, w, italic, outdir):
    p, raw, sbmap, basemap = build_shapes(w)
    placed = place(p, raw, sbmap, basemap)
    chars = sorted(placed.keys(), key=ord)
    order = ['.notdef'] + [gname(c) for c in chars]
    cmap = {ord(c): gname(c) for c in chars}
    shapes = {'.notdef': (notdef(p), 500)}
    for c in chars:
        sh, adv = placed[c]
        shapes[gname(c)] = (finalize_shape(sh, p, italic), int(round(adv)))

    names_by_base = {}
    for c in chars:
        b = basemap.get(c, c)
        names_by_base.setdefault(b, []).append(gname(c))

    style = ('Italic' if wname == 'Regular' else wname + ' Italic') if italic else wname
    ps_style = (wname if wname != 'Regular' or not italic else '') + ('Italic' if italic else '')
    if not ps_style:
        ps_style = 'Regular'
    if wname in ('Regular', 'Bold'):
        fam = FAMILY
        sub = ('Bold ' if wname == 'Bold' else '') + ('Italic' if italic else '')
        sub = sub.strip() or 'Regular'
    else:
        fam = '%s %s' % (FAMILY, wname)
        sub = 'Italic' if italic else 'Regular'
    full = '%s %s' % (FAMILY, style)
    psname = '%s-%s' % (FAMILY, ps_style)
    nameStrings = dict(familyName=fam, styleName=sub, uniqueFontIdentifier='%s;%s' % (VERSION, psname),
                       fullName=full, psName=psname, version='Version ' + VERSION,
                       typographicFamily=FAMILY, typographicSubfamily=style,
                       copyright=COPYRIGHT, designer=DESIGNER)

    ymax = max(s.bounds[3] for s, _ in shapes.values() if not s.is_empty)
    ymin = min(s.bounds[1] for s, _ in shapes.values() if not s.is_empty)

    results = []
    passes = []
    if 'ttf' in FORMATS or 'woff2' in FORMATS:
        passes.append(False)
    if 'otf' in FORMATS:
        passes.append(True)
    for cff in passes:
        fb = FontBuilder(1000, isTTF=not cff)
        fb.setupGlyphOrder(order)
        fb.setupCharacterMap(cmap)
        metrics = {}
        if cff:
            cs = {}
            for n in order:
                sh, adv = shapes[n]
                pen = T2CharStringPen(adv, None)
                draw(sh, pen, True)
                cs[n] = pen.getCharString()
                metrics[n] = (adv, int(round(sh.bounds[0])) if not sh.is_empty else 0)
            fb.setupCFF(psname, {'FullName': full, 'FamilyName': FAMILY, 'Weight': wname,
                                 'ItalicAngle': -ITALIC_ANGLE if italic else 0}, cs, {})
        else:
            gl = {}
            for n in order:
                sh, adv = shapes[n]
                pen = TTGlyphPen(None)
                draw(sh, pen, False)
                gl[n] = pen.glyph()
                metrics[n] = (adv, int(round(sh.bounds[0])) if not sh.is_empty else 0)
            fb.setupGlyf(gl)
        fb.setupHorizontalMetrics(metrics)
        fb.setupHorizontalHeader(ascent=LINE_ASC, descent=LINE_DESC)
        fb.setupNameTable(nameStrings)
        fsSel = 0
        if italic:
            fsSel |= 1
        if wname == 'Bold':
            fsSel |= 1 << 5
        if wname == 'Regular' and not italic:
            fsSel |= 1 << 6
        fsSel |= 1 << 7
        fb.setupOS2(usWeightClass=wclass, fsSelection=fsSel, achVendID=VENDOR,
                    sTypoAscender=LINE_ASC, sTypoDescender=LINE_DESC, sTypoLineGap=0,
                    usWinAscent=int(max(ymax, LINE_ASC)) + 10, usWinDescent=int(max(-ymin, -LINE_DESC)) + 10,
                    sxHeight=XH, sCapHeight=CAP, usDefaultChar=0, usBreakChar=32,
                    ulCodePageRange1=(1 << 0) | (1 << 1), version=4)
        fb.setupPost(italicAngle=-ITALIC_ANGLE if italic else -SLANT, underlinePosition=-130,
                     underlineThickness=int(p.lh * 0.6), isFixedPitch=0)
        fb.font['head'].macStyle = (1 if wname == 'Bold' else 0) | (2 if italic else 0)
        if KERNING:
            addOpenTypeFeaturesFromString(fb.font, kern_fea(names_by_base, (1.0 + 0.2 * p.t) * WIDTH))
        fb.font['OS/2'].recalcUnicodeRanges(fb.font)
        ext = 'otf' if cff else 'ttf'
        sub_dir = os.path.join(outdir, ext.upper())
        os.makedirs(sub_dir, exist_ok=True)
        fn = os.path.join(sub_dir, '%s.%s' % (psname, ext))
        fb.save(fn)
        if cff or 'ttf' in FORMATS:
            results.append(fn)
        if not cff and 'woff2' in FORMATS:
            f = TTFont(fn)
            f.flavor = 'woff2'
            wd = os.path.join(outdir, 'WOFF2')
            os.makedirs(wd, exist_ok=True)
            wf = os.path.join(wd, '%s.woff2' % psname)
            f.save(wf)
            results.append(wf)
        if not cff and 'ttf' not in FORMATS:
            os.remove(fn)
            try:
                os.rmdir(sub_dir)
            except OSError:
                pass
    return results, len(order)


if __name__ == '__main__':
    check_guard()
    outdir = ARGS.out
    sel = ARGS.only
    for wname, wc, w in WEIGHTS:
        for it in ((False, True) if ITALIC else (False,)):
            tag = wname + ('Italic' if it else '')
            if sel and tag not in sel:
                continue
            res, n = build_font(wname, wc, w, it, outdir)
            print(tag, n, 'glyphs', [os.path.basename(r) for r in res], flush=True)
