"""Glyph definitions (geometric display sans).
Each function takes P (weight params) and returns a shapely geometry in
font units (baseline y=0). Spacing is applied later from the sb types:
S = straight side, R = round side, D = diagonal/open side, T = punctuation, N = none.
"""
import math
from geom import *

GL = {}


def G(ch, sb=('S', 'S')):
    def deco(f):
        GL[ch] = (f, sb)
        return f
    return deco


def small(p, scale, factor=0.85, cap=250):
    return P(min(p.w * factor / scale, cap))


# ---------------------------------------------------------------- caps ----
def A_shape(W, H, d1, d2, barh=None, bary=0.2):
    xa = W / 2
    hw1 = d1
    for _ in range(6):
        xl = hw1 / 2
        hw1 = hwid(xa - xl, H, d1)
    hw2 = d2
    for _ in range(6):
        xr = W - hw2 / 2
        hw2 = hwid(xr - xa, H, d2)
    sh = U(dg(xl, 0, xa, H, d1), dg(xr, 0, xa, H, d2))
    if barh:
        yb = H * bary
        sh = U(sh, rect(0, yb, W, yb + barh).intersection(sh.convex_hull))
    return sh


def W_shape(W, H, d):
    d2 = d * 0.86
    xm = W / 2
    b1 = W * 0.27
    hw = d
    for _ in range(6):
        x0 = hw / 2
        hw = hwid(b1 - x0, H, d)
    return U(dg(b1, 0, x0, H, d), dg(b1, 0, xm, H, d2),
             dg(W - b1, 0, xm, H, d2), dg(W - b1, 0, W - x0, H, d))


def X_shape(W, H, d):
    hw = d
    for _ in range(6):
        hw = hwid(W - hw, H, d)
    hw2 = hwid(W - hw, H, d * 0.9)
    return U(dg(hw / 2, 0, W - hw / 2, H, d), dg(W - hw2 / 2, 0, hw2 / 2, H, d * 0.9))


def Y_shape(W, H, yj, stem, d):
    xm = W / 2
    yb = yj - stem * 0.6
    hw = d
    for _ in range(6):
        hw = hwid(xm - hw / 2, H - yb, d)
    arms = U(dg(xm, yb, hw / 2, H, d), dg(xm, yb, W - hw / 2, H, d))
    arms = arms.intersection(U(rect(-200, yj, W + 200, H),
                               rect(xm - stem / 2, yb - 10, xm + stem / 2, H)))
    return U(arms, rect(xm - stem / 2, 0, xm + stem / 2, yj + 1))


def K_shape(W, H, top, w, d, yj):
    e = w * 0.5
    ax, ay = W - w, H - yj
    L = math.hypot(ax, ay)
    arm = Polygon([(w - e, yj - e * ay / ax), (W, H), (W - d * L / ay, H),
                   (w - e, yj + d * L / ax - e * ay / ax)])
    bx, by = W - w, yj
    L2 = math.hypot(bx, by)
    leg = Polygon([(w - e, yj + e * by / bx), (W, 0), (W - d * L2 / by, 0),
                   (w - e, yj - d * L2 / bx + e * by / bx)])
    return clipy(U(rect(0, 0, w, top), arm, leg), 0, max(top, H))


def Z_shape(W, H, h, d):
    hw = d
    for _ in range(6):
        hw = hwid(W - hw, H - h, d)
    diag = dg(hw / 2, h * 0.5, W - hw / 2, H - h * 0.5, d)
    return U(rect(0, 0, W, h), rect(0, H - h, W, H), clipy(diag, 0, H))


def S_shape(W, H, sw, sh, ov, split=0.52, topw=0.94, a_up=30, a_lo=210):
    ym = -ov + (H + 2 * ov) * split
    ryu = (H + ov - (ym - sh / 2)) / 2
    cyu = (H + ov + ym - sh / 2) / 2
    ryl = (ym + sh / 2 + ov) / 2
    cyl = -ov + ryl
    cx = W / 2
    up = cut(ring(cx, cyu, W * topw / 2, ryu, sw, sh), cx, cyu, -90, a_up)
    lo = cut(ring(cx, cyl, W / 2, ryl, sw, sh), cx, cyl, 90, a_lo)
    return U(up, lo)


def U_shape(W, top, w, h, ov):
    rx = W / 2
    ry = min(rx * 0.98, top * 0.55)
    cy = ry - ov
    r = ring(W / 2, cy, rx, ry, w, h).intersection(rect(-10, -100, W + 10, cy))
    return U(r, rect(0, cy - 1, w, top), rect(W - w, cy - 1, W, top))


def lobe(p, Wr, yb, yt, x0=0, w=None, h=None):
    w = w or p.w
    h = h or p.h
    ry = (yt - yb) / 2
    cy = (yt + yb) / 2
    rx = min(ry * 1.02, Wr - x0 - w * 0.55)
    cx = Wr - rx
    r = ring(cx, cy, rx, ry, w, h).intersection(rect(cx, yb - 10, Wr + 10, yt + 10))
    return U(r, rect(x0, yt - h, cx + 0.5, yt), rect(x0, yb, cx + 0.5, yb + h)), cx


def round_cap(p, W, H=CAP):
    return ring(W / 2, H / 2, W / 2, H / 2 + p.ov, p.w, p.h)


@G('A', ('D', 'D'))
def A_(p):
    return A_shape(700 + 0.6 * p.dw, CAP, p.w * 0.9, p.w, p.h * 0.9)


@G('B', ('S', 'R'))
def B_(p):
    w, h = p.w, p.h
    W = 610 + 0.6 * p.dw
    ym = CAP * 0.54
    up, _ = lobe(p, W - 35, ym - h / 2, CAP)
    lo, _ = lobe(p, W, 0, ym + h / 2)
    return U(rect(0, 0, w, CAP), up, lo)


@G('C', ('R', 'D'))
def C_(p):
    W = 660 + 0.6 * p.dw
    return cut(round_cap(p, W), W / 2, CAP / 2, -42, 42)


@G('D', ('S', 'R'))
def D_(p):
    W = 670 + 0.6 * p.dw
    lo_, _ = lobe(p, W, 0, CAP)
    return U(rect(0, 0, p.w, CAP), lo_)


@G('E', ('S', 'D'))
def E_(p):
    w, h = p.w, p.h
    W = w + 320 + 0.15 * p.dw
    yc = CAP * 0.5
    return U(rect(0, 0, w, CAP), rect(0, CAP - h, W, CAP),
             rect(0, yc - h / 2, W - 30, yc + h / 2), rect(0, 0, W, h))


@G('F', ('S', 'D'))
def F_(p):
    w, h = p.w, p.h
    W = w + 310 + 0.15 * p.dw
    yc = CAP * 0.47
    return U(rect(0, 0, w, CAP), rect(0, CAP - h, W, CAP), rect(0, yc - h / 2, W - 35, yc + h / 2))


@G('G', ('R', 'S'))
def G_(p):
    w, h = p.w, p.h
    W = 700 + 0.6 * p.dw
    cx, cy = W / 2, CAP / 2
    ybt = cy + h * 0.15
    r = round_cap(p, W).difference(wedge(cx, ybt, 0, 50))
    return U(r, rect(cx + W * 0.05, ybt - h, W, ybt))


@G('H')
def H_(p):
    w, h = p.w, p.h
    W = 2 * w + 390 - 0.4 * p.dw
    yc = CAP * 0.5
    return U(rect(0, 0, w, CAP), rect(W - w, 0, W, CAP), rect(0, yc - h / 2, W, yc + h / 2))


@G('I')
def I_(p):
    return rect(0, 0, p.w, CAP)


@G('J', ('D', 'S'))
def J_(p):
    w, h = p.w, p.h
    W = 470 + 0.45 * p.dw
    rx = W / 2
    ry = min(rx * 0.95, 0.42 * CAP)
    cy = ry - p.ov
    r = keep(ring(W / 2, cy, rx, ry, w, h), W / 2, cy, 198, 360)
    return U(r, rect(W - w, cy - 1, W, CAP))


