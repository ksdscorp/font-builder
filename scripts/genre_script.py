"""Script genre: broad-nib (chancery italic) calligraphy.

Every letter is a skeleton of centre-line strokes. A rectangular nib held at a
fixed angle is swept along each stroke, so thick/thin contrast appears the way
it does with a real pen. The weight's `stem` is the thickness of a vertical
stroke. Letters are unconnected (each glyph stands alone; exit tails suggest
flow).

config.script:
  nib_angle   pen angle in degrees from horizontal (default 35; 25 = more contrast on
              horizontals, 45 = stronger diagonals)
  hairline    nib thickness as a fraction of nib length (default 0.12)
  slant       letter slant in degrees (default 10)
  width       horizontal proportion multiplier (default 1.0)
Symbols that have no script drawing here fall back to the sans design.
"""
import math
from shapely.geometry import MultiPoint
from geom import *

SC = CFG.get('script', {})
NIB_ANGLE = math.radians(SC.get('nib_angle', 35))
HAIR = SC.get('hairline', 0.12)
WF = SC.get('width', 1.0)

SGL = {}


def S(ch, sb=('R', 'R')):
    def deco(f):
        SGL[ch] = (f, sb)
        return f
    return deco


# ------------------------------------------------------------------ pen ----
class Pen:
    def __init__(self, p):
        self.L = p.w / math.cos(NIB_ANGLE)          # nib length
        self.t = max(8.0, self.L * HAIR)             # nib thickness
        c, s = math.cos(NIB_ANGLE), math.sin(NIB_ANGLE)
        hx, hy = self.L / 2 * c, self.L / 2 * s
        nx, ny = -s * self.t / 2, c * self.t / 2
        self.nib = [(hx + nx, hy + ny), (hx - nx, hy - ny), (-hx - nx, -hy - ny), (-hx + nx, -hy + ny)]
        self.tx = self.L * c / 2                       # half thickness of a vertical stroke
        self.ty = max(self.L * s / 2, self.t / 2)      # half thickness of a horizontal stroke

    def stroke(self, pts):
        if len(pts) == 1:
            pts = [pts[0], (pts[0][0] + 0.01, pts[0][1])]
        hulls = []
        for a, b in zip(pts, pts[1:]):
            q = [(a[0] + dx, a[1] + dy) for dx, dy in self.nib] + [(b[0] + dx, b[1] + dy) for dx, dy in self.nib]
            hulls.append(MultiPoint(q).convex_hull)
        return U(hulls)

    def draw(self, *strokes):
        return U([self.stroke(s) for s in strokes if s])

    def dot(self, cx, cy, f=0.75):
        c, s = math.cos(NIB_ANGLE), math.sin(NIB_ANGLE)
        d = self.L * f / 2
        return self.stroke([(cx + s * d, cy - c * d), (cx - s * d, cy + c * d)])


def arc(cx, cy, rx, ry, a0, a1, step=5):
    n = max(2, int(abs(a1 - a0) / step) + 1)
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def J(*parts):
    out = []
    for p_ in parts:
        out.extend(p_ if isinstance(p_, list) else [p_])
    return out


def ctx(p):
    pen = Pen(p)
    X = XH
    k = dict(pen=pen, X=X, tx=pen.tx, ty=pen.ty, R=0.30 * X * WF, cy=X / 2,
             Ry=X / 2 - pen.ty + p.ov * 0.5, rt=0.20 * X, C=CAP)
    return k


def tail(x, ty, rt, y_from=None):
    """Vertical down to the baseline with an exit flick to the right."""
    pts = [] if y_from is None else [(x, y_from)]
    return J(pts, arc(x + rt, ty + rt, rt, rt, 180, 300))


def hook_left(x, y_bot, ty, r):
    return arc(x - r, y_bot + ty + r, r, r, 0, -165)


# ------------------------------------------------------------- lowercase --
@S('a')
def a_(p):
    k = ctx(p); pen, R, cy, Ry, X, ty, rt = k['pen'], k['R'], k['cy'], k['Ry'], k['X'], k['ty'], k['rt']
    return pen.draw(arc(R, cy, R, Ry, 55, 330), tail(2 * R, ty, rt, X - ty))


@S('b')
def b_(p):
    k = ctx(p); pen, R, cy, Ry, ty = k['pen'], k['R'], k['cy'], k['Ry'], k['ty']
    return pen.draw([(0, ASC - ty), (0, ty + 10)], arc(R, cy, R, Ry, 0, 360))


@S('c', ('R', 'D'))
def c_(p):
    k = ctx(p)
    return k['pen'].draw(arc(k['R'], k['cy'], k['R'], k['Ry'], 50, 318))


@S('d')
def d_(p):
    k = ctx(p); pen, R, cy, Ry, ty, rt = k['pen'], k['R'], k['cy'], k['Ry'], k['ty'], k['rt']
    return pen.draw(arc(R, cy, R, Ry, 55, 330), tail(2 * R, ty, rt, ASC - ty))


