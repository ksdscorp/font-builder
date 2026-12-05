import math, json, os
from shapely.geometry import Polygon, MultiPolygon, box, LineString, GeometryCollection
from shapely.ops import unary_union
from shapely import affinity

# ---- configuration -------------------------------------------------------
# Path comes from env FONT_CONFIG (set by build.py --config); falls back to
# config.json next to this file, then to built-in defaults.
def _load_cfg():
    p = os.environ.get('FONT_CONFIG') or os.path.join(os.path.dirname(__file__), 'config.json')
    if os.path.exists(p):
        with open(p, encoding='utf-8') as f:
            return json.load(f)
    return {}


CFG = _load_cfg()
_M = CFG.get('metrics', {})
_S = CFG.get('style', {})
CAP = _M.get('cap', 700)
XH = _M.get('xheight', 500)
ASC = _M.get('ascender', 750)
DESC = _M.get('descender', -220)
CONTRAST = _S.get('contrast', 0.82)            # horizontal/vertical stroke ratio, light end
CONTRAST_HEAVY = _S.get('contrast_heavy', 0.72)  # same ratio at the heaviest end
N_OUT = _S.get('round_squareness', 2.5)        # 2 = ellipse, higher = squarer rounds
N_IN = _S.get('counter_squareness', 2.9)


class P:
    """Per-weight parameters."""
    def __init__(s, w):
        s.w = w
        s.dw = w - 86
        s.t = s.dw / 118.0
        s.hf = CONTRAST + (CONTRAST_HEAVY - CONTRAST) * s.t
        s.h = w * s.hf
        s.lw = w * 0.94
        s.lh = s.lw * s.hf
        s.ov = 10 + 4 * s.t
        s.S = 50 + 0.18 * w               # straight sidebearing
        s.df = 1.12 - 0.17 * s.t          # dot factor


def U(*a):
    parts = []
    for x in a:
        if x is None:
            continue
        if isinstance(x, (list, tuple)):
            parts.extend([y for y in x if y is not None])
        else:
            parts.append(x)
    parts = [g for g in parts if not g.is_empty]
    if not parts:
        return Polygon()
    return unary_union(parts)


def rect(x0, y0, x1, y1):
    return box(min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1))


def se_pts(cx, cy, rx, ry, n=2.1, N=200):  # n: superellipse exponent
    pts = []
    for i in range(N):
        t = 2 * math.pi * i / N
        c, s = math.cos(t), math.sin(t)
        x = cx + rx * math.copysign(abs(c) ** (2.0 / n), c)
        y = cy + ry * math.copysign(abs(s) ** (2.0 / n), s)
        pts.append((x, y))
    return pts


def se(cx, cy, rx, ry, n=None):
    n = N_OUT if n is None else n
    return Polygon(se_pts(cx, cy, rx, ry, n))


def ring(cx, cy, rx, ry, wx, wy, no=None, ni=None):
    no = N_OUT if no is None else no
    ni = N_IN if ni is None else ni
    o = se(cx, cy, rx, ry, no)
    if rx - wx <= 2 or ry - wy <= 2:
        return o
    return o.difference(se(cx, cy, rx - wx, ry - wy, ni))


def wedge(cx, cy, a0, a1, R=4000):
    """Sector ccw from a0 to a1 (degrees)."""
    while a1 <= a0:
        a1 += 360
    n = max(2, int((a1 - a0) / 4) + 1)
    pts = [(cx, cy)]
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        pts.append((cx + R * math.cos(a), cy + R * math.sin(a)))
    return Polygon(pts)


def keep(sh, cx, cy, a0, a1):
    return sh.intersection(wedge(cx, cy, a0, a1))


def cut(sh, cx, cy, a0, a1):
    return sh.difference(wedge(cx, cy, a0, a1))


def clipy(sh, y0, y1):
    return sh.intersection(box(-3000, y0, 5000, y1))


def clipx(sh, x0, x1):
    return sh.intersection(box(x0, -3000, x1, 3000))


def hwid(dx, dy, d):
    return d / math.cos(math.atan2(abs(dx), abs(dy)))


def dg(xb, yb, xt, yt, d):
    """Diagonal stroke with horizontal cuts; centers at bottom/top."""
    hw = hwid(xt - xb, yt - yb, d)
    return Polygon([(xb - hw / 2, yb), (xb + hw / 2, yb), (xt + hw / 2, yt), (xt - hw / 2, yt)])


def sl(p0, p1, d):
    """Straight stroke with flat (perpendicular) caps."""
    return LineString([p0, p1]).buffer(d / 2.0, cap_style=2, join_style=2)


def path(pts, d, join=2):
    return LineString(pts).buffer(d / 2.0, cap_style=2, join_style=join, mitre_limit=6)


def ept(cx, cy, rx, ry, wx, wy, a):
    """Point on ring centerline at angle a (deg)."""
    r = math.radians(a)
    return (cx + (rx - wx / 2) * math.cos(r), cy + (ry - wy / 2) * math.sin(r))


def dot(cx, cy, d):
    return se(cx, cy, d / 2, d / 2, 3.0)


def flipx(sh, cx):
    return affinity.scale(sh, xfact=-1, yfact=1, origin=(cx, 0))


def flipy(sh, cy):
    return affinity.scale(sh, xfact=1, yfact=-1, origin=(0, cy))


def rot180(sh, cx, cy):
    return affinity.rotate(sh, 180, origin=(cx, cy))


def mv(sh, dx, dy=0):
    return affinity.translate(sh, dx, dy)


def sc(sh, f, origin=(0, 0)):
    return affinity.scale(sh, f, f, origin=origin)


def polys(g):
    if g.is_empty:
        return []
    if isinstance(g, Polygon):
        return [g]
    if isinstance(g, (MultiPolygon, GeometryCollection)):
        out = []
        for x in g.geoms:
            out.extend(polys(x))
        return out
    return []


def solid(g):
    return MultiPolygon(polys(g)) if len(polys(g)) != 1 else polys(g)[0]


def bbox(g):
    return g.bounds  # minx, miny, maxx, maxy