@G('K', ('S', 'D'))
def K_(p):
    return K_shape(630 + 0.55 * p.dw, CAP, CAP, p.w, p.w * 0.95, CAP * 0.40)


@G('L', ('S', 'D'))
def L_(p):
    W = p.w + 300 + 0.15 * p.dw
    return U(rect(0, 0, p.w, CAP), rect(0, 0, W, p.h))


@G('M')
def M_(p):
    w = p.w
    W = 2 * w + 520 - 0.25 * p.dw
    d = w * 0.85
    hw = d
    for _ in range(6):
        xt = hw / 2
        hw = hwid(W / 2 - xt, CAP, d)
    return U(rect(0, 0, w, CAP), rect(W - w, 0, W, CAP),
             dg(W / 2, 0, xt, CAP, d), dg(W / 2, 0, W - xt, CAP, d))


@G('N')
def N_(p):
    w = p.w
    W = 2 * w + 400 - 0.4 * p.dw
    ws = w * 0.9
    d = w
    hw = d
    for _ in range(6):
        xt = hw / 2
        hw = hwid(W - hw / 2 - xt, CAP, d)
    return U(rect(0, 0, ws, CAP), rect(W - ws, 0, W, CAP), dg(W - hw / 2, 0, xt, CAP, d))


@G('O', ('R', 'R'))
def O_(p):
    return round_cap(p, 720 + 0.6 * p.dw)


@G('P', ('S', 'R'))
def P_(p):
    W = 590 + 0.6 * p.dw
    lb, _ = lobe(p, W, CAP * 0.33, CAP)
    return U(rect(0, 0, p.w, CAP), lb)


@G('Q', ('R', 'R'))
def Q_(p):
    W = 720 + 0.6 * p.dw
    tail = sl((W * 0.6, CAP * 0.22), (W * 0.98, -120), p.h * 0.95)
    return U(round_cap(p, W), clipy(tail, -120, CAP))


@G('R', ('S', 'D'))
def R_(p):
    w, h = p.w, p.h
    W = 630 + 0.6 * p.dw
    yl = CAP * 0.36
    lb, cx = lobe(p, W - 30, yl, CAP)
    d = w * 0.95
    xt = cx * 0.92
    hw = d
    for _ in range(6):
        hw = hwid(W - hw / 2 - xt, yl + h, d)
    return U(rect(0, 0, w, CAP), lb, dg(W - hw / 2, 0, xt, yl + h, d))


@G('S', ('R', 'R'))
def S_(p):
    return S_shape(570 + 0.55 * p.dw, CAP, p.w, p.h * 0.92, p.ov)


@G('T', ('D', 'D'))
def T_(p):
    W = 580 + 0.5 * p.dw
    return U(rect(0, CAP - p.h, W, CAP), rect(W / 2 - p.w / 2, 0, W / 2 + p.w / 2, CAP))


@G('U')
def U_(p):
    return U_shape(2 * p.w + 410 - 0.4 * p.dw, CAP, p.w, p.h, p.ov)


@G('V', ('D', 'D'))
def V_(p):
    return flipy(A_shape(690 + 0.55 * p.dw, CAP, p.w * 0.9, p.w), CAP / 2)


@G('W', ('D', 'D'))
def W_(p):
    return W_shape(980 + 0.8 * p.dw, CAP, p.w)


@G('X', ('D', 'D'))
def X_(p):
    return X_shape(660 + 0.55 * p.dw, CAP, p.w)


@G('Y', ('D', 'D'))
def Y_(p):
    return Y_shape(660 + 0.55 * p.dw, CAP, CAP * 0.40, p.w, p.w * 0.95)


@G('Z', ('R', 'R'))
def Z_(p):
    return Z_shape(590 + 0.5 * p.dw, CAP, p.h, p.w * 0.95)


# ------------------------------------------------------------ lowercase --
def Wo(p):
    return 545 + 0.55 * p.dw


def Wn(p):
    return 2 * p.lw + 290 - 0.3 * p.dw


def bowl(p, W, H=XH):
    return ring(W / 2, H / 2, W / 2, H / 2 + p.ov, p.lw, p.lh)


def arch(p, W, top=XH):
    rx = W / 2
    ry = rx * 0.96
    cy = top + p.ov * 0.6 - ry
    return ring(W / 2, cy, rx, ry, p.lw, p.lh).intersection(rect(-10, cy, W + 10, top + 100)), cy


def idot(p, cx):
    d = p.lw * p.df
    return dot(cx, ASC - d / 2, d)


def jhook(p, W):
    lw, lh = p.lw, p.lh
    rx = W / 2
    ry = 150 + 0.25 * p.dw
    cyh = DESC - p.ov + ry
    hook = keep(ring(W - rx, cyh, rx, ry, lw, lh), W - rx, cyh, 205, 360)
    return U(hook, rect(W - lw, cyh - 1, W, XH))


def Wj(p):
    return p.lw + 175 + 0.3 * p.dw


@G('a', ('R', 'S'))
def a_(p):
    W = Wo(p) - 5
    return U(bowl(p, W), rect(W - p.lw, 0, W, XH))


@G('b', ('S', 'R'))
def b_(p):
    W = Wo(p) - 5
    return U(bowl(p, W), rect(0, 0, p.lw, ASC))


@G('c', ('R', 'D'))
def c_(p):
    W = Wo(p) - 15
    return cut(bowl(p, W), W / 2, XH / 2, -44, 44)


@G('d', ('R', 'S'))
def d_(p):
    W = Wo(p) - 5
    return U(bowl(p, W), rect(W - p.lw, 0, W, ASC))


@G('e', ('R', 'R'))
def e_(p):
    W = Wo(p)
    cx, cy = W / 2, XH / 2
    eb = p.lh * 0.82
    yb = cy - eb * 0.30
    r = bowl(p, W).difference(wedge(cx, yb, -40, 0))
    return U(r, rect(p.lw * 0.5, yb, W - p.lw * 0.5, yb + eb))


@G('f', ('D', 'D'))
def f_(p):
    lw, lh = p.lw, p.lh
    xs = 70 + 0.2 * p.dw
    rx = 140 + 0.45 * p.dw
    ry = rx * 0.95
    cx = xs + rx
    cy = ASC + p.ov * 0.5 - ry
    hook = keep(ring(cx, cy, rx, ry, lw, lh), cx, cy, 40, 180)
    W = xs + lw + 125 + 0.3 * p.dw
    return U(rect(xs, 0, xs + lw, cy + 1), hook, rect(0, XH - lh, W, XH))


@G('g', ('R', 'S'))
def g_(p):
    W = Wo(p) - 5
    return U(bowl(p, W), jhook(p, W))


@G('h')
def h_(p):
    W = Wn(p)
    a, cy = arch(p, W)
    return U(rect(0, 0, p.lw, ASC), a, rect(W - p.lw, 0, W, cy + 1))


@G('i')
def i_(p):
    return U(rect(0, 0, p.lw, XH), idot(p, p.lw / 2))


@G('ı')
def dotlessi_(p):
    return rect(0, 0, p.lw, XH)


@G('j', ('D', 'S'))
def j_(p):
    W = Wj(p)
    return U(jhook(p, W), idot(p, W - p.lw / 2))


@G('ȷ', ('D', 'S'))
def dotlessj_(p):
    return jhook(p, Wj(p))


@G('k', ('S', 'D'))
def k_(p):
    return K_shape(p.lw + 330 + 0.35 * p.dw, XH, ASC, p.lw, p.lw * 0.95, XH * 0.34)


@G('ĸ', ('S', 'D'))
def kgreen_(p):
    return K_shape(p.lw + 330 + 0.35 * p.dw, XH, XH, p.lw, p.lw * 0.95, XH * 0.34)


@G('l')
def l_(p):
    return rect(0, 0, p.lw, ASC)