@S('e', ('R', 'D'))
def e_(p):
    k = ctx(p); pen, R, cy, Ry, X = k['pen'], k['R'], k['cy'], k['Ry'], k['X']
    s = arc(R, cy, R, Ry, 25, 318)
    return pen.draw(J([(R * 0.2, 0.42 * X)], s))


@S('f', ('N', 'N'))
def f_(p):
    k = ctx(p); pen, X, ty = k['pen'], k['X'], k['ty']
    x0 = 0.28 * X
    rf = 0.22 * X
    top = arc(x0 + rf, ASC - ty - rf, rf, rf, 25, 180)
    return pen.draw(J(top, [(x0, DESC + ty + rf)], hook_left(x0, DESC, ty, rf)),
                    [(x0 - 0.22 * X, X - ty), (x0 + 0.26 * X, X - ty)])


@S('g')
def g_(p):
    k = ctx(p); pen, R, cy, Ry, X, ty = k['pen'], k['R'], k['cy'], k['Ry'], k['X'], k['ty']
    rg = 0.26 * X
    return pen.draw(arc(R, cy, R, Ry, 55, 330), J([(2 * R, X - ty)], hook_left(2 * R, DESC, ty, rg)))


def arch_stroke(x0, R, k, end_tail=True, top=None):
    X, ty, rt = k['X'], k['ty'], k['rt']
    Rny = 0.36 * X
    cyn = X - ty - Rny + 5
    s = J(arc(x0 + R, cyn, R, Rny, 180, 0))
    if end_tail:
        s = J(s, tail(x0 + 2 * R, ty, rt, cyn))
    else:
        s = J(s, [(x0 + 2 * R, ty)])
    return s


@S('h')
def h_(p):
    k = ctx(p); pen, R, ty = k['pen'], k['R'], k['ty']
    return pen.draw([(0, ASC - ty), (0, ty)], arch_stroke(0, R, k))


@S('i')
def i_(p):
    k = ctx(p); pen, X, ty, rt = k['pen'], k['X'], k['ty'], k['rt']
    return U(pen.draw(tail(0, ty, rt, X - ty)), pen.dot(0.03 * X, X + 0.32 * X))


@S('ı')
def dotlessi_(p):
    k = ctx(p)
    return k['pen'].draw(tail(0, k['ty'], k['rt'], k['X'] - k['ty']))


@S('j', ('N', 'R'))
def j_(p):
    k = ctx(p); pen, X, ty = k['pen'], k['X'], k['ty']
    r = 0.24 * X
    return U(pen.draw(J([(0, X - ty)], hook_left(0, DESC, ty, r))), pen.dot(0.03 * X, X + 0.32 * X))


@S('ȷ', ('N', 'R'))
def dotlessj_(p):
    k = ctx(p); X, ty = k['X'], k['ty']
    return k['pen'].draw(J([(0, X - ty)], hook_left(0, DESC, ty, 0.24 * X)))


def k_shape(p, top):
    k = ctx(p); pen, X, ty, rt = k['pen'], k['X'], k['ty'], k['rt']
    arm = [(0, 0.30 * X), (0.30 * X, 0.62 * X), (0.48 * X, X - ty)]
    leg = J([(0.16 * X, 0.46 * X), (0.40 * X, ty + rt)], arc(0.40 * X + rt, ty + rt, rt, rt, 180, 300))
    return pen.draw([(0, top - ty), (0, ty)], arm, leg)


@S('k', ('R', 'D'))
def k_(p):
    return k_shape(p, ASC)


@S('ĸ', ('R', 'D'))
def kgreen_(p):
    return k_shape(p, XH)


@S('l')
def l_(p):
    k = ctx(p)
    return k['pen'].draw(tail(0, k['ty'], k['rt'], ASC - k['ty']))


@S('m')
def m_(p):
    k = ctx(p); pen, X, ty = k['pen'], k['X'], k['ty']
    Rm = 0.22 * X * WF
    return pen.draw([(0, X - ty), (0, ty)], arch_stroke(0, Rm, k, False), arch_stroke(2 * Rm, Rm, k))


@S('n')
def n_(p):
    k = ctx(p); pen, R, X, ty = k['pen'], k['R'], k['X'], k['ty']
    return pen.draw([(0, X - ty), (0, ty)], arch_stroke(0, R, k))


@S('o')
def o_(p):
    k = ctx(p)
    return k['pen'].draw(arc(k['R'], k['cy'], k['R'], k['Ry'], 0, 360))


@S('p')
def p_(p):
    k = ctx(p); pen, R, cy, Ry, X, ty = k['pen'], k['R'], k['cy'], k['Ry'], k['X'], k['ty']
    return pen.draw([(0, X - ty), (0, DESC + ty)], arc(R, cy, R, Ry, 0, 360))


