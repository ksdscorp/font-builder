import sys
from PIL import Image, ImageDraw, ImageFont

lines = [
    "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
    "abcdefghijklmnopqrstuvwxyz",
    "0123456789 !?&@$%#*()[]{}",
    "Sphinx of black quartz, judge my vow",
    "Hamburgefonstiv Typography",
    "ÀÁÂÃÄÅÆÇÈÉÊËÌÍÎÏÐÑÒÓÔÕÖØÙÚÛÜÝÞß",
    "àáâãäåæçèéêëìíîïðñòóôõöøùúûüýþÿ",
    "ĀăĄćČďĐēĚğĢĦıĲķĹľŁńŇŋŐŒřŚşŠţŤŧŮűųŵŷŹżŽ",
    "€£¥¢©®™§¶°±×÷≠≤≥≈∞←↑→↓↗↘‰¼½¾",
    "„Quote“ ‘one’ «guill» ‹s› – — … • · ¿¡",
]


def render(fonts, out, size=64):
    W = 2400
    rows = []
    for fp in fonts:
        f = ImageFont.truetype(fp, size)
        rows.append((fp, f))
    lh = int(size * 1.35)
    H = lh * len(lines) * len(fonts) + 40 * len(fonts)
    img = Image.new('L', (W, H), 255)
    d = ImageDraw.Draw(img)
    y = 10
    for fp, f in rows:
        small = ImageFont.truetype(fp, 20)
        d.text((10, y), fp.split('/')[-1], font=small, fill=120)
        y += 30
        for ln in lines:
            d.text((10, y), ln, font=f, fill=0)
            y += lh
        y += 10
    img.save(out)


if __name__ == '__main__':
    render(sys.argv[2:], sys.argv[1], 60)