@G('m')
def m_(p):
    lw = p.lw
    cm = (290 - 0.3 * p.dw) * 0.86
    Wa = 2 * lw + cm
    W = 3 * lw + 2 * cm
    a1, cy = arch(p, Wa)
    a2 = mv(a1, lw + cm)
    return U(rect(0, 0, lw, XH), a1, a2, rect(lw + cm, 0, 2 * lw + cm, cy + 1), rect(W - lw, 0, W, cy + 1))


@G('n')
def n_(p):
    W = Wn(p)
    a, cy = arch(p, W)
    return U(rect(0, 0, p.lw, XH), a, rect(W - p.lw, 0, W, cy + 1))


@G('o', ('R', 'R'))
def o_(p):
    return bowl(p, Wo(p))


@G('p', ('S', 'R'))
def p_(p):
    W = Wo(p) - 5
    return U(bowl(p, W), rect(0, DESC, p.lw, XH))


@G('q', ('R', 'S'))
def q_(p):
    W = Wo(p) - 5
    return U(bowl(p, W), rect(W - p.lw, DESC, W, XH))


@G('r', ('S', 'D'))
def r_(p):
    W = Wn(p) * 0.92
    rx = W / 2
    ry = rx * 1.0
    cy = XH + p.ov * 0.6 - ry
    a = keep(ring(W / 2, cy, rx, ry, p.lw, p.lh), W / 2, cy, 50, 180)
    return U(rect(0, 0, p.lw, XH), a)


@G('s', ('R', 'R'))
def s_(p):
    return S_shape(450 + 0.5 * p.dw, XH, p.lw * 0.98, p.lh * 0.9, p.ov)


@G('t', ('D', 'D'))
def t_(p):
    lw, lh = p.lw, p.lh
    xs = 95 + 0.25 * p.dw
    W = xs + lw + 115 + 0.25 * p.dw
    return U(rect(xs, 0, xs + lw, XH + 150), rect(0, XH - lh, W, XH))


@G('u')
def u_(p):
    W = Wn(p)
    return rot180(n_(p), W / 2, XH / 2)


@G('v', ('D', 'D'))
def v_(p):
    return flipy(A_shape(540 + 0.5 * p.dw, XH, p.lw * 0.88, p.lw * 0.97), XH / 2)


@G('w', ('D', 'D'))
def w_(p):
    return W_shape(790 + 0.7 * p.dw, XH, p.lw * 0.97)


@G('x', ('D', 'D'))
def x_(p):
    return X_shape(520 + 0.5 * p.dw, XH, p.lw * 0.95)


@G('y', ('D', 'D'))
def y_(p):
    W = 545 + 0.5 * p.dw
    d = p.lw * 0.97
    d1 = d * 0.9
    xm = W * 0.47
    hw = d
    for _ in range(6):
        xr = W - hw / 2
        hw = hwid(xr - xm, XH, d)
    k = (xr - xm) / XH
    xd = xm - k * (0 - DESC)
    right = dg(xd, DESC, xr, XH, d)
    hw1 = d1
    for _ in range(6):
        xl = hw1 / 2
        hw1 = hwid(xm - xl, XH, d1)
    left = dg(xm, 0, xl, XH, d1)
    return U(right, left)


@G('z', ('R', 'R'))
def z_(p):
    return Z_shape(470 + 0.45 * p.dw, XH, p.lh, p.lw * 0.95)


# --------------------------------------------------------------- digits --
def Wd(p):
    return 560 + 0.45 * p.dw


@G('0', ('R', 'R'))
def d0(p):
    W = Wd(p)
    return ring(W / 2, CAP / 2, W / 2, CAP / 2 + p.ov, p.w, p.h)


@G('1')
def d1(p):
    W = Wd(p)
    w, h = p.w, p.h
    xs = W * 0.5
    flag = clipy(sl((xs + w * 0.5, CAP - h * 0.55), (xs - 175 - 0.25 * p.dw, CAP - 235 - 0.2 * p.dw), h * 0.95), 0, CAP)
    return U(rect(xs, 0, xs + w, CAP), flag)


@G('2')
def d2(p):
    W = Wd(p)
    w, h = p.w, p.h
    rx = W / 2
    ry = 0.29 * CAP + 0.12 * p.dw
    cx = W / 2
    cy = CAP + p.ov - ry
    a0 = -38
    top = keep(ring(cx, cy, rx, ry, w, h), cx, cy, a0, 162)
    xt, yt = ept(cx, cy, rx, ry, w, h, a0)
    d = w * 0.95
    hw = d
    for _ in range(6):
        xb = hw / 2 + 4
        hw = hwid(xt - xb, yt - h * 0.5, d)
    k = (xt - xb) / (yt - h * 0.5)
    ext = 80
    diag = dg(xb, h * 0.5, xt + k * ext, yt + ext, d)
    outer = se(cx, cy, rx, ry)
    inner = se(cx, cy, rx - w, ry - h, N_IN)
    diag = diag.difference(inner).intersection(U(outer, rect(-500, -500, 2000, yt)))
    return U(top, diag, rect(0, 0, W, h))


@G('3')
def d3(p):
    W = Wd(p)
    w, h = p.w, p.h
    ym = CAP * 0.56
    ryu = (CAP + p.ov - (ym - h / 2)) / 2
    cyu = (CAP + p.ov + ym - h / 2) / 2
    ryl = (ym + h / 2 + p.ov) / 2
    cyl = -p.ov + ryl
    rxl = W / 2
    cxl = W / 2
    rxu = W * 0.45
    cxu = W - rxu - W * 0.04
    up = keep(ring(cxu, cyu, rxu, ryu, w, h), cxu, cyu, -90, 158)
    lo = keep(ring(cxl, cyl, rxl, ryl, w, h), cxl, cyl, -158, 90)
    mid = rect(min(cxu, cxl) - W * 0.14, ym - h / 2, max(cxu, cxl) + 1, ym + h / 2)
    return U(up, lo, mid)


@G('4')
def d4(p):
    W = Wd(p)
    w, h = p.w, p.h
    xs = W - w - W * 0.05
    yb = CAP * 0.25
    d = w * 0.9
    hw = d
    for _ in range(6):
        xb = hw / 2
        xt = xs + w - hw / 2
        hw = hwid(xt - xb, CAP - yb, d)
    diag = clipy(dg(xb, yb, xt, CAP, d), yb, CAP)
    return U(rect(xs, 0, xs + w, CAP), rect(0, yb, W, yb + h), diag)


@G('5')
def d5(p):
    W = Wd(p)
    w, h = p.w, p.h
    rx = W / 2
    ry = 0.335 * CAP + 0.05 * p.dw
    cx = W / 2
    cy = ry - p.ov
    bw = keep(ring(cx, cy, rx, ry, w, h), cx, cy, -150, 128)
    sx, sy = ept(cx, cy, rx, ry, w, h, 140)
    x0 = max(sx - w / 2, W * 0.06)
    stem = rect(x0, sy - 30, x0 + w * 0.95, CAP).difference(se(cx, cy, rx - w, ry - h, N_IN))
    top = rect(x0, CAP - h, W - W * 0.04, CAP)
    return U(bw, stem, top)


@G('6')
def d6(p):
    W = Wd(p)
    w, h = p.w, p.h
    cx = W / 2
    big = keep(ring(cx, CAP / 2, W / 2, CAP / 2 + p.ov, w, h), cx, CAP / 2, 48, 215)
    ryb = 0.31 * CAP + 0.06 * p.dw
    cyb = ryb - p.ov
    big = big.difference(se(cx, cyb, W / 2 - w, ryb - h, N_IN))
    return U(big, ring(cx, cyb, W / 2, ryb, w, h))


@G('7')
def d7(p):
    W = Wd(p)
    w, h = p.w, p.h
    d = w * 0.95
    xb = W * 0.30
    hw = d
    for _ in range(6):
        xt = W - hw / 2
        hw = hwid(xt - xb, CAP - h, d)
    return U(rect(0, CAP - h, W, CAP), dg(xb, 0, xt, CAP - h, d))