@S('q')
def q_(p):
    k = ctx(p); pen, R, cy, Ry, X, ty = k['pen'], k['R'], k['cy'], k['Ry'], k['X'], k['ty']
    return pen.draw(arc(R, cy, R, Ry, 55, 330), [(2 * R, X - ty), (2 * R, DESC + ty)])


@S('r', ('R', 'D'))
def r_(p):
    k = ctx(p); pen, X, ty = k['pen'], k['X'], k['ty']
    Rr = 0.27 * X * WF
    Rny = 0.36 * X
    cyn = X - ty - Rny + 5
    return pen.draw([(0, X - ty), (0, ty)], arc(Rr, cyn, Rr, Rny, 180, 45))


def s_shape(pen, W2, H, ty):
    ry1 = (H - 2 * ty) / 4
    cyu = H - ty - ry1
    cyl = ty + ry1
    return pen.draw(J(arc(W2, cyu, W2 * 0.92, ry1, 35, 270), arc(W2, cyl, W2, ry1, 90, -150)))


@S('s')
def s_(p):
    k = ctx(p)
    return s_shape(k['pen'], 0.24 * k['X'] * WF, k['X'], k['ty'])


@S('t', ('D', 'R'))
def t_(p):
    k = ctx(p); pen, X, ty, rt = k['pen'], k['X'], k['ty'], k['rt']
    return pen.draw(tail(0, ty, rt, X + 0.3 * X), [(-0.18 * X, X - ty), (0.30 * X, X - ty)])


def u_stroke(R, k, top):
    X, ty = k['X'], k['ty']
    Rby = 0.36 * X
    cyb = ty + Rby - 5
    return J([(0, top - ty), (0, cyb)], arc(R, cyb, R, Rby, 180, 360), [(2 * R, top - ty)])


@S('u')
def u_(p):
    k = ctx(p); pen, R, X, ty, rt = k['pen'], k['R'], k['X'], k['ty'], k['rt']
    return pen.draw(u_stroke(R, k, X), tail(2 * R, ty, rt, X - ty))


@S('v', ('D', 'D'))
def v_(p):
    k = ctx(p); X, ty = k['X'], k['ty']
    return k['pen'].draw([(0, X - ty), (0.30 * X * WF, ty), (0.58 * X * WF, X - ty), (0.50 * X * WF, X - 0.1 * X)])


@S('w', ('D', 'D'))
def w_(p):
    k = ctx(p); X, ty = k['X'], k['ty']
    f = X * WF
    return k['pen'].draw([(0, X - ty), (0.22 * f, ty), (0.44 * f, 0.78 * X), (0.66 * f, ty), (0.90 * f, X - ty),
                          (0.82 * f, X - 0.1 * X)])


@S('x', ('D', 'D'))
def x_(p):
    k = ctx(p); X, ty = k['X'], k['ty']
    f = X * WF
    return k['pen'].draw([(0, X - ty), (0.55 * f, ty)], [(0.55 * f, X - ty), (0, ty)])


@S('y', ('R', 'D'))
def y_(p):
    k = ctx(p); pen, R, X, ty = k['pen'], k['R'], k['X'], k['ty']
    return pen.draw(u_stroke(R, k, X), J([(2 * R, X - ty)], hook_left(2 * R, DESC, ty, 0.26 * X)))


@S('z', ('D', 'D'))
def z_(p):
    k = ctx(p); X, ty = k['X'], k['ty']
    f = X * WF
    return k['pen'].draw([(0, X - ty), (0.52 * f, X - ty), (0, ty), (0.55 * f, ty)])


# ------------------------------------------------------------- capitals ---
def cctx(p):
    k = ctx(p)
    C = CAP
    return k, k['pen'], C, k['ty'], k['tx'], C * WF


@S('A', ('D', 'D'))
def A_(p):
    k, pen, C, ty, tx, f = cctx(p)
    return pen.draw([(0, ty), (0.37 * f, C - ty), (0.74 * f, ty)], [(0.16 * f, 0.34 * C), (0.58 * f, 0.34 * C)])


def lobe_path(x0, y_top, y_bot, Wl):
    ry = (y_top - y_bot) / 2
    r = ry * 1.05
    cx = Wl - r
    return J([(x0, y_top)], arc(cx, y_bot + ry, r, ry, 90, -90), [(x0, y_bot)])


@S('B', ('S', 'R'))
def B_(p):
    k, pen, C, ty, tx, f = cctx(p)
    ym = 0.53 * C
    return pen.draw([(0, C - ty), (0, ty)], lobe_path(0, C - ty, ym, 0.48 * f), lobe_path(0, ym, ty, 0.56 * f))


