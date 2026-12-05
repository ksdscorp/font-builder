"""Generate an HTML specimen site (index.html + fonts/*.woff2) from a build.

usage: python3 make_specimen.py --config config.json --out out --site site
"""
import argparse, html, json, os, shutil
from fontTools.ttLib import TTFont

ap = argparse.ArgumentParser()
ap.add_argument('--config', required=True)
ap.add_argument('--out', default='out')
ap.add_argument('--site', default='site')
a = ap.parse_args()

cfg = json.load(open(a.config, encoding='utf-8'))
fam = cfg.get('family', 'MyTypeface')
weights = cfg.get('weights', [])
has_it = cfg.get('italic', {}).get('enabled', True)
sp = cfg.get('specimen', {})
here = os.path.dirname(os.path.abspath(__file__))
tpl = open(os.path.join(here, '..', 'assets', 'specimen.tpl.html'), encoding='utf-8').read()


def psname(wname, italic):
    if italic:
        return '%s-%s' % (fam, 'Italic' if wname == 'Regular' else wname + 'Italic')
    return '%s-%s' % (fam, wname)


os.makedirs(os.path.join(a.site, 'fonts'), exist_ok=True)
faces = []
chars = None
for w in weights:
    for it in ((False, True) if has_it else (False,)):
        ps = psname(w['name'], it)
        dst = os.path.join(a.site, 'fonts', ps + '.woff2')
        src = os.path.join(a.out, 'WOFF2', ps + '.woff2')
        if os.path.exists(src):
            shutil.copy(src, dst)
        else:  # convert from TTF/OTF when WOFF2 was not requested
            for ext in ('TTF', 'OTF'):
                s2 = os.path.join(a.out, ext, '%s.%s' % (ps, ext.lower()))
                if os.path.exists(s2):
                    f = TTFont(s2)
                    f.flavor = 'woff2'
                    f.save(dst)
                    break
        if chars is None and os.path.exists(dst):
            cm = TTFont(dst).getBestCmap()
            chars = ''.join(chr(c) for c in sorted(cm) if c > 32 and c not in (0xA0, 0xAD))
        faces.append('@font-face{font-family:TS;src:url(fonts/%s.woff2) format("woff2");font-weight:%d;font-style:%s}'
                     % (ps, w['class'], 'italic' if it else 'normal'))

n_styles = len(faces)
fmts = ', '.join(f.upper() for f in cfg.get('formats', ['ttf', 'otf', 'woff2']))
rng = '%s → %s%s' % (weights[0]['name'], weights[-1]['name'], ' + Italic' if has_it else '')
e = lambda s: html.escape(str(s))
rep = {
    '__FONTFACES__': '\n'.join(faces),
    '__FAMILY__': e(fam),
    '__INK__': sp.get('ink', '#161616'), '__PAPER__': sp.get('paper', '#f2e6d8'), '__ACCENT__': sp.get('accent', '#ff5a2c'),
    '__GHOST__': e(sp.get('ghost', fam)),
    '__META1__': e(sp.get('meta', 'Original typeface')),
    '__META2__': e('%d weights%s · %d glyphs · %s' % (len(weights), ' × 2 styles' if has_it else '', len(chars or ''), fmts)),
    '__TAGLINE__': e(sp.get('tagline', 'Display Sans')),
    '__RANGE__': e(rng),
    '__SAMPLE__': e(sp.get('sample', 'The quick brown fox jumps over the lazy dog.')),
    '__NSTYLES__': str(n_styles),
    '__FOOTNOTE__': e(('Italics are obliqued at %s°. ' % cfg.get('italic', {}).get('angle', 9) if has_it else '')
                      + 'Font files (%s) are delivered separately as a zip package.' % fmts),
    '__CHARS__': json.dumps(chars or ''),
    '__WLIST__': json.dumps([[w['class'], w['name']] for w in weights]),
    '__HASIT__': 'true' if has_it else 'false',
    '__WATERFALLJS__': e(sp.get('waterfall', 'Hamburgefonstiv 2026')),
}
for k, v in rep.items():
    tpl = tpl.replace(k, v)
open(os.path.join(a.site, 'index.html'), 'w', encoding='utf-8').write(tpl)
print('specimen:', os.path.join(a.site, 'index.html'), n_styles, 'styles')