@G('8')
def d8(p):
    W = Wd(p)
    w, h = p.w, p.h
    ym = CAP * 0.55
    ryu = (CAP + p.ov - (ym - h / 2)) / 2
    cyu = (CAP + p.ov + ym - h / 2) / 2
    ryl = (ym + h / 2 + p.ov) / 2
    cyl = -p.ov + ryl
    return U(ring(W / 2, cyu, W * 0.44, ryu, w * 0.95, h), ring(W / 2, cyl, W / 2, ryl, w, h))


@G('9')
def d9(p):
    W = Wd(p)
    return rot180(d6(p), W / 2, CAP / 2)


DIGITS = '0123456789'


# ------------------------------------------------------------ punctuation --
def pdot(p):
    return p.lw * 1.04


def comma_shape(p, f=1.0):
    d = pdot(p) * f
    return Polygon([(0, d), (d, d), (d, d * 0.12), (d * 0.45, -d * 1.05), (-d * 0.08, -d * 1.05), (d * 0.2, 0)])


@G(' ', ('N', 'N'))
def space_(p):
    return Polygon()


@G(' ', ('N', 'N'))
def nbsp_(p):
    return Polygon()


@G('.', ('T', 'T'))
def period_(p):
    d = pdot(p)
    return dot(d / 2, d / 2, d)


@G(',', ('T', 'T'))
def comma_(p):
    return comma_shape(p)


@G(':', ('T', 'T'))
def colon_(p):
    d = pdot(p)
    return U(dot(d / 2, d / 2, d), dot(d / 2, XH - d / 2, d))


@G(';', ('T', 'T'))
def semicolon_(p):
    d = pdot(p)
    return U(comma_shape(p), dot(d / 2, XH - d / 2, d))


@G('!', ('T', 'T'))
def exclam_(p):
    w = p.w * 0.98
    d = pdot(p)
    yb = d + 0.1 * CAP
    stem = Polygon([(0, CAP), (w, CAP), (w * 0.84, yb), (w * 0.16, yb)])
    return U(stem, dot(w / 2, d / 2, d))


@G('?', ('R', 'R'))
def question_(p):
    w, h = p.w, p.h
    W = 470 + 0.45 * p.dw
    rx = W / 2
    ry = 0.3 * CAP + 0.05 * p.dw
    cx = W / 2
    cy = CAP + p.ov - ry
    hook = keep(ring(cx, cy, rx, ry, w, h), cx, cy, -90, 160)
    d = pdot(p)
    yb = d + 0.1 * CAP
    stem = rect(cx - w / 2, yb, cx + w / 2, cy - ry + h)
    return U(hook, stem, dot(cx, d / 2, d))


@G('¡', ('T', 'T'))
def exclamdown_(p):
    sh = exclam_(p)
    return mv(rot180(sh, 0, CAP / 2), 0, XH - CAP)


@G('¿', ('R', 'R'))
def questiondown_(p):
    sh = question_(p)
    return mv(rot180(sh, 0, CAP / 2), 0, XH - CAP)


def qtick(p, f=1.0):
    qw = p.w * 0.85 * f
    L = CAP * 0.36
    return Polygon([(0, CAP), (qw, CAP), (qw * 0.78, CAP - L), (qw * 0.22, CAP - L)])


@G("'", ('T', 'T'))
def quotesingle_(p):
    return qtick(p)


@G('"', ('T', 'T'))
def quotedbl_(p):
    q = qtick(p)
    return U(q, mv(q, p.w * 0.85 + 55 + 0.2 * p.dw))


def gap_q(p):
    return pdot(p) + 45 + 0.15 * p.dw


@G('’', ('T', 'T'))
def quoteright_(p):
    d = pdot(p)
    return mv(comma_shape(p), 0, CAP - d)


@G('‘', ('T', 'T'))
def quoteleft_(p):
    d = pdot(p)
    return mv(rot180(comma_shape(p), d / 2, d / 2), 0, CAP - d)


@G('‚', ('T', 'T'))
def quotesinglbase_(p):
    return comma_shape(p)


@G('”', ('T', 'T'))
def quotedblright_(p):
    q = quoteright_(p)
    return U(q, mv(q, gap_q(p)))


@G('“', ('T', 'T'))
def quotedblleft_(p):
    q = quoteleft_(p)
    return U(q, mv(q, gap_q(p)))


@G('„', ('T', 'T'))
def quotedblbase_(p):
    q = comma_shape(p)
    return U(q, mv(q, gap_q(p)))


HY = XH * 0.48


@G('-', ('T', 'T'))
def hyphen_(p):
    return rect(0, HY - p.lh / 2, 270 + 0.3 * p.dw, HY + p.lh / 2)


@G('­', ('T', 'T'))
def softhyphen_(p):
    return hyphen_(p)


@G('–', ('T', 'T'))
def endash_(p):
    return rect(0, HY - p.lh * 0.45, 480, HY + p.lh * 0.45)


@G('—', ('T', 'T'))
def emdash_(p):
    return rect(0, HY - p.lh * 0.45, 900, HY + p.lh * 0.45)


@G('_', ('N', 'N'))
def underscore_(p):
    return rect(0, -150, 540, -150 + p.lh * 0.8)


@G('/', ('D', 'D'))
def slash_(p):
    d = p.w * 0.85
    W = 380 + 0.3 * p.dw
    H = CAP + 110
    hw = d
    for _ in range(6):
        hw = hwid(W - hw, H, d)
    return dg(hw / 2, -80, W - hw / 2, CAP + 30, d)


@G('\\', ('D', 'D'))
def backslash_(p):
    sh = slash_(p)
    return flipx(sh, 0)


@G('⁄', ('N', 'N'))
def fraction_(p):
    d = p.lw * 0.7
    return dg(-140, -20, 140, CAP + 20, d)


@G('|', ('T', 'T'))
def bar_(p):
    return rect(0, DESC + 20, p.w * 0.8, ASC + 20)


@G('¦', ('T', 'T'))
def brokenbar_(p):
    return U(rect(0, DESC + 20, p.w * 0.8, 220), rect(0, 360, p.w * 0.8, ASC + 20))


def paren(p):
    w = p.w * 0.95
    h = p.h * 0.6
    yb, yt = -170, CAP + 80
    ry = (yt - yb) / 2
    cy = (yt + yb) / 2
    rx = 330 + 0.35 * p.dw
    return keep(ring(rx, cy, rx, ry, w, w * 0.9, 2.0, 2.0), rx, cy, 118, 242)


@G('(', ('T', 'T'))
def parenleft_(p):
    return paren(p)


@G(')', ('T', 'T'))
def parenright_(p):
    return flipx(paren(p), 0)


def bracket(p):
    t = p.w * 0.9
    h = p.h * 0.9
    yb, yt = -170, CAP + 80
    ww = t + 110 + 0.2 * p.dw
    return U(rect(0, yb, t, yt), rect(0, yt - h, ww, yt), rect(0, yb, ww, yb + h))


@G('[', ('S', 'T'))
def bracketleft_(p):
    return bracket(p)


@G(']', ('T', 'S'))
def bracketright_(p):
    return flipx(bracket(p), 0)


def brace(p):
    t = p.w * 0.85
    yb, yt = -170, CAP + 80
    ym = (yb + yt) / 2
    a = 55 + 0.15 * p.dw
    arm = 100 + 0.2 * p.dw
    x = a + t / 2
    pts = [(x + arm, yt - t / 2), (x, yt - t / 2), (x, ym + 60), (t * 0.5, ym), (x, ym - 60),
           (x, yb + t / 2), (x + arm, yb + t / 2)]
    return clipy(path(pts, t), yb, yt)


@G('{', ('T', 'T'))
def braceleft_(p):
    return brace(p)


@G('}', ('T', 'T'))
def braceright_(p):
    return flipx(brace(p), 0)