@S('C', ('R', 'D'))
def C_(p):
    k, pen, C, ty, tx, f = cctx(p)
    Rc = 0.34 * f
    return pen.draw(arc(Rc, C / 2, Rc, C / 2 - ty + p.ov * 0.5, 52, 315))


@S('D', ('S', 'R'))
def D_(p):
    k, pen, C, ty, tx, f = cctx(p)
    return pen.draw([(0, C - ty), (0, ty)], lobe_path(0, C - ty, ty, 0.66 * f))


@S('E', ('S', 'D'))
def E_(p):
    k, pen, C, ty, tx, f = cctx(p)
    return pen.draw([(0.44 * f, C - ty), (0, C - ty), (0, ty), (0.48 * f, ty)], [(0, 0.52 * C), (0.36 * f, 0.52 * C)])


@S('F', ('S', 'D'))
def F_(p):
    k, pen, C, ty, tx, f = cctx(p)
    return pen.draw([(0.44 * f, C - ty), (0, C - ty), (0, ty)], [(0, 0.50 * C), (0.34 * f, 0.50 * C)])


@S('G', ('R', 'S'))
def G_(p):
    k, pen, C, ty, tx, f = cctx(p)
    Rc = 0.35 * f
    a = arc(Rc, C / 2, Rc, C / 2 - ty + p.ov * 0.5, 52, 345)
    return pen.draw(J(a, [(2 * Rc - tx * 0.3, 0.44 * C), (Rc * 1.05, 0.44 * C)]))


@S('H')
def H_(p):
    k, pen, C, ty, tx, f = cctx(p)
    W = 0.60 * f
    return pen.draw([(0, C - ty), (0, ty)], [(W, C - ty), (W, ty)], [(0, 0.52 * C), (W, 0.52 * C)])


@S('I')
def I_(p):
    k, pen, C, ty, tx, f = cctx(p)
    return pen.draw([(0, C - ty), (0, ty)])


@S('J', ('D', 'S'))
def J_(p):
    k, pen, C, ty, tx, f = cctx(p)
    x = 0.36 * f
    r = 0.19 * C
    return pen.draw(J([(x, C - ty)], arc(x - r, ty + r, r, r, 0, -175)))


@S('K', ('S', 'D'))
def K_(p):
    k, pen, C, ty, tx, f = cctx(p)
    return pen.draw([(0, C - ty), (0, ty)], [(0.02 * f, 0.40 * C), (0.56 * f, C - ty)],
                    [(0.18 * f, 0.54 * C), (0.60 * f, ty)])


@S('L', ('S', 'D'))
def L_(p):
    k, pen, C, ty, tx, f = cctx(p)
    return pen.draw([(0, C - ty), (0, ty), (0.46 * f, ty)])


@S('M', ('D', 'D'))
def M_(p):
    k, pen, C, ty, tx, f = cctx(p)
    return pen.draw([(0, ty), (0.08 * f, C - ty), (0.40 * f, ty), (0.72 * f, C - ty), (0.80 * f, ty)])


@S('N')
def N_(p):
    k, pen, C, ty, tx, f = cctx(p)
    W = 0.60 * f
    return pen.draw([(0, ty), (0, C - ty), (W, ty), (W, C - ty)])


@S('O', ('R', 'R'))
def O_(p):
    k, pen, C, ty, tx, f = cctx(p)
    Ro = 0.37 * f
    return pen.draw(arc(Ro, C / 2, Ro, C / 2 - ty + p.ov * 0.5, 0, 360))


@S('P', ('S', 'R'))
def P_(p):
    k, pen, C, ty, tx, f = cctx(p)
    return pen.draw([(0, C - ty), (0, ty)], lobe_path(0, C - ty, 0.44 * C, 0.56 * f))


@S('Q', ('R', 'R'))
def Q_(p):
    k, pen, C, ty, tx, f = cctx(p)
    Ro = 0.37 * f
    return U(O_(p), pen.draw([(0.95 * Ro, 0.18 * C), (1.25 * Ro, 0.02 * C), (2.15 * Ro, -0.12 * C)]))


@S('R', ('S', 'D'))
def R_(p):
    k, pen, C, ty, tx, f = cctx(p)
    return pen.draw([(0, C - ty), (0, ty)], lobe_path(0, C - ty, 0.48 * C, 0.56 * f),
                    [(0.26 * f, 0.48 * C), (0.62 * f, ty)])


@S('S', ('R', 'R'))
def S_(p):
    k, pen, C, ty, tx, f = cctx(p)
    return s_shape(pen, 0.28 * f, C, ty)


@S('T', ('D', 'D'))
def T_(p):
    k, pen, C, ty, tx, f = cctx(p)
    return pen.draw([(0, C - ty), (0.66 * f, C - ty)], [(0.33 * f, C - ty), (0.33 * f, ty)])


