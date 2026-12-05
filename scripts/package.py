"""Zip the built font files with a short README.

usage: python3 package.py --config config.json --out out
"""
import argparse, json, os, zipfile

ap = argparse.ArgumentParser()
ap.add_argument('--config', required=True)
ap.add_argument('--out', default='out')
ap.add_argument('--zip', default=None)
a = ap.parse_args()
cfg = json.load(open(a.config, encoding='utf-8'))
fam = cfg.get('family', 'MyTypeface')
zp = a.zip or '%s-fonts.zip' % fam
files = []
for sub in ('TTF', 'OTF', 'WOFF2'):
    d = os.path.join(a.out, sub)
    if os.path.isdir(d):
        files += [os.path.join(sub, f) for f in sorted(os.listdir(d))]
readme = [fam, 'Version %s' % cfg.get('version', '1.000'), '', 'Styles:']
for w in cfg.get('weights', []):
    readme.append('  %s (%d)%s' % (w['name'], w['class'], ' + Italic' if cfg.get('italic', {}).get('enabled', True) else ''))
readme += ['', 'TTF/OTF: install on desktop (double-click > Install).',
           'WOFF2: for websites, via @font-face.', '', cfg.get('copyright', '')]
with zipfile.ZipFile(zp, 'w', zipfile.ZIP_DEFLATED) as z:
    for f in files:
        z.write(os.path.join(a.out, f), os.path.join(fam, f))
    z.writestr(os.path.join(fam, 'README.txt'), '\n'.join(readme) + '\n')
print(zp, len(files), 'files')