MY = CAP * 0.47  # math axis


def chevron(W, H, cy, d, left=True):
    pts = [(W, cy + H), (0, cy), (W, cy - H)]
    sh = clipy(path(pts, d), cy - H, cy + H)
    return sh if left else flipx(sh, W / 2)


@G('<', ('T', 'T'))
def less_(p):
    return chevron(420 + 0.3 * p.dw, 210, MY, p.lw * 0.85)


@G('>', ('T', 'T'))
def greater_(p):
    return chevron(420 + 0.3 * p.dw, 210, MY, p.lw * 0.85, False)


def Wm(p):
    return 480 + 0.3 * p.dw


@G('=', ('T', 'T'))
def equal_(p):
    t = p.lh * 0.85
    g = t / 2 + 50 + 0.1 * p.dw
    W = Wm(p)
    return U(rect(0, MY + g - t / 2, W, MY + g + t / 2), rect(0, MY - g - t / 2, W, MY - g + t / 2))


@G('+', ('T', 'T'))
def plus_(p):
    t = p.lw * 0.85
    W = Wm(p)
    return U(rect(0, MY - t / 2, W, MY + t / 2), rect(W / 2 - t / 2, MY - W / 2, W / 2 + t / 2, MY + W / 2))


@G('−', ('T', 'T'))
def minus_(p):
    t = p.lw * 0.85
    return rect(0, MY - t / 2, Wm(p), MY + t / 2)


@G('±', ('T', 'T'))
def plusminus_(p):
    t = p.lw * 0.8
    W = Wm(p)
    c = MY + 70
    return U(rect(0, c - t / 2, W, c + t / 2), rect(W / 2 - t / 2, c - W / 2 + 40, W / 2 + t / 2, c + W / 2 - 40),
             rect(0, c - W / 2 - 30 - t, W, c - W / 2 - 30))


@G('×', ('T', 'T'))
def multiply_(p):
    t = p.lw * 0.85
    L = Wm(p) * 0.82
    a = U(rect(-L / 2, -t / 2, L / 2, t / 2), rect(-t / 2, -L / 2, t / 2, L / 2))
    return mv(affinity.rotate(a, 45, origin=(0, 0)), 0, MY)


@G('÷', ('T', 'T'))
def divide_(p):
    t = p.lw * 0.85
    W = Wm(p)
    d = pdot(p) * 0.95
    g = t / 2 + 45 + d / 2
    return U(rect(0, MY - t / 2, W, MY + t / 2), dot(W / 2, MY + g, d), dot(W / 2, MY - g, d))


def wave(tw, th, d, cy):
    pts = []
    for i in range(61):
        u = i / 60.0
        pts.append((-tw / 2 + u * tw, cy + (th / 2) * math.sin(math.pi * (3 * u - 0.5))))
    return path(pts, d, join=1)


@G('~', ('T', 'T'))
def asciitilde_(p):
    return wave(Wm(p), 90 + 0.2 * p.dw, p.lh * 0.85, MY)


@G('≈', ('T', 'T'))
def approxequal_(p):
    t = p.lh * 0.8
    g = t / 2 + 55
    return U(wave(Wm(p), 80 + 0.2 * p.dw, t, MY + g), wave(Wm(p), 80 + 0.2 * p.dw, t, MY - g))


@G('≠', ('T', 'T'))
def notequal_(p):
    W = Wm(p)
    return U(equal_(p), clipy(sl((W * 0.3, MY - 230), (W * 0.7, MY + 230), p.lw * 0.75), MY - 220, MY + 220))


@G('≤', ('T', 'T'))
def lessequal_(p):
    t = p.lw * 0.8
    W = 420 + 0.3 * p.dw
    return U(chevron(W, 170, MY + 80, t), rect(0, MY - 190 - t, W, MY - 190))


@G('≥', ('T', 'T'))
def greaterequal_(p):
    t = p.lw * 0.8
    W = 420 + 0.3 * p.dw
    return U(chevron(W, 170, MY + 80, t, False), rect(0, MY - 190 - t, W, MY - 190))


@G('∞', ('T', 'T'))
def infinity_(p):
    t = p.lw * 0.75
    rx = 150 + 0.25 * p.dw
    ry = 130 + 0.15 * p.dw
    return U(ring(rx, MY, rx, ry, t, t * 0.85), ring(3 * rx - t, MY, rx, ry, t, t * 0.85))


@G('¬', ('T', 'T'))
def logicalnot_(p):
    t = p.lw * 0.85
    W = Wm(p)
    return U(rect(0, MY, W, MY + t), rect(W - t, MY - 170, W, MY + t))


@G('^', ('T', 'T'))
def asciicircum_(p):
    W = 430 + 0.3 * p.dw
    return clipy(path([(0, CAP - 300), (W / 2, CAP), (W, CAP - 300)], p.lw * 0.8), CAP - 300, CAP)


@G('*', ('T', 'T'))
def asterisk_(p):
    t = p.lh * 0.82
    R = 150 + 0.15 * p.dw
    cy = CAP - R
    parts = []
    for k in range(5):
        a = math.radians(90 + 72 * k)
        parts.append(sl((0, cy), (R * math.cos(a), cy + R * math.sin(a)), t))
    return U(parts)


@G('#', ('T', 'T'))
def numbersign_(p):
    t = p.lw * 0.8
    W = 580 + 0.4 * p.dw
    H = CAP
    v1 = clipy(dg(W * 0.27, 0, W * 0.39, H, t), 0, H)
    v2 = clipy(dg(W * 0.61, 0, W * 0.73, H, t), 0, H)
    return U(v1, v2, rect(0, H * 0.29 - t / 2, W, H * 0.29 + t / 2), rect(0, H * 0.67 - t / 2, W, H * 0.67 + t / 2))


def pring(p, cx, cy, f=1.0):
    rx = (120 + 0.45 * p.dw) * f
    ry = (158 + 0.35 * p.dw) * f
    return ring(cx, cy, rx, ry, p.w * 0.62, p.h * 0.62), rx, ry


@G('%', ('R', 'R'))
def percent_(p):
    W = 820 + 1.2 * p.dw
    r1, rx, ry = pring(p, 0, 0)
    a = mv(r1, rx, CAP - ry)
    b = mv(r1, W - rx, ry - p.ov)
    d = p.w * 0.75
    sl_ = clipy(dg(W * 0.2, -10, W * 0.8, CAP + 10, d), 0, CAP)
    return U(a, b, sl_)


@G('‰', ('R', 'R'))
def perthousand_(p):
    W = 820 + 1.2 * p.dw
    r1, rx, ry = pring(p, 0, 0)
    pc = percent_(p)
    return U(pc, mv(r1, W + 2 * rx - p.w * 0.3 + 40, ry - p.ov))


@G('&', ('R', 'D'))
def ampersand_(p):
    w, h = p.w, p.h
    W = 700 + 0.6 * p.dw
    # upper loop
    rxu = W * 0.29
    ryu = CAP * 0.22
    cxu = W * 0.38
    cyu = CAP + p.ov - ryu
    up = ring(cxu, cyu, rxu, ryu, w * 0.92, h * 0.92)
    # lower bowl
    rxl = W * 0.42
    ryl = CAP * 0.31
    cxl = W * 0.42
    cyl = ryl - p.ov
    lo = keep(ring(cxl, cyl, rxl, ryl, w, h), cxl, cyl, 105, 345)
    # leg: from upper loop lower-left to bottom right
    xs, ys = ept(cxu, cyu, rxu, ryu, w, h, 235)
    d = w * 0.98
    hw = d
    for _ in range(6):
        hw = hwid(W - hw / 2 - xs, ys, d)
    leg = clipy(dg(W - hw / 2, 0, xs, ys + 40, d), 0, ys)
    leg = leg.difference(se(cxu, cyu, rxu - w * 0.92, ryu - h * 0.92, N_IN))
    # tail: from lower bowl right going up-right
    xt0, yt0 = ept(cxl, cyl, rxl, ryl, w, h, 345)
    tail = clipy(dg(xt0, yt0 - 40, W - d * 0.5, CAP * 0.45, d * 0.9), yt0 - 40, CAP * 0.45)
    tail = tail.difference(se(cxl, cyl, rxl - w, ryl - h, N_IN))
    return U(up, lo, leg, tail)