@S('U')
def U_(p):
    k, pen, C, ty, tx, f = cctx(p)
    R = 0.30 * f
    Rby = 0.30 * C
    cyb = ty + Rby
    return pen.draw(J([(0, C - ty), (0, cyb)], arc(R, cyb, R, Rby, 180, 360), [(2 * R, C - ty)]))


@S('V', ('D', 'D'))
def V_(p):
    k, pen, C, ty, tx, f = cctx(p)
    return pen.draw([(0, C - ty), (0.36 * f, ty), (0.72 * f, C - ty)])


@S('W', ('D', 'D'))
def W_(p):
    k, pen, C, ty, tx, f = cctx(p)
    return pen.draw([(0, C - ty), (0.25 * f, ty), (0.50 * f, 0.82 * C), (0.75 * f, ty), (1.0 * f, C - ty)])


@S('X', ('D', 'D'))
def X_(p):
    k, pen, C, ty, tx, f = cctx(p)
    return pen.draw([(0, C - ty), (0.64 * f, ty)], [(0.64 * f, C - ty), (0, ty)])


@S('Y', ('D', 'D'))
def Y_(p):
    k, pen, C, ty, tx, f = cctx(p)
    return pen.draw([(0, C - ty), (0.33 * f, 0.48 * C), (0.66 * f, C - ty)], [(0.33 * f, 0.48 * C), (0.33 * f, ty)])


@S('Z', ('D', 'D'))
def Z_(p):
    k, pen, C, ty, tx, f = cctx(p)
    return pen.draw([(0, C - ty), (0.60 * f, C - ty), (0, ty), (0.62 * f, ty)])


# ---------------------------------------------------------------- digits --
def Wd_s(p):
    return 0.56 * CAP * WF


def dg_(f):
    def wrap(p):
        k, pen, C, ty, tx, w = cctx(p)
        return f(p, pen, C, ty, Wd_s(p))
    return wrap


@S('0')
@dg_
def s0(p, pen, C, ty, W):
    return pen.draw(arc(W / 2, C / 2, W / 2 - 10, C / 2 - ty + p.ov * 0.5, 0, 360))


@S('1')
@dg_
def s1(p, pen, C, ty, W):
    return pen.draw([(W * 0.22, C * 0.80), (W * 0.55, C - ty), (W * 0.55, ty)])


@S('2')
@dg_
def s2(p, pen, C, ty, W):
    r = 0.26 * C
    return pen.draw(J(arc(W / 2, C - ty - r, W / 2 - 10, r, 160, -25), [(W * 0.04, ty), (W, ty)]))


@S('3')
@dg_
def s3(p, pen, C, ty, W):
    ym = 0.54 * C
    ryu = (C - ty - ym) / 2
    ryl = (ym - ty) / 2
    return pen.draw(J(arc(W * 0.48, ym + ryu, W * 0.44, ryu, 155, -90)),
                    J(arc(W * 0.50, ty + ryl, W * 0.48, ryl, 90, -155)))


@S('4')
@dg_
def s4(p, pen, C, ty, W):
    return pen.draw([(W * 0.72, ty), (W * 0.72, C - ty), (0, 0.30 * C), (W, 0.30 * C)])


@S('5')
@dg_
def s5(p, pen, C, ty, W):
    ryl = 0.31 * C
    cyl = ty + ryl
    return pen.draw(J([(W * 0.92, C - ty), (W * 0.12, C - ty), (W * 0.08, cyl + ryl * 0.6)],
                      arc(W * 0.48, cyl, W * 0.46, ryl, 140, -150)))


@S('6')
@dg_
def s6(p, pen, C, ty, W):
    ryl = 0.30 * C
    cyl = ty + ryl
    return pen.draw(arc(W / 2, C / 2, W / 2 - 10, C / 2 - ty, 65, 200), arc(W / 2, cyl, W / 2 - 10, ryl, 0, 360))


@S('7')
@dg_
def s7(p, pen, C, ty, W):
    return pen.draw([(0, C - ty), (W, C - ty), (W * 0.30, ty)])


@S('8')
@dg_
def s8(p, pen, C, ty, W):
    ym = 0.55 * C
    ryu = (C - ty - ym) / 2
    ryl = (ym - ty) / 2
    return pen.draw(arc(W / 2, ym + ryu, W * 0.42, ryu, 0, 360), arc(W / 2, ty + ryl, W / 2 - 8, ryl, 0, 360))


@S('9')
@dg_
def s9(p, pen, C, ty, W):
    return rot180(_six(p, pen, C, ty, W), W / 2, C / 2)


def _six(p, pen, C, ty, W):
    ryl = 0.30 * C
    cyl = ty + ryl
    return pen.draw(arc(W / 2, C / 2, W / 2 - 10, C / 2 - ty, 65, 200), arc(W / 2, cyl, W / 2 - 10, ryl, 0, 360))


# ------------------------------------------------------------ punctuation --
def _pen(p):
    return Pen(p)