@G('@', ('R', 'R'))
def at_(p):
    t = p.w * 0.72
    th = p.h * 0.72
    R = 420 + 0.35 * p.dw
    cx = R
    cy = CAP * 0.42
    ri = R * 0.44
    ang = math.degrees(math.asin(-(ri) / (R - t / 2)))
    outer = ring(cx, cy, R, R, t, th)
    outer = outer.difference(wedge(cx, cy, -80, ang))
    cxi = cx - R * 0.06
    inner = ring(cxi, cy, ri, ri, t, th)
    sx = cxi + ri - t
    stem = rect(sx, cy - ri, sx + t, cy + ri)
    bar = rect(sx, cy - ri, cx + R - t * 0.5, cy - ri + th).intersection(se(cx, cy, R, R))
    return U(outer, inner, stem, bar)


@G('$', ('R', 'R'))
def dollar_(p):
    W = 570 + 0.55 * p.dw
    t = p.w * 0.6
    s = S_shape(W, CAP, p.w, p.h * 0.92, p.ov)
    return U(s, rect(W / 2 - t / 2, -110, W / 2 + t / 2, CAP + 110))


@G('¢', ('R', 'D'))
def cent_(p):
    H = CAP * 0.82
    W = 560 + 0.5 * p.dw
    c = cut(ring(W / 2, H / 2, W / 2, H / 2 + p.ov, p.w, p.h), W / 2, H / 2, -44, 44)
    t = p.w * 0.6
    return U(c, rect(W / 2 - t / 2, -90, W / 2 + t / 2, H + 90))


@G('£', ('S', 'D'))
def sterling_(p):
    w, h = p.w, p.h
    W = 580 + 0.5 * p.dw
    xs = W * 0.17
    rx = (W * 0.92 - xs) / 2
    ry = rx * 0.95
    cx = xs + rx
    cy = CAP + p.ov - ry
    hook = keep(ring(cx, cy, rx, ry, w, h), cx, cy, 10, 180)
    return U(hook, rect(xs, h - 1, xs + w, cy + 1), rect(0, 0, W, h),
             rect(0, CAP * 0.38, xs + w + 170 + 0.2 * p.dw, CAP * 0.38 + h * 0.85))


@G('€', ('R', 'D'))
def euro_(p):
    W = 650 + 0.6 * p.dw
    c = cut(round_cap(p, W), W / 2, CAP / 2, -42, 42)
    t = p.h * 0.72
    x0 = -80 - 0.1 * p.dw
    x1 = W * 0.6
    return U(c, rect(x0, CAP * 0.57, x1, CAP * 0.57 + t), rect(x0, CAP * 0.33, x1, CAP * 0.33 + t))


@G('¥', ('D', 'D'))
def yen_(p):
    W = 660 + 0.55 * p.dw
    t = p.h * 0.7
    y = Y_shape(W, CAP, CAP * 0.42, p.w, p.w * 0.95)
    xm = W / 2
    hb = W * 0.33
    return U(y, rect(xm - hb, CAP * 0.10, xm + hb, CAP * 0.10 + t), rect(xm - hb, CAP * 0.28, xm + hb, CAP * 0.28 + t))


@G('¤', ('T', 'T'))
def currency_(p):
    t = p.lw * 0.75
    R = 170 + 0.2 * p.dw
    c = ring(0, MY, R, R, t, t)
    parts = [c]
    for a in (45, 135, 225, 315):
        r = math.radians(a)
        parts.append(sl((R * 0.8 * math.cos(r), MY + R * 0.8 * math.sin(r)),
                        (R * 1.45 * math.cos(r), MY + R * 1.45 * math.sin(r)), t))
    return U(parts)


@G('§', ('R', 'R'))
def section_(p):
    W = 470 + 0.45 * p.dw
    H = CAP * 0.62
    s = S_shape(W, H, p.w * 0.9, p.h * 0.85, p.ov, split=0.5)
    return U(mv(s, 0, CAP - H), mv(s, 0, -CAP * 0.14))


@G('¶', ('S', 'S'))
def paragraph_(p):
    t = p.w * 0.8
    r = 160 + 0.2 * p.dw
    x1 = r + 30
    x2 = x1 + t + 70
    fill = U(se(r, CAP - r, r, r).intersection(rect(-1, CAP - 2 * r, r, CAP + 1)), rect(r, CAP - 2 * r, x1 + 1, CAP))
    return U(fill, rect(x1, -150, x1 + t, CAP), rect(x2, -150, x2 + t, CAP), rect(x1, CAP - p.h * 0.85, x2 + t, CAP))


@G('°', ('T', 'T'))
def degree_(p):
    R = 110 + 0.2 * p.dw
    t = p.w * 0.55
    return ring(R, CAP - R, R, R, t, t)


@G('ª', ('T', 'T'))
def ordfeminine_(p):
    s = 0.56
    sh = sc(a_(small(p, s)), s)
    return mv(sh, 0, CAP - s * XH)


@G('º', ('T', 'T'))
def ordmasculine_(p):
    s = 0.56
    sh = sc(o_(small(p, s)), s)
    return mv(sh, 0, CAP - s * XH)


def emblem(p, inner):
    R = CAP / 2 + p.ov + 25
    t = p.w * 0.55
    outer = ring(R, CAP / 2, R, R, t, t)
    ib = inner.bounds
    ic = mv(inner, R - (ib[0] + ib[2]) / 2, CAP / 2 - (ib[1] + ib[3]) / 2)
    return U(outer, ic)


@G('©', ('R', 'R'))
def copyright_(p):
    s = 0.46
    return emblem(p, sc(C_(small(p, s, 0.75)), s))


@G('®', ('R', 'R'))
def registered_(p):
    s = 0.46
    return emblem(p, sc(R_(small(p, s, 0.75)), s))


@G('™', ('T', 'T'))
def trademark_(p):
    s = 0.42
    q = small(p, s, 0.9, 280)
    T = sc(T_(q), s)
    M = sc(M_(q), s)
    tb = T.bounds
    M = mv(M, tb[2] + 40, 0)
    return mv(U(T, M), 0, CAP - s * CAP)


@G('•', ('T', 'T'))
def bullet_(p):
    d = p.lw * 1.7
    return se(d / 2, MY, d / 2, d / 2, 2.0)


@G('·', ('T', 'T'))
def periodcentered_(p):
    d = pdot(p)
    return dot(d / 2, XH * 0.5, d)


@G('…', ('T', 'T'))
def ellipsis_(p):
    d = pdot(p)
    g = d + 55 + 0.2 * p.dw
    return U(dot(d / 2, d / 2, d), dot(d / 2 + g, d / 2, d), dot(d / 2 + 2 * g, d / 2, d))


@G('†', ('T', 'T'))
def dagger_(p):
    t = p.w * 0.85
    W = 440 + 0.3 * p.dw
    return U(rect(W / 2 - t / 2, -150, W / 2 + t / 2, CAP), rect(0, CAP * 0.62, W, CAP * 0.62 + p.h * 0.85))


@G('‡', ('T', 'T'))
def daggerdbl_(p):
    t = p.w * 0.85
    W = 440 + 0.3 * p.dw
    return U(rect(W / 2 - t / 2, -150, W / 2 + t / 2, CAP), rect(0, CAP * 0.64, W, CAP * 0.64 + p.h * 0.85),
             rect(0, CAP * 0.06, W, CAP * 0.06 + p.h * 0.85))


@G('µ', ('S', 'S'))
def mu_(p):
    return U(u_(p), rect(0, DESC, p.lw, XH))


@G('′', ('T', 'T'))
def minute_(p):
    t = p.lw * 0.8
    return clipy(dg(40, CAP - 280, 120, CAP, t), CAP - 280, CAP)


@G('″', ('T', 'T'))
def second_(p):
    m = minute_(p)
    return U(m, mv(m, p.lw * 0.8 + 70))


def arrow(p, ang):
    t = p.lw * 0.82
    L = 640 + 0.3 * p.dw
    hl = 230 + 0.25 * p.dw
    shaft = rect(-L / 2, -t / 2, L / 2 - t * 0.7, t / 2)
    head = path([(L / 2 - hl, hl), (L / 2, 0), (L / 2 - hl, -hl)], t * 1.05)
    a = U(shaft, head).intersection(rect(-L, -L, L / 2, L))
    return mv(affinity.rotate(a, ang, origin=(0, 0)), 0, MY)


for _ch, _ang in (('→', 0), ('↗', 45), ('↑', 90), ('↖', 135), ('←', 180), ('↙', 225), ('↓', 270), ('↘', 315)):
    GL[_ch] = ((lambda a: (lambda p: arrow(p, a)))(_ang), ('T', 'T'))


# superiors & fractions
def sup_digit(p, ch, s=0.6):
    q = small(p, s, 0.82, 255)
    return mv(sc(GL[ch][0](q), s), 0, CAP - s * CAP)


@G('¹', ('T', 'T'))
def onesup_(p):
    return sup_digit(p, '1')


@G('²', ('T', 'T'))
def twosup_(p):
    return sup_digit(p, '2')


@G('³', ('T', 'T'))
def threesup_(p):
    return sup_digit(p, '3')


def frac(p, a, b):
    s = 0.52
    q = small(p, s, 0.82, 255)
    num = sc(GL[a][0](q), s)
    den = sc(GL[b][0](q), s)
    nb = num.bounds
    num = mv(num, -nb[0], CAP - s * CAP)
    nw = nb[2] - nb[0]
    d = p.lw * 0.7
    x0 = nw + 20
    slash = dg(x0, -10, x0 + 300, CAP + 10, d)
    db = den.bounds
    den = mv(den, x0 + 300 - 120 - db[0] + 60, 0)
    return U(num, clipy(slash, -10, CAP + 10), den)


@G('¼', ('T', 'T'))
def onequarter_(p):
    return frac(p, '1', '4')


@G('½', ('T', 'T'))
def onehalf_(p):
    return frac(p, '1', '2')


@G('¾', ('T', 'T'))
def threequarters_(p):
    return frac(p, '3', '4')


# ------------------------------------------------------------ specials ---
@G('Æ', ('D', 'D'))
def AE_(p):
    w, h = p.w, p.h
    xe = 340 + 0.35 * p.dw
    d = w * 0.95
    hw = d
    xt = xe + w / 2
    for _ in range(6):
        xb = hw / 2
        hw = hwid(xt - xb, CAP, d)
    diag = dg(xb, 0, xt, CAP, d)
    stemE = rect(xe, 0, xe + w, CAP)
    hull = U(diag, stemE).convex_hull
    bar = rect(0, CAP * 0.24, xe + 1, CAP * 0.24 + h * 0.9).intersection(hull)
    W = xe + w + 300 + 0.15 * p.dw
    yc = CAP * 0.5
    return U(diag, stemE, bar, rect(xe, CAP - h, W, CAP), rect(xe, yc - h / 2, W - 30, yc + h / 2), rect(xe, 0, W, h))


@G('Œ', ('R', 'D'))
def OE_(p):
    w, h = p.w, p.h
    rx = 340 + 0.35 * p.dw
    half = ring(rx, CAP / 2, rx, CAP / 2, w, h).intersection(rect(-10, -10, rx + 0.5, CAP + 10))
    W = rx + w + 300 + 0.15 * p.dw
    yc = CAP * 0.5
    return U(half, rect(rx, 0, rx + w, CAP), rect(rx, CAP - h, W, CAP), rect(rx, yc - h / 2, W - 30, yc + h / 2), rect(rx, 0, W, h))


@G('æ', ('R', 'R'))
def ae_(p):
    a = a_(p)
    W = Wo(p) - 5
    return U(a, mv(e_(p), W - p.lw * 1.0))


@G('œ', ('R', 'R'))
def oe_(p):
    W = Wo(p)
    return U(o_(p), mv(e_(p), W - p.lw * 1.0))


@G('Ø', ('R', 'R'))
def Oslash_(p):
    W = 720 + 0.6 * p.dw
    return U(O_(p), sl((W * 0.06, -40), (W * 0.94, CAP + 40), p.h * 0.85))


@G('ø', ('R', 'R'))
def oslash_(p):
    W = Wo(p)
    return U(o_(p), sl((W * 0.06, -40), (W * 0.94, XH + 40), p.lh * 0.85))


@G('Ð', ('D', 'R'))
def Eth_(p):
    return U(D_(p), rect(-80 - 0.1 * p.dw, CAP / 2 - p.h * 0.42, p.w + 120, CAP / 2 + p.h * 0.42))


@G('đ', ('R', 'D'))
def dcroat_(p):
    W = Wo(p) - 5
    y = ASC - 130
    return U(d_(p), rect(W - p.lw - 90, y - p.lh * 0.4, W + 70 + 0.1 * p.dw, y + p.lh * 0.4))


@G('Đ', ('D', 'R'))
def Dcroat_(p):
    return Eth_(p)


@G('ð', ('R', 'R'))
def eth_(p):
    W = Wo(p)
    H = XH + 40
    b = ring(W / 2, H / 2, W / 2, H / 2 + p.ov, p.lw, p.lh)
    stroke = sl((W * 0.78, H * 0.62), (W * 0.30, ASC), p.lw * 0.9)
    stroke = clipy(stroke, 0, ASC).difference(se(W / 2, H / 2, W / 2 - p.lw, H / 2 + p.ov - p.lh, N_IN))
    bar = sl((W * 0.22, ASC - 230), (W * 0.82, ASC - 120), p.lh * 0.7)
    return U(b, stroke, bar)


@G('Þ', ('S', 'R'))
def Thorn_(p):
    lb, _ = lobe(p, 590 + 0.6 * p.dw, CAP * 0.18, CAP * 0.82)
    return U(rect(0, 0, p.w, CAP), lb)


@G('þ', ('S', 'R'))
def thorn_(p):
    W = Wo(p) - 5
    return U(bowl(p, W), rect(0, DESC, p.lw, ASC))


@G('ß', ('S', 'R'))
def germandbls_(p):
    lw, lh = p.lw, p.lh
    W = 570 + 0.5 * p.dw
    ym = XH * 0.95
    ryu = (ASC + p.ov - (ym - lh / 2)) / 2
    cyu = (ASC + p.ov + ym - lh / 2) / 2
    rxu = W * 0.86 / 2
    up = ring(rxu, cyu, rxu, ryu, lw, lh).difference(wedge(rxu, cyu, 180, 270))
    xg = lw + 40 + 0.1 * p.dw
    lo, cxl = lobe(p, W, 0, ym + lh / 2, x0=xg, w=lw, h=lh)
    mid = rect(xg, ym - lh / 2, rxu + 1, ym + lh / 2)
    return U(rect(0, 0, lw, cyu), up, lo, mid)


@G('Ł', ('S', 'D'))
def Lslash_(p):
    return U(L_(p), sl((-60, CAP * 0.36), (p.w + 130, CAP * 0.58), p.h * 0.8))


@G('ł', ('D', 'D'))
def lslash_(p):
    return U(l_(p), sl((-80, ASC * 0.42), (p.lw + 80, ASC * 0.6), p.lh * 0.8))


@G('Ŀ', ('S', 'D'))
def Ldot_(p):
    d = pdot(p)
    return U(L_(p), dot(p.w + 60 + d / 2, CAP * 0.45, d))


@G('ŀ', ('S', 'T'))
def ldot_(p):
    d = pdot(p)
    return U(l_(p), dot(p.lw + 50 + d / 2, XH * 0.55, d))