def comma_s(pen, x, y):
    return U(pen.dot(x, y), pen.stroke([(x + pen.L * 0.1, y), (x - pen.L * 0.35, y - pen.L * 1.1)]))


@S('.', ('T', 'T'))
def period_(p):
    pen = _pen(p)
    return pen.dot(0, pen.L * 0.4)


@S(',', ('T', 'T'))
def comma_(p):
    pen = _pen(p)
    return comma_s(pen, 0, pen.L * 0.4)


@S(':', ('T', 'T'))
def colon_(p):
    pen = _pen(p)
    return U(pen.dot(0, pen.L * 0.4), pen.dot(0, XH - pen.L * 0.4))


@S(';', ('T', 'T'))
def semicolon_(p):
    pen = _pen(p)
    return U(comma_s(pen, 0, pen.L * 0.4), pen.dot(0, XH - pen.L * 0.4))


@S('!', ('T', 'T'))
def exclam_(p):
    pen = _pen(p)
    return U(pen.stroke([(0.04 * CAP, CAP - pen.ty), (0, 0.32 * CAP)]), pen.dot(0, pen.L * 0.4))


@S('?', ('R', 'R'))
def question_(p):
    pen = _pen(p)
    r = 0.22 * CAP
    return U(pen.stroke(J(arc(r, CAP - pen.ty - r, r, r, 160, -80), [(r * 0.9, 0.32 * CAP)])), pen.dot(r * 0.9, pen.L * 0.4))


@S('-', ('T', 'T'))
def hyphen_(p):
    return _pen(p).stroke([(0, 0.45 * XH), (0.34 * XH, 0.50 * XH)])


@S('–', ('T', 'T'))
def endash_(p):
    return _pen(p).stroke([(0, 0.46 * XH), (440, 0.46 * XH)])


@S('—', ('T', 'T'))
def emdash_(p):
    return _pen(p).stroke([(0, 0.46 * XH), (880, 0.46 * XH)])


@S('(', ('T', 'T'))
def parenleft_(p):
    return _pen(p).stroke(arc(0.45 * CAP, 0.36 * CAP, 0.42 * CAP, 0.62 * CAP, 118, 242))


@S(')', ('T', 'T'))
def parenright_(p):
    return flipx(parenleft_(p), 0)


@S('/', ('D', 'D'))
def slash_(p):
    return _pen(p).stroke([(0, -0.1 * CAP), (0.45 * CAP, CAP + 0.05 * CAP)])


def q_s(p, turned=False):
    pen = _pen(p)
    c = comma_s(pen, 0, 0)
    if turned:
        c = rot180(c, 0, 0)
    b = c.bounds
    return mv(c, -b[0], CAP - b[3])


@S('’', ('T', 'T'))
def quoteright_(p):
    return q_s(p)


@S('‘', ('T', 'T'))
def quoteleft_(p):
    return q_s(p, True)


@S('”', ('T', 'T'))
def quotedblright_(p):
    q = q_s(p)
    return U(q, mv(q, q.bounds[2] - q.bounds[0] + 30))


@S('“', ('T', 'T'))
def quotedblleft_(p):
    q = q_s(p, True)
    return U(q, mv(q, q.bounds[2] - q.bounds[0] + 30))


@S("'", ('T', 'T'))
def quotesingle_(p):
    return _pen(p).stroke([(0.04 * CAP, CAP - 10), (0, CAP * 0.66)])


@S('"', ('T', 'T'))
def quotedbl_(p):
    a = quotesingle_(p)
    return U(a, mv(a, _pen(p).L * 0.9 + 30))


@S('&', ('R', 'D'))
def ampersand_(p):
    pen = _pen(p)
    C = CAP
    # loop at top, diagonal leg, bowl at bottom with rising tail
    up = arc(0.24 * C, 0.78 * C, 0.15 * C, 0.19 * C, -60, 250)
    return pen.draw(J(up, [(0.56 * C, ty0(pen))]),
                    J(arc(0.27 * C, 0.27 * C, 0.25 * C, 0.27 * C - pen.ty, 115, 345), [(0.62 * C, 0.42 * C)]))


def ty0(pen):
    return pen.ty


# ---------------------------------------------------- derived letters ----
@S('Ø', ('R', 'R'))
def Oslash_(p):
    f = CAP * WF
    return U(O_(p), _pen(p).stroke([(0.02 * f, -0.04 * CAP), (0.72 * f, 1.04 * CAP)]))


@S('ø', ('R', 'R'))
def oslash_(p):
    k = ctx(p)
    return U(o_(p), k['pen'].stroke([(-0.02 * XH, -0.05 * XH), (2 * k['R'] + 0.04 * XH, 1.05 * XH)]))


@S('Æ', ('D', 'D'))
def AE_(p):
    k, pen, C, ty, tx, f = cctx(p)
    return pen.draw([(0, ty), (0.42 * f, C - ty), (0.86 * f, C - ty)], [(0.42 * f, C - ty), (0.42 * f, ty), (0.90 * f, ty)],
                    [(0.18 * f, 0.34 * C), (0.42 * f, 0.34 * C)], [(0.42 * f, 0.52 * C), (0.78 * f, 0.52 * C)])


@S('Œ', ('R', 'D'))
def OE_(p):
    k, pen, C, ty, tx, f = cctx(p)
    r = 0.34 * f
    return pen.draw(J([(2 * r, C - ty)], arc(2 * r, C / 2, 2 * r * 0.95, C / 2 - ty, 90, 270), [(2 * r, ty)]),
                    [(2 * r + 0.4 * f, C - ty), (2 * r, C - ty), (2 * r, ty), (2 * r + 0.44 * f, ty)],
                    [(2 * r, 0.52 * C), (2 * r + 0.34 * f, 0.52 * C)])


@S('æ', ('R', 'D'))
def ae_(p):
    k = ctx(p)
    return U(a_(p), mv(e_(p), 2 * k['R'] - 0.05 * XH))


@S('œ', ('R', 'D'))
def oe_(p):
    k = ctx(p)
    return U(o_(p), mv(e_(p), 2 * k['R'] - 0.02 * XH))


@S('ß', ('S', 'R'))
def germandbls_(p):
    k = ctx(p); pen, X, ty = k['pen'], k['X'], k['ty']
    r = 0.24 * X
    top = arc(r, ASC - ty - r, r, r, 180, -60)
    return pen.draw(J([(0, ty)], [(0, ASC - ty - r)], top, [(0.18 * X, 0.62 * X)],
                      arc(0.22 * X, 0.31 * X, 0.26 * X, 0.31 * X - ty, 100, -150)))


@S('Ł', ('S', 'D'))
def Lslash_(p):
    return U(L_(p), _pen(p).stroke([(-0.08 * CAP, 0.36 * CAP), (0.2 * CAP, 0.58 * CAP)]))


@S('ł', ('D', 'R'))
def lslash_(p):
    return U(l_(p), _pen(p).stroke([(-0.12 * XH, 0.62 * XH), (0.16 * XH, 0.86 * XH)]))


@S('Ð', ('D', 'R'))
def Eth_(p):
    return U(D_(p), _pen(p).stroke([(-0.1 * CAP, 0.5 * CAP), (0.2 * CAP, 0.5 * CAP)]))


@S('Đ', ('D', 'R'))
def Dcroat_(p):
    return Eth_(p)


@S('đ', ('R', 'D'))
def dcroat_(p):
    k = ctx(p)
    x = 2 * k['R']
    return U(d_(p), k['pen'].stroke([(x - 0.18 * XH, ASC - 0.25 * XH), (x + 0.16 * XH, ASC - 0.25 * XH)]))


@S('ð', ('R', 'R'))
def eth_(p):
    k = ctx(p); pen, R, cy, Ry = k['pen'], k['R'], k['cy'], k['Ry']
    return pen.draw(arc(R, cy, R, Ry, 0, 360), J(arc(R * 0.3, cy, R * 1.75, ASC - cy - k['ty'], -5, 75)),
                    [(R * 0.7, ASC - 0.12 * XH), (R * 1.7, ASC - 0.30 * XH)])


@S('Þ', ('S', 'R'))
def Thorn_(p):
    k, pen, C, ty, tx, f = cctx(p)
    return pen.draw([(0, C - ty), (0, ty)], lobe_path(0, 0.80 * C, 0.24 * C, 0.56 * f))


@S('þ', ('S', 'R'))
def thorn_(p):
    k = ctx(p); pen, R, cy, Ry, ty = k['pen'], k['R'], k['cy'], k['Ry'], k['ty']
    return pen.draw([(0, ASC - ty), (0, DESC + ty)], arc(R, cy, R, Ry, 0, 360))


@S('ħ', ('D', 'R'))
def hbar_(p):
    return U(h_(p), _pen(p).stroke([(-0.14 * XH, ASC - 0.3 * XH), (0.22 * XH, ASC - 0.3 * XH)]))


@S('Ħ', ('D', 'D'))
def Hbar_(p):
    f = CAP * WF
    return U(H_(p), _pen(p).stroke([(-0.08 * f, 0.76 * CAP), (0.68 * f, 0.76 * CAP)]))


@S('Ŧ', ('D', 'D'))
def Tbar_(p):
    f = CAP * WF
    return U(T_(p), _pen(p).stroke([(0.18 * f, 0.45 * CAP), (0.48 * f, 0.45 * CAP)]))


@S('ŧ', ('D', 'R'))
def tbar_(p):
    return U(t_(p), _pen(p).stroke([(-0.12 * XH, 0.5 * XH), (0.2 * XH, 0.5 * XH)]))