@G('ħ', ('D', 'S'))
def hbar_(p):
    y = ASC - 130
    return U(h_(p), rect(-70 - 0.1 * p.dw, y - p.lh * 0.4, p.lw + 160, y + p.lh * 0.4))


@G('Ħ', ('D', 'D'))
def Hbar_(p):
    W = 2 * p.w + 390 - 0.4 * p.dw
    y = CAP * 0.78
    return U(H_(p), rect(-45, y - p.h * 0.38, W + 45, y + p.h * 0.38))


@G('ŋ')
def eng_(p):
    W = Wn(p)
    return U(n_(p), jhook(p, W).intersection(rect(-1000, -1000, 3000, 10)))


@G('Ŋ')
def Eng_(p):
    w = p.w
    W = 2 * w + 400 - 0.4 * p.dw
    ws = w * 0.9
    rx = 150 + 0.25 * p.dw
    ry = 160 + 0.25 * p.dw
    cy = -150 + ry - p.ov
    hook = keep(ring(W - rx, cy, rx, ry, ws, p.h), W - rx, cy, 205, 360)
    return U(N_(p), hook, rect(W - ws, cy - 1, W, 10))


@G('Ŧ', ('D', 'D'))
def Tbar_(p):
    W = 580 + 0.5 * p.dw
    y = CAP * 0.45
    return U(T_(p), rect(W / 2 - p.w / 2 - 110, y - p.h * 0.4, W / 2 + p.w / 2 + 110, y + p.h * 0.4))


@G('ŧ', ('D', 'D'))
def tbar_(p):
    xs = 95 + 0.25 * p.dw
    y = XH * 0.45
    return U(t_(p), rect(xs - 80, y - p.lh * 0.4, xs + p.lw + 80, y + p.lh * 0.4))


@G('Ĳ', ('S', 'S'))
def IJ_(p):
    return U(I_(p), mv(J_(p), p.w + 2 * p.S * 0.8))


@G('ĳ', ('S', 'S'))
def ij_(p):
    return U(i_(p), mv(j_(p), p.lw + p.S * 1.4 - (Wj(p) - p.lw)))


@G('ſ', ('D', 'D'))
def longs_(p):
    lw, lh = p.lw, p.lh
    xs = 70 + 0.2 * p.dw
    rx = 140 + 0.45 * p.dw
    ry = rx * 0.95
    cx = xs + rx
    cy = ASC + p.ov * 0.5 - ry
    hook = keep(ring(cx, cy, rx, ry, lw, lh), cx, cy, 40, 180)
    return U(rect(xs, 0, xs + lw, cy + 1), hook)


@G('ŉ', ('T', 'S'))
def napos_(p):
    q = quoteright_(p)
    qb = q.bounds
    return U(q, mv(n_(p), qb[2] + 40))


# ------------------------------------------------------------- marks ------
def mark(p, name, cap=False):
    t = p.lh * 0.88
    mh = (140 + 0.3 * p.dw) * (0.78 if cap else 1.0)
    if name == 'acute':
        a = 0.62 * mh / (0.78 if cap else 1.0) * (0.9 if cap else 1.0)
        return clipy(dg(-a / 2, 0, a / 2, mh, t * 0.95), 0, mh)
    if name == 'grave':
        return flipx(mark(p, 'acute', cap), 0)
    if name in ('circumflex', 'caron'):
        Wc = 300 + 0.55 * p.dw
        d = t * 0.9
        hw = d
        for _ in range(6):
            hw = hwid(Wc / 2 - hw / 2, mh, d)
        sh = clipy(U(dg(-Wc / 2 + hw / 2, 0, 0, mh, d), dg(Wc / 2 - hw / 2, 0, 0, mh, d)), 0, mh)
        return sh if name == 'circumflex' else flipy(sh, mh / 2)
    if name == 'macron':
        Wm_ = 280 + 0.5 * p.dw
        th = t * 0.85
        y0 = (mh - th) * 0.35
        return rect(-Wm_ / 2, y0, Wm_ / 2, y0 + th)
    if name == 'breve':
        rb = 135 + 0.35 * p.dw
        hb = mh * 0.95
        return ring(0, hb, rb, hb, t * 0.85, t * 0.8).intersection(rect(-500, -10, 500, hb))
    if name == 'dot':
        d = p.lw * p.df
        return dot(0, d / 2, d)
    if name == 'dieresis':
        d = p.lw * p.df
        g = d / 2 + 38 + 0.08 * p.dw
        return U(dot(-g, d / 2, d), dot(g, d / 2, d))
    if name == 'ring':
        R = (95 + 0.28 * p.dw) * (0.9 if cap else 1.0)
        tt = t * 0.7
        return ring(0, R, R, R, tt, tt)
    if name == 'tilde':
        tw = 310 + 0.55 * p.dw
        th = t * 0.8
        amp = max(mh - th, 40) * (0.8 if cap else 1.0)
        return clipy(mv(wave(tw, amp, th, 0), 0, th / 2 + amp / 2), 0, 400)
    if name == 'hungarumlaut':
        a = mark(p, 'acute', cap)
        off = 0.32 * mh + t * 0.55
        return U(mv(a, -off), mv(a, off))
    if name == 'cedilla':
        tt = min(t * 0.7, 80)
        rr = 78 + 0.2 * p.dw
        ry = 58 + 0.1 * p.dw
        cy = -95 + tt * 0.4 - ry
        r = keep(ring(0, cy, rr, ry, tt, tt * 0.8), 0, cy, 200, 90)
        return U(rect(-tt / 2, -95, tt / 2, 15), r)
    if name == 'ogonek':
        tt = min(t * 0.8, 95)
        rx = 85 + 0.2 * p.dw
        ry = 105 + 0.15 * p.dw
        cy = 12 - ry
        return keep(ring(0, cy, rx, ry, tt, tt * 0.9), 0, cy, 90, 300)
    if name == 'commabelow':
        c = sc(comma_shape(p, 0.85), 1.0)
        b = c.bounds
        return mv(c, -(b[0] + b[2]) / 2 + 10, -70 - b[3])
    if name == 'commaabove':
        c = rot180(comma_shape(p, 0.8), 0, 0)
        b = c.bounds
        return mv(c, -(b[0] + b[2]) / 2, -b[1])
    if name == 'caronv':
        c = comma_shape(p, 0.85)
        b = c.bounds
        return mv(c, -b[0], -b[3])  # top-left at origin
    raise KeyError(name)


MARKS = {
    '0300': 'grave', '0301': 'acute', '0302': 'circumflex', '0303': 'tilde', '0304': 'macron',
    '0306': 'breve', '0307': 'dot', '0308': 'dieresis', '030A': 'ring', '030B': 'hungarumlaut',
    '030C': 'caron', '0327': 'cedilla', '0328': 'ogonek', '0326': 'commabelow',
}

# spacing (standalone) accents
SPACING_MARKS = {'`': 'grave', '´': 'acute', '¨': 'dieresis', '¯': 'macron', '¸': 'cedilla',
                 'ˆ': 'circumflex', 'ˇ': 'caron', '˘': 'breve', '˙': 'dot', '˚': 'ring',
                 '˛': 'ogonek', '˜': 'tilde', '˝': 'hungarumlaut'}


def guil(p, n, left):
    t = p.lw * 0.85
    W = 230 + 0.25 * p.dw
    H = 150 + 0.1 * p.dw
    c = chevron(W, H, XH * 0.5, t, True)
    parts = [mv(c, i * (W * 0.62 + t * 0.9 + 25)) for i in range(n)]
    sh = U(parts)
    return sh if left else flipx(sh, 0)


for _ch, _n, _l in (('«', 2, True), ('»', 2, False), ('‹', 1, True), ('›', 1, False)):
    GL[_ch] = ((lambda n, l: (lambda p: guil(p, n, l)))(_n, _l), ('T', 'T'))