@S('ŋ')
def eng_(p):
    k = ctx(p); pen, R, X, ty = k['pen'], k['R'], k['X'], k['ty']
    Rny = 0.36 * X
    cyn = X - ty - Rny + 5
    return pen.draw([(0, X - ty), (0, ty)], J(arc(R, cyn, R, Rny, 180, 0), hook_left(2 * R, DESC, ty, 0.24 * X)))


@S('Ŋ')
def Eng_(p):
    k, pen, C, ty, tx, f = cctx(p)
    W = 0.60 * f
    return pen.draw([(0, ty), (0, C - ty), (W, ty * 3)], J([(W, C - ty)], hook_left(W, -0.18 * C, ty, 0.18 * C)))


@S('Ŀ', ('S', 'D'))
def Ldot_(p):
    pen = _pen(p)
    return U(L_(p), pen.dot(0.28 * CAP, 0.45 * CAP))


@S('ŀ', ('S', 'T'))
def ldot_(p):
    pen = _pen(p)
    return U(l_(p), pen.dot(0.36 * XH, 0.6 * XH))


@S('Ĳ', ('S', 'S'))
def IJ_(p):
    return U(I_(p), mv(J_(p), 0.15 * CAP))


@S('ĳ', ('S', 'R'))
def ij_(p):
    return U(i_(p), mv(j_(p), 0.38 * XH))


@S('ſ', ('N', 'N'))
def longs_(p):
    k = ctx(p); pen, X, ty = k['pen'], k['X'], k['ty']
    x0 = 0.28 * X
    rf = 0.22 * X
    return pen.draw(J(arc(x0 + rf, ASC - ty - rf, rf, rf, 25, 180), [(x0, DESC + ty + rf)], hook_left(x0, DESC, ty, rf)))


@S('ŉ', ('T', 'R'))
def napos_(p):
    q = quoteright_(p)
    return U(q, mv(n_(p), q.bounds[2] + 40))


@S('µ', ('S', 'R'))
def mu_(p):
    k = ctx(p)
    return U(u_(p), k['pen'].stroke([(0, XH - k['ty']), (0, DESC + k['ty'])]))


# --------------------------------------------------------------- marks ----
def mark(p, name, cap=False):
    pen = _pen(p)
    X = XH
    f = 0.8 if cap else 1.0
    h = 0.24 * X * f
    if name == 'acute':
        return pen.stroke([(-0.05 * X, 0), (0.09 * X, h)])
    if name == 'grave':
        return pen.stroke([(0.05 * X, 0), (-0.09 * X, h)])
    if name == 'circumflex':
        return pen.stroke([(-0.14 * X, 0), (0, h), (0.14 * X, 0)])
    if name == 'caron':
        return pen.stroke([(-0.14 * X, h), (0, 0), (0.14 * X, h)])
    if name == 'macron':
        return pen.stroke([(-0.15 * X, h * 0.4), (0.15 * X, h * 0.4)])
    if name == 'breve':
        return pen.stroke(arc(0, h, 0.14 * X, h * 0.9, 195, 345))
    if name == 'dot':
        return pen.dot(0, pen.L * 0.35)
    if name == 'dieresis':
        g = 0.1 * X + pen.L * 0.2
        return U(pen.dot(-g, pen.L * 0.35), pen.dot(g, pen.L * 0.35))
    if name == 'ring':
        r = 0.1 * X
        return pen.stroke(arc(0, r + pen.ty, r, r, 0, 360))
    if name == 'tilde':
        pts = [(-0.16 * X + 0.32 * X * i / 20, h * 0.5 + h * 0.35 * math.sin(math.pi * (3 * i / 20 - 0.5))) for i in range(21)]
        return pen.stroke(pts)
    if name == 'hungarumlaut':
        a = mark(p, 'acute', cap)
        return U(mv(a, -0.08 * X), mv(a, 0.08 * X))
    if name == 'cedilla':
        return pen.stroke(J([(0, 10), (0, -0.12 * X)], arc(-0.02 * X, -0.22 * X, 0.10 * X, 0.10 * X, 80, -200)))
    if name == 'ogonek':
        return pen.stroke(arc(0, -0.16 * X, 0.11 * X, 0.17 * X, 90, 300))
    if name == 'commabelow':
        c = comma_s(pen, 0, 0)
        b = c.bounds
        return mv(c, -(b[0] + b[2]) / 2, -60 - b[3])
    if name == 'commaabove':
        c = rot180(comma_s(pen, 0, 0), 0, 0)
        b = c.bounds
        return mv(c, -(b[0] + b[2]) / 2, -b[1])
    if name == 'caronv':
        c = comma_s(pen, 0, 0)
        b = c.bounds
        return mv(c, -b[0], -b[3])
    raise KeyError(name)
