"""Elephants, horses, cattle."""
import numpy as np
from sdf import *
from human import GOLD, CLOTH, IVORY, KOHL, _align

PI = np.pi
GREY = srgb(112, 103, 98)
PINK = srgb(206, 158, 140)
EARU = (.66, -.05, -.75)
RED, WHITE, YEL = srgb(172, 36, 34), srgb(240, 234, 220), srgb(226, 166, 52)
SILVER = srgb(206, 206, 204)


def part_limbs(fig, body, legs, legpiv, ramps, head=None, tail=None, trunk=None, extra=None):
    """legs: 4 layers; legpiv: (y,z) each; ramps: (y_top, y_full) each"""
    def f(p, lid):
        out = np.zeros((len(p), 4), F)

        def put(m, part, w, y, z):
            m = m & (w > 0)
            out[m] = np.stack([np.full(m.sum(), part, F), w[m].astype(F), np.full(m.sum(), y, F), np.full(m.sum(), z, F)], 1)
        b = body(p)
        for i, (L, (py, pz), (a, c, s)) in enumerate(zip(legs, legpiv, ramps)):
            d = L(p)
            w = step(a, c, p[:, 1]) * step(-.01 * s, .05 * s, b - d)
            put((d < .06 * s) & (p[:, 1] < a), i + 1, w, py, pz)
        if head is not None:
            w, y, z = head(p); put(w > 0, 5, w, y, z)
        if tail is not None:
            w, y, z = tail(p); put(w > 0, 6, w, y, z)
        if trunk is not None:
            w, y, z = trunk(p); put(w > 0, 7, w, y, z)
        if extra is not None:
            extra(p, lid, out)
        return out
    fig.limb = f


# ------------------------------------------------------------------ elephant
def elephant(name, royal=True, S=1.0, h=.010, lods=(24000, 4600, 900), coarse=False):
    PAD[0] = .26
    fig = Figure(name, h, lods)
    k = 0.0 if royal else 1.0
    sk = fig.layer('skin', GREY)
    body = Layer('body', GREY)
    Z = np.array([-1.44, -1.34, -1.12, -.78, -.20, .35, .80, 1.12, 1.42])
    yc = np.array([1.78, 1.76, 1.72, 1.72, 1.72, 1.74, 1.78, 1.90, 2.04])
    rx = np.array([.22, .40, .61, .74, .82, .79, .64, .47, .40]) * (1 - .06 * k)
    up = np.array([.17, .37, .64, .83, .93, .87, .76, .62, .50])
    dn = np.array([.40, .54, .62, .68, .74, .72, .64, .52, .44]) * (1 - .10 * k)
    body.add(loft([(0, y, z) for y, z in zip(yc, Z)], rx, up, dn, front=(0, 1, 0), n=6, cap=.7))
    body.add2(ell((.34, 2.16, -.96), (.20, .16, .28)), .26)
    body.add2(ell((.42, 1.95, .66), (.26, .46, .30), eul(x=-14)), .20)
    sk.add(body.prim((-1.0, .75, -1.75), (1.0, 2.8, 1.8)))
    legs = []
    for sd, fr in ((1, 1), (-1, 1), (1, 0), (-1, 0)):
        L = Layer('leg', GREY)
        if fr:
            P = [(.34, 2.00, .66), (.41, 1.62, .73), (.445, 1.18, .72), (.44, .80, .75), (.435, .50, .76), (.435, .22, .735), (.435, .06, .755)]
            r1, r2, fz, nn = [.14, .25, .255, .205, .180, .170, .205], [.18, .32, .27, .215, .185, .175, .215], .755, 5
        else:
            P = [(.30, 1.96, -.92), (.37, 1.55, -.97), (.42, 1.18, -.88), (.43, .86, -.80), (.425, .54, -.93), (.425, .24, -.93), (.425, .06, -.90)]
            r1, r2, fz, nn = [.16, .30, .285, .215, .165, .160, .185], [.22, .43, .38, .245, .175, .170, .205], -.90, 4
        P = [(x * sd, y, z) for x, y, z in P]

        def wr(u, th, p):
            return .0035 * np.cos(p[:, 1] * 58 + 1.6 * np.sin(th * 2) + 2 * wob(p, 4)) * step(.4, .6, u) + .007 * wob(p, 9)
        L.add(loft(P, r1, r2, n=6, disp=wr, dmax=.02, cap=.25))
        for i in range(nn):
            a = np.radians((i - (nn - 1) / 2) * 33)
            c = (P[-1][0] + np.sin(a) * (r1[-1] - .004), .075, fz + np.cos(a) * (r2[-1] - .006))
            L.add(ell(c, (.046, .052, .030), rot('y', np.degrees(a))), .012)
        pr = L.prim(np.array(P).min(0) - [.36, .1, .48], np.array(P).max(0) + [.36, .4, .48])
        legs.append(Layer('l', GREY).add(pr))
        sk.add(pr, .16)
    # head -----------------------------------------------------------------
    hd = Layer('head', GREY)
    hd.add(ell((0, 2.28, 1.56), (.40, .46, .42)))
    hd.add2(ell((.165, 2.60, 1.50), (.215, .225, .265)), .10)
    hd.add2(ell((.265, 2.02, 1.58), (.185, .27, .27)), .12)
    hd.add2(ell((.27, 2.27, 1.80), (.115, .10, .11)), .10)            # brow
    hd.sub2(ell((.375, 2.44, 1.70), (.10, .13, .14)), .12)            # temple hollow
    tr = [(0, 2.36, 1.80), (0, 2.12, 1.99), (0, 1.80, 2.10), (0, 1.40, 2.125), (0, 1.00, 2.10), (0, .62, 2.09), (0, .34, 2.16), (0, .20, 2.31), (0, .24, 2.45)]
    if not royal:
        tr = [(0, 2.36, 1.78), (0, 2.12, 1.95), (0, 1.80, 2.06), (0, 1.45, 2.08), (0, 1.12, 2.06), (0, .84, 2.09), (0, .64, 2.18), (0, .56, 2.32), (0, .62, 2.44)]
    rT = np.array([.24, .225, .190, .158, .130, .105, .086, .070, .058])

    def rings(u, th, p):
        f = np.cos(th) * .5 + .5
        return .0075 * (np.abs(np.cos(u * 88)) - .5) * (.35 + .65 * f) * step(.06, .2, u) * step(1, .9, u)
    trunk = loft(tr, rT * 1.02, rT * 1.0, rT * .86, front='yz', n=7, disp=rings, dmax=.01, cap=.4)
    hd.add(trunk, .12)
    hd.add(cone((0, 1.92, 1.66), (0, 1.70, 1.93), .15, .055), .07)     # lower lip
    if royal:
        hd.add2(cone((.215, 2.05, 1.86), (.215, 1.86, 2.06), .10, .072), .07)
    else:
        hd.add2(ell((.20, 1.98, 1.90), (.09, .12, .10)), .08)
    # eye
    hd.sub2(ell((.375, 2.20, 1.80), (.05, .045, .06)), .04)
    hd.add2(ell((.340, 2.195, 1.800), (.045, .040, .050)), .012)
    hd.sub2(tube([(.386, 2.186, 1.752), (.391, 2.197, 1.80), (.375, 2.186, 1.845)], .005, 5), .008)
    # ears
    O = [(0, .02), (.05, .15), (.20, .20), (.36, .15), (.47, 0), (.49, -.20), (.42, -.42), (.30, -.60), (.19, -.68), (.11, -.58), (.05, -.38), (0, -.18)]
    if not royal:
        O = [(a * .92, b * .85) for a, b in O]

    def eb(u, v):
        return .040 * np.sin(u * 7.5 - .3) + .016 * np.cos(v * 13 + u * 6) * step(.12, .4, u) + .05 * step(.05, .22, v)
    ear = Layer('ear', GREY)
    ear.add(plate(O, .021, None, (0, 0, 0), eb, .12, taper=.3))
    ear.add(tube([(.02, .08, .02), (.10, .175, .075), (.24, .200, .115), (.38, .14, .075)], [.022, .030, .028, .018], 5), .03)
    Re = basis(EARU, (.10, .99, .0))       # u back & outward, v up ; w = u x v
    ep = xf(ear.prim((-.06, -.76, -.16), (.56, .30, .18)), Re, (.355, 2.33, 1.46))
    hd.add2(ep, .055)
    if not royal:
        pass
    sk.add(hd.prim((-1.0, .05, .95), (1.0, 2.95, 2.75)), .16)
    # tail
    tl = [(0, 1.96, -1.44), (0, 1.84, -1.60), (0, 1.60, -1.69), (0, 1.20, -1.66), (0, .92, -1.62)]
    sk.add(tube(tl, [.075, .058, .042, .032, .026], 6), .10)
    tf = fig.layer('tuft', srgb(48, 42, 40))
    tfp = loft([(0, 1.02, -1.64), (0, .84, -1.625), (0, .66, -1.61)], [.022, .034, .010], [.030, .055, .014], n=6, disp=lambda u, th, p: .006 * np.cos(th * 9), dmax=.01)
    tf.add(tfp)
    # skin colour ------------------------------------------------------------
    sk.paint(lambda p, n: .45 * step(-.2, 1.2, wob(p, 2.6)) + .25 * step(.3, 1, wob(p, 9, 4)), GREY * F(.72))
    sk.paint(lambda p, n: .40 * step(.55, .0, p[:, 1]), srgb(150, 128, 106))
    pk = lambda p, n: step(.1, .9, wob(p, 14, 2) + .5 * wob(p, 31)) * np.maximum(step(1.9, .7, p[:, 1]) * (p[:, 2] > 1.75) * .60, step(.60, .90, np.abs(p[:, 0])) * (p[:, 2] > .95) * (p[:, 1] < 2.1) * .5)
    sk.paint(pk, PINK)
    sk.paint(lambda p, n: ((np.abs(p[:, 0]) - .365) / .035) ** 2 + ((p[:, 1] - 2.185) / .018) ** 2 + ((p[:, 2] - 1.80) / .045) ** 2 < 1.6, srgb(26, 18, 14), hard=True)
    nail = lambda p, n: (p[:, 1] < .125) & (p[:, 1] > .03) & (np.min([np.linalg.norm((p - A((sx * .435 + sx * 0 + np.sin(a) * .20, .075, zz + np.cos(a) * rr))) / A((.052, .056, .05)), axis=1)
                                                                   for sx in (1, -1) for zz, rr, m in ((.755, .209, 5), (-.90, .199, 4)) for a in np.radians((np.arange(m) - (m - 1) / 2) * 33)], axis=0) < 1.0)
    sk.paint(nail, srgb(202, 186, 160), hard=True)
    C = crom(tr, 7)
    if royal:
        _elephant_paint(sk, C)
        _elephant_dress(fig, body, sk, legs, coarse)
        t = fig.layer('tusk', srgb(238, 226, 196))
        pts = [(.215, 1.98, 1.94), (.220, 1.78, 2.13), (.245, 1.62, 2.36), (.235, 1.56, 2.62), (.180, 1.62, 2.86)]
        t.add2(tube(pts, [.060, .056, .049, .037, .012], 7))
        g = fig.layer('gold', GOLD, 0, 1.0)
        Cq = crom(pts, 7)
        for i, w in ((13, .030), (17, .018), (27, .010)):
            d = Cq[i + 1] - Cq[i - 1]
            rr = np.interp(i, [0, 7, 14, 21, 28], [.060, .056, .049, .037, .012])
            for sx in (1, -1):
                m = A([sx, 1, 1])
                g.add(cyl(Cq[i] * m, rr + .009, w, .006, _align(d * m)))
        g.add2(sphere(Cq[-1], .020), .01)
    fig.detail = lambda p: 1 + 1.6 * step(1.25, 1.5, p[:, 2]) * step(1.2, 1.5, p[:, 1]) + .8 * step(1.25, 1.5, p[:, 2]) + .7 * step(.80, .84, np.abs(p[:, 0]))
    fig.meta.update(nw=.022, cw=.030)
    bl = Layer('b', GREY).add(body.prim((-1.0, .75, -1.75), (1.0, 2.8, 1.8)))
    ci = [l.name for l in fig.layers].index('cloth') if royal else -1
    fig.lock = lambda p, layer, sub: np.where((layer == 0) & (sub > 0), np.where(p[:, 2] > 1.55, .040, 0), np.where((layer == ci) & (sub == 1), .050, 0)).astype(F)
    hx = {id(l): i for i, l in enumerate(fig.layers)}

    def tailw(p):
        m = (p[:, 2] < -1.50) & (np.abs(p[:, 0]) < .12) & (p[:, 1] < 1.96)
        return m * step(1.93, 1.55, p[:, 1]) * step(-1.53, -1.62, p[:, 2]), 1.93, -1.52

    def trunkw(p):
        s, d2 = _near(p, C)
        return (d2 < .27 ** 2) * (p[:, 2] > 1.80) * step(1.72, 1.05, p[:, 1]) * (np.abs(p[:, 0]) < .20) * step(.0, .02, .235 - np.abs(p[:, 0])), 1.85, 2.05
    part_limbs(fig, bl, legs, [(1.45, .74)] * 2 + [(1.45, -.86)] * 2, [(1.28, .72, 1.6)] * 4, None, tailw, trunkw,
               extra=_body_layers(fig, ('cloth', 'howdah', 'canopy', 'cushion', 'tassel')))
    if S != 1.0:
        scale_fig(fig, S)
    return fig


def _near(p, C):
    from sdf import _nearest
    return _nearest(p, C)


def _body_layers(fig, names):
    def f(p, lid, out):
        ids = [i for i, l in enumerate(fig.layers) if l.name in names]
        out[np.isin(lid, ids)] = 0
    return f


def scale_fig(fig, S, warp=None):
    fig.meta['scale'] = S


def _elephant_paint(sk, C):
    """festival painting on forehead, trunk and ears"""
    def uv(p):
        s, _ = _near(p, C)
        c = C[np.minimum(s.astype(int), len(C) - 1)]
        return s / (len(C) - 1), np.arctan2(p[:, 0], .16 + 0 * s), p[:, 0]
    top = lambda p: (p[:, 2] > 1.62) & (p[:, 1] > .45)

    def lotus(p, r0, r1, n, ph=0.0, cy=2.36):
        x, y = p[:, 0], p[:, 1] - cy
        a, r = np.arctan2(x, y), np.sqrt(x * x + y * y)
        e = r0 + (r1 - r0) * np.abs(np.cos(n * a / 2 + ph)) ** .7
        return (r < e) & (p[:, 2] > 1.70)
    sk.paint(lambda p, n: lotus(p, .19, .275, 10), WHITE, hard=True)
    sk.paint(lambda p, n: lotus(p, .16, .240, 10), RED, hard=True)
    sk.paint(lambda p, n: lotus(p, .10, .150, 8, .4), YEL, hard=True)
    sk.paint(lambda p, n: lotus(p, .055, .060, 6), WHITE, hard=True)

    def chain(p, inner):
        u, _, x = uv(p)
        w = (.105 - .055 * u) - inner
        z = np.abs(((u * 15) % 1) - .5) * 2          # diamonds along the trunk
        return top(p) & (p[:, 1] < 2.06) & (p[:, 1] > .60) & (np.abs(x) < w * (.30 + .70 * z)) & (p[:, 2] > np.interp(p[:, 1], [.4, 1.2, 1.8, 2.1], [2.08, 2.10, 2.08, 1.98]))
    sk.paint(lambda p, n: chain(p, 0), WHITE, hard=True)
    sk.paint(lambda p, n: chain(p, .026), RED, hard=True)


_EARP = poly2(crom([(0, .02), (.05, .15), (.20, .20), (.36, .15), (.47, 0), (.49, -.20), (.42, -.42), (.30, -.60), (.19, -.68), (.11, -.58), (.05, -.38), (0, -.18)], 4, True))


def _elephant_dress(fig, body, sk, legs, coarse=False):
    q_ = 1.7 if coarse else 1.0         # thin parts are thickened for the distant model
    cl = fig.layer('cloth', CLOTH, 1.0)
    zz = np.array([-1.42, -1.22, -.78, -.20, .35, .80, 1.0]); ww = np.array([.36, .55, .74, .82, .79, .67, .60])
    z0, z1, yb = -1.30, .74, .93

    def hem(p):
        return yb + .035 * np.abs(np.cos(p[:, 2] * PI / .17)) + .10 * step(.50, .74, p[:, 2]) + .10 * step(-1.0, -1.3, p[:, 2])

    def fn(p):
        x = np.abs(p[:, 0]); y, z = p[:, 1], p[:, 2]
        fold = np.cos(z * 2 * PI / .205 + .7 * np.sin(z * 3)) * .5 + .5
        a = body(p) - F(.036) - .006 * wob(p, 6)
        X = np.interp(z, zz, ww).astype(F) + .034 + (.045 + .10 * step(-.7, -1.3, z) + .05 * step(.4, .74, z)) * step(1.80, 1.35, y) + .022 * fold * step(1.65, 1.1, y)
        b = np.maximum(np.abs(x - X) - F(.014), y - 1.74)
        d = smin(a, b * F(.95), .07)
        r = np.maximum(np.maximum(z0 - z, z - z1), hem(p) - y)
        inner = np.where(y < 1.72, X - .02 - x, -1)
        return smax(smax(d, r, .012), np.minimum(inner, .2), .01)
    cl.add(Prim(fn, (-1.02, yb - .02, z0 - .02), (1.02, 2.76, z1 + .02)))

    def band(p, a, b):
        e = np.minimum(np.minimum(p[:, 2] - z0, z1 - p[:, 2]), np.where(p[:, 1] < 1.8, p[:, 1] - hem(p), 9))
        return (e > a) & (e < b)

    def buti(p):
        # small eight-petalled flowers on a staggered lattice, unrolled over the back
        v = np.where(p[:, 1] < 1.75, p[:, 1], 1.75 + (np.arctan2(p[:, 1] - 1.75, np.abs(p[:, 0])) * .82))
        a, b = p[:, 2] / .36, v / .30
        ib = np.round(b); a = a + .5 * (ib % 2)
        du, dv = (a - np.round(a)) * .36, (b - ib) * .30
        r, t = np.sqrt(du * du + dv * dv), np.arctan2(dv, du)
        return (r < .066 + .022 * np.cos(4 * t)) & band(p, .21, 9)
    cl.paint(lambda p, n: buti(p), srgb(236, 190, 84), 0.0, hard=True)
    cl.paint(lambda p, n: band(p, -1, .115), srgb(214, 156, 58), 0.0, hard=True)
    cl.paint(lambda p, n: band(p, .115, .150), srgb(120, 24, 30), 0.0, hard=True)
    g = fig.layer('gold', GOLD, 0, 1.0)
    # little bells on the hem
    zs = np.arange(z0 + .085, z1 - .03, .17)
    for z in ([] if coarse else zs):
        q = A([[0, 0, z]]); y = float(hem(q)[0]) - .022
        X = float(np.interp(z, zz, ww)) + .034 + .045 + .10 * float(step(-.7, -1.3, z)) + .05 * float(step(.4, .74, z)) + .010
        for sx in (1, -1):
            g.add(cyl((sx * X, y - .014, z), .030, .026, .010, r2=.014))
    # neck chain with bells, anklets
    P = []
    for i in range(26):
        a = i / 26 * 2 * PI
        P.append((np.sin(a) * .62, 1.92 + .70 * np.cos(a), 1.04 + .10 * np.cos(a) - .02))
    P, N = project(lambda p: sk(p), P, .030)
    g.add(tube(P, .024 * q_, 3, closed=True))
    for i in range(0 if coarse else 6, 0 if coarse else 21):
        c = P[i] + N[i] * .035 + A([0, -.045, 0])
        big = i in (13,)
        g.add(cyl(c + A([0, -.03 if big else 0, .02 if big else 0]), .085 if big else .040, .075 if big else .038, .014, r2=.036 if big else .018))
    for (x, y, z, r) in ((.435, .40, .755, .200), (.425, .42, -.935, .188)):
        for sx in (1, -1):
            g.add(torus((sx * x, y, z), r, .020 * q_))
            for j in range(0 if coarse else 9):
                a = j / 9 * 2 * PI
                g.add(sphere((sx * x + np.sin(a) * (r + .012), y - .030, z + np.cos(a) * (r + .012)), .020), .006)
    # forehead chain
    P = [(-.33, 2.50, 1.70), (-.20, 2.66, 1.74), (0, 2.70, 1.72), (.20, 2.66, 1.74), (.33, 2.50, 1.70)]
    P, _ = project(lambda p: sk(p), crom(P, 3), .010); g.add(tube(P, .017 * q_, 2))
    # howdah ------------------------------------------------------------------
    y0, zc = 2.66, -.22
    cu = fig.layer('cushion', srgb(150, 36, 40))
    cu.add(box((0, y0 + .015, zc), (.50, .075, .62), .06))
    cu.add(box((0, y0 + .30, zc), (.36, .06, .46), .05))
    hw = fig.layer('howdah', srgb(198, 140, 54), 0, 1.0)
    hw.add(box((0, y0 + .115, zc), (.47, .045, .60), .02))
    hw.add(box((0, y0 + .165, zc), (.43, .025, .56), .012))
    rail = y0 + .46
    for sx in (1, -1):
        hw.add(box((sx * .42, rail, zc), (.022, .022, .54), .012))
        for z in ([] if coarse else np.linspace(-.42, .42, 7)):
            hw.add(cyl((sx * .42, y0 + .32, zc + z), .015, .13, .004), .012)
            hw.add(sphere((sx * .42, y0 + .32, zc + z), .024), .012)
    for sz in (1, -1):
        hw.add(box((0, rail - (.0 if sz < 0 else .10), zc + sz * .54), (.42, .022, .022), .012))
        for x in ([] if coarse else np.linspace(-.30, .30, 5)):
            hw.add(cyl((x, y0 + .27 + (.05 if sz < 0 else 0), zc + sz * .54), .015, .10 + (.05 if sz < 0 else 0), .004), .012)
    top = y0 + 1.28
    for sx in (1, -1):
        for sz in (1, -1):
            x, z = sx * .42, zc + sz * .54
            hw.add(cyl((x, (y0 + .15 + top) / 2, z), .024 * q_, (top - y0 - .15) / 2, .006))
            for yy, r in ((y0 + .22, .042), (y0 + .52, .038), (top - .06, .044)):
                hw.add(ell((x, yy, z), (r, r * .7, r)), .02)
    hw.add(torus((0, top + .005, zc), .52, .022, sx=1.0, sz=1.22, ty=.020))
    hw.add(tube([(0, top + .36, zc), (0, top + .42, zc), (0, top + .47, zc), (0, top + .53, zc), (0, top + .62, zc)], [.040, .055, .024, .036, .006], 6))
    ca = fig.layer('canopy', CLOTH, 1.0)

    def dome(p):
        x, y, z = p[:, 0], p[:, 1] - top, (p[:, 2] - zc) / 1.22
        a = np.arctan2(x, z); r = np.sqrt(x * x + z * z)
        ribs = 1 + .028 * np.abs(np.cos(a * 6))
        yy = np.clip(y / .38, 0, 1)
        R = (.555 * (1 - yy ** 1.9) ** .62 + .030 * step(.25, 0, yy)) * ribs
        d = (r - R) * .72
        d = np.maximum(d, -y)
        hang = -.085 - .035 * np.abs(np.sin(a * 10))
        val = np.maximum(np.maximum(np.abs(r - .565 * ribs - .010 * np.cos(a * 40)) - .012, y - .02), hang - y)
        inner = np.maximum(r - R + .035, y - .02)
        return np.minimum(d, val)
    ca.add(Prim(dome, (-.66, top - .14, zc - .80), (.66, top + .42, zc + .80)))
    ca.paint(lambda p, n: p[:, 1] < top - .055, srgb(214, 156, 58), 0.0, hard=True)
    ca.paint(lambda p, n: (np.abs(p[:, 1] - top - .030) < .018), srgb(120, 24, 30), 0.0, hard=True)


# --------------------------------------------------------------------- horse
def horse(name, coat, mane, hoofc, h=.0052, lods=(20000, 4000, 800)):
    PAD[0] = .14
    fig = Figure(name, h, lods)
    sk = fig.layer('skin', coat)
    body = Layer('body', coat)
    Z = [-.76, -.64, -.46, -.22, .05, .28, .47, .62, .72]
    body.add(loft([(0, y, z) for y, z in zip([1.27, 1.25, 1.23, 1.19, 1.165, 1.17, 1.19, 1.17, 1.15], Z)],
                  [.11, .20, .255, .268, .285, .262, .215, .160, .10], [.14, .26, .315, .285, .285, .335, .35, .26, .15], [.15, .24, .28, .30, .335, .35, .32, .24, .15], front=(0, 1, 0), n=6))
    body.add2(ell((.110, 1.36, -.50), (.140, .17, .25), eul(x=8)), .13)
    body.add2(ell((.095, 1.16, -.68), (.085, .17, .10)), .10)                     # croup
    body.add2(ell((.165, 1.17, .46), (.085, .27, .15), eul(x=24)), .09)                    # shoulder blade
    body.add2(ell((.085, 1.10, .66), (.085, .12, .08)), .06)                                # breast
    body.add(ell((0, 1.48, .38), (.050, .085, .20), eul(x=6)), .08)                        # withers
    body.sub(tube([(0, 1.62, -.66), (0, 1.635, -.45), (0, 1.60, -.25)], .012, 4), .05)
    sk.add(body.prim((-.42, .72, -.95), (.42, 1.68, .90)))
    # neck
    nk = [(0, 1.24, .45), (0, 1.46, .635), (0, 1.70, .760), (0, 1.905, .850), (0, 2.020, .985)]
    neck = loft(nk, [.155, .112, .082, .070, .066], [.27, .215, .168, .140, .095], [.25, .190, .145, .118, .095], front='-yz', n=7)
    sk.add(neck, .10)
    # head: dorsal side is the frame front
    H = [(0, 2.015, 1.045), (0, 1.915, 1.130), (0, 1.79, 1.225), (0, 1.68, 1.310), (0, 1.60, 1.372)]
    hd = Layer('head', coat)
    hd.add(loft(H, [.070, .086, .066, .050, .050], [.070, .078, .062, .050, .044], [.085, .105, .076, .056, .050], front='yz', n=6, sq=2.3))
    hd.add2(ell((.050, 1.845, 1.085), (.036, .100, .085), eul(x=-20)), .035)                 # jowl
    hd.add2(ell((.062, 1.935, 1.175), (.030, .032, .034)), .025)                             # brow
    hd.add2(tube([(.058, 1.86, 1.205), (.054, 1.78, 1.265), (.045, 1.71, 1.315)], [.010, .011, .007], 4), .025)   # facial crest
    hd.add(ell((0, 1.605, 1.375), (.045, .042, .046)), .03)
    hd.add2(ell((.030, 1.620, 1.415), (.022, .028, .022)), .018)
    hd.sub2(ell((.040, 1.617, 1.434), (.010, .018, .012), eul(x=-30, y=20)), .006)
    hd.add(ell((0, 1.558, 1.352), (.030, .024, .034)), .02)
    hd.sub2(tube([(.052, 1.605, 1.325), (.050, 1.585, 1.362), (.028, 1.574, 1.402), (0, 1.574, 1.415)], .0045, 5), .006)
    hd.sub2(ell((.088, 1.912, 1.180), (.016, .022, .026)), .012)
    hd.add2(ell((.0715, 1.910, 1.176), (.0175, .0195, .0215)), .004)
    for sx in (1, -1):
        e = Layer('e', coat)
        e.add(tube([(0, 0, 0), (.010, .055, .004), (.004, .115, .008), (-.018, .165, .016)], [.024, .026, .017, .004], 5))
        e.sub(tube([(.004, .015, .026), (.014, .060, .030), (.006, .115, .024)], [.012, .016, .008], 5), .008)
        pr = xf(e.prim((-.06, -.03, -.04), (.06, .19, .06)), eul(y=18, z=-10), (.046, 2.055, 1.020))
        hd.add(pr if sx > 0 else mir(pr), .02)
    RH, c0, c1 = rot('x', 11), A([0, 2.0, 1.02]), A([0, 2.030, 1.005])
    hsc = F(1.07)
    hw = lambda q: ((A(q) - c0) * hsc) @ RH.T + c1
    hi_ = lambda p: ((p - c1) @ RH) / hsc + c0
    sk.add(xf(xf(hd.prim((-.13, 1.50, .92), (.13, 2.26, 1.48)), None, -c0), RH, c1, float(hsc)), .035)
    # legs
    legs = []
    for sd, fr in ((1, 1), (-1, 1), (1, 0), (-1, 0)):
        L = Layer('leg', coat)
        if fr:
            x = .135
            P = [(x + .01, 1.02, .44), (x + .008, .86, .455), (x, .66, .468), (x, .505, .474), (x, .44, .466), (x, .30, .460), (x, .185, .458), (x, .115, .490), (x, .068, .520)]
            L.add(loft(P, [.090, .072, .050, .046, .033, .0285, .036, .031, .040], [.105, .080, .054, .050, .034, .031, .038, .033, .044], [.115, .092, .056, .047, .042, .038, .046, .033, .040], n=5))
            hf = (x, .034, .532)
        else:
            x = .140
            P = [(x + .02, 1.18, -.50), (x + .02, .98, -.44), (x + .010, .80, -.50), (x, .655, -.600), (x, .555, -.655), (x, .45, -.650), (x, .31, -.640), (x, .190, -.632), (x, .118, -.600), (x, .068, -.572)]
            L.add(loft(P, [.125, .115, .082, .050, .043, .035, .031, .038, .032, .040], [.24, .185, .115, .056, .050, .038, .034, .040, .034, .044], [.24, .20, .115, .066, .052, .046, .041, .048, .034, .040], n=5))
            L.add(cone((x, .60, -.705), (x, .54, -.690), .021, .026), .03)
            hf = (x, .034, -.560)
        L.add(cyl(hf, .057, .040, .010, eul(x=0), r2=.043), .008)
        L.add(cone((hf[0], .030, hf[2] - .030), (hf[0], .066, hf[2] - .036), .030, .026), .01)
        pr = L.prim(np.array(P).min(0) - [.16, .1, .28], np.array(P).max(0) + [.16, .3, .28])
        if sd < 0:
            pr = mir(pr)
        legs.append(Layer('l', coat).add(pr)); sk.add(pr, .07)
    white = coat.mean() > .3
    sk.paint(lambda p, n: p[:, 1] < .076, hoofc, hard=True)
    muz = srgb(150, 128, 124) if white else coat * F(.55)
    H_ = lambda f_: (lambda p, n: f_(hi_(p)))
    sk.paint(H_(lambda p: .85 * step(1.685, 1.60, p[:, 1] - .35 * (p[:, 2] - 1.37)) * (p[:, 2] > 1.2)), muz)
    sk.paint(H_(lambda p: .55 * np.exp(-(((np.abs(p[:, 0]) - .082) / .03) ** 2 + ((p[:, 1] - 1.912) / .028) ** 2 + ((p[:, 2] - 1.178) / .034) ** 2))), coat * F(.35))
    sk.paint(H_(lambda p: (((p[:, 1] - 1.9085) / .0145) ** 2 + ((p[:, 2] - 1.179) / .0190) ** 2 < 1) & (np.abs(p[:, 0]) > .072)), srgb(22, 15, 13), hard=True)
    if white:
        sk.paint(lambda p, n: .30 * step(-.1, 1.0, wob(p, 4)) + .35 * step(.55, .1, p[:, 1]), srgb(206, 198, 190))
    else:
        sk.paint(lambda p, n: .5 * step(-.2, 1.0, wob(p, 4)), srgb(48, 58, 88))
        sk.paint(lambda p, n: .5 * step(.5, .1, p[:, 1]), coat * F(.5))
    # mane on both sides of the crest, mostly to the right; forelock; tail
    mn = fig.layer('mane', mane)
    M = Layer('m', mane)
    nsk = Prim(sk.__call__, (-.3, 1.2, .2), (.3, 2.3, 1.5))
    # the crest: walk down onto the neck from above and behind
    ray = crom([(0, 1.62, .36), (0, 1.76, .46), (0, 1.97, .54), (0, 2.15, .66), (0, 2.23, .86), (0, 2.16, 1.00)], 6)
    crest, cn = project(nsk, ray, -.004)
    crest[:, 0] = 0
    K = 24
    for i in range(K):
        t = i / (K - 1)
        j = int(round(t * (len(crest) - 1)))
        c = crest[j]
        l = .21 + .15 * np.sin(PI * min(1, t * 1.1)) + .025 * np.sin(i * 2.4)
        lean = -.060 + .022 * np.sin(i * 1.7)
        for sx, f_ in ((-1, 1.0), (1, .55)):
            pts = np.array([c + A([0, .010, 0]), c + A([sx * .050, -.022, .012]), c + A([sx * .11, -.35 * l * f_ - .02, .020 + lean * .4]), c + A([sx * .12, -.70 * l * f_ - .02, .015 + lean * .8]), c + A([sx * .12, -l * f_ - .02, lean * 1.2])])
            q, _ = project(nsk, pts[1:], .013)
            pts[1:] = q
            M.add(tube(pts, [.017, .025, .026, .021, .004], 4), .016)
    M.add(tube(crest + A([0, .008, 0]), .021, 2), .02)
    fc, _ = project(nsk, hw([(0, 2.10, 1.03), (0, 2.03, 1.12), (0, 1.95, 1.18), (0, 1.88, 1.235)]), .010)
    for i in range(5):
        x = (i - 2) * .015
        M.add(tube([fc[0] + A([x * .5, 0, 0]), fc[1] + A([x, 0, 0]), fc[2] + A([x * 1.3, 0, 0]), fc[3] + A([x * 1.5, -.012 * (i % 2), 0])], [.014, .017, .014, .003], 4), .008)
    Mp = M.prim((-.24, 1.25, .38), (.24, 2.16, 1.26))
    mn.add(Prim(lambda p: Mp.fn(p) - .0028 * np.cos((p[:, 2] * 1.0 + .35 * p[:, 1]) * 260), Mp.lo, Mp.hi))
    tp = [(0, 1.42, -.72), (0, 1.465, -.82), (0, 1.38, -.925), (0, 1.12, -.965), (0, .80, -.950), (0, .52, -.925), (0, .34, -.905)]
    tl = loft(tp, [.030, .038, .056, .078, .082, .062, .012], [.032, .040, .055, .070, .072, .055, .012], n=7, front='yz',
              disp=lambda u, th, p: .010 * np.cos(7 * th + 5 * np.sin(u * 6)) * step(.1, .4, u) + .004 * np.cos(17 * th + 9 * u), dmax=.016)
    mn.add(tl)
    # harness --------------------------------------------------------------
    f = sk.__call__
    g = fig.layer('gold', GOLD, 0, 1.0)
    cl = fig.layer('cloth', CLOTH, 1.0)

    def hem(p):
        return .865 + .022 * np.abs(np.cos(p[:, 2] * PI / .10)) + .5 * (p[:, 2] + .10) ** 2

    def cloth(p):
        a = body(p) - F(.016) - .0025 * np.cos(p[:, 2] * 40 + 3 * np.sin(p[:, 1] * 9)) * step(1.35, 1.0, p[:, 1])
        r = np.maximum(np.maximum(-.42 - p[:, 2], p[:, 2] - .27), hem(p) - p[:, 1])
        return smax(a, r, .006)
    cl.add(Prim(cloth, (-.36, .82, -.45), (.36, 1.62, .30)))

    def band(p, a, b):
        e = np.minimum(np.minimum(p[:, 2] + .42, .27 - p[:, 2]), p[:, 1] - hem(p))
        return (e > a) & (e < b)
    cl.paint(lambda p, n: band(p, -1, .042), srgb(214, 156, 58), 0.0, hard=True)
    cl.paint(lambda p, n: band(p, .042, .058), srgb(120, 24, 30), 0.0, hard=True)

    def buti(p):
        v = p[:, 1] + .0 * p[:, 0]
        a, b = p[:, 2] / .20, v / .15
        ib = np.round(b); a = a + .5 * (ib % 2)
        du, dv = (a - np.round(a)) * .20, (b - ib) * .15
        return (np.sqrt(du * du + dv * dv) < .027 + .009 * np.cos(4 * np.arctan2(dv, du))) & band(p, .095, 9) & (p[:, 1] < 1.36)
    cl.paint(lambda p, n: buti(p), srgb(236, 190, 84), 0.0, hard=True)
    sd = fig.layer('saddle', srgb(140, 34, 38))
    sd.add(loft([(0, 1.475, -.24), (0, 1.468, -.05), (0, 1.505, .16)], [.15, .165, .13], [.040, .030, .042], [.10, .11, .10], front=(0, 1, 0), n=5), 0)
    g.add(torus((0, 1.40, -.05), .30, .010, eul(x=0), sx=.01) if False else tube(project(lambda p: body(p), [(np.sin(a) * .34, 1.17 + .36 * np.cos(a), .16) for a in np.linspace(0, 2 * PI, 25)[:-1]], .020)[0], .012, 3, closed=True))

    def belt(pts, r, off, closed=False, lay=g, n=3):
        P, N = project(f, crom(pts, 3, closed), off)
        lay.add(tube(P, r, n, closed=closed)); return P, N
    # breast strap with pendants, crupper
    P, N = belt([(.27, 1.20, .24), (.24, 1.20, .52), (.13, 1.19, .74), (0, 1.17, .80), (-.13, 1.19, .74), (-.24, 1.20, .52), (-.27, 1.20, .24)], .013, .008)
    for i in range(3, len(P) - 3, 2):
        g.add(ell(P[i] + N[i] * .012 + A([0, -.030, 0]), (.012, .020, .012)), .004)
    belt([(.22, 1.40, -.40), (.21, 1.34, -.60), (.13, 1.30, -.76), (0, 1.29, -.81), (-.13, 1.30, -.76), (-.21, 1.34, -.60), (-.22, 1.40, -.40)], .010, .007)
    # neck collar with bells
    P, N = belt([(np.sin(a) * .15, 1.48 + .19 * np.cos(a) , .70 - .15 * np.cos(a)) for a in np.linspace(0, 2 * PI, 17)[:-1]], .013, .010, True)
    for i in range(0, len(P), 3):
        if P[i][1] < 1.52:
            g.add(ell(P[i] + N[i] * .014 + A([0, -.024, 0]), (.015, .019, .015)), .004)
    # bridle
    hb = lambda pts, r, off, closed=False: belt([tuple(q) for q in hw(pts)], r, off, closed)
    hb([(np.sin(a) * .06, 1.715 + .045 * np.cos(a), 1.285 + .055 * np.cos(a)) for a in np.linspace(0, 2 * PI, 13)[:-1]], .0070, .004, True)
    for sx in (1, -1):
        hb([(0, 1.985, 1.155), (sx * .062, 1.968, 1.120), (sx * .078, 1.955, 1.068)], .0070, .004)
        hb([(sx * .055, 2.045, 1.000), (sx * .080, 1.955, 1.066), (sx * .080, 1.86, 1.130), (sx * .066, 1.74, 1.245)], .0070, .004)
        g.add(sphere(project(f, hw([(sx * .082, 1.955, 1.066)]), .004)[0][0], .014))
    g.add(ell(project(f, hw([(0, 1.955, 1.180)]), .003)[0][0], (.017, .024, .012), eul(x=-30)))
    g.add(ell(fc[0] + A([0, .012, 0]), (.022, .020, .022)))
    for z, y in ((.459, .235), (-.636, .245)):
        g.add2(torus((.135 if z > 0 else .140, y, z), .046, .008))
    fig.detail = lambda p: 1 + 1.8 * step(.95, 1.05, p[:, 2]) + .35 * step(.45, .3, p[:, 1]) - .35 * (np.abs(p[:, 1] - 1.2) < .3) * (np.abs(p[:, 2]) < .4) * 0
    bl = Layer('b', coat).add(body.prim((-.42, .72, -.95), (.42, 1.68, .90)))

    def headw(p):
        # everything ahead of the neck root, mane included
        s = (p[:, 2] - .56) * .62 + (p[:, 1] - 1.36) * .78
        return step(.0, .36, s) * (p[:, 2] > .30) * (p[:, 1] > 1.18), 1.36, .56

    def tailw(p):
        return (p[:, 2] < -.72) * (np.abs(p[:, 0]) < .12) * step(-.755, -.83, p[:, 2]) * step(1.47, 1.20, p[:, 1]), 1.43, -.76
    part_limbs(fig, bl, legs, [(1.02, .45)] * 2 + [(1.08, -.48)] * 2, [(.90, .62, .5)] * 2 + [(.94, .62, .5)] * 2, headw, tailw, None, extra=_body_layers(fig, ('cloth', 'saddle')))
    return fig


# --------------------------------------------------------------------- cattle
def cow(name, calf=False, h=.0048, lods=(18000, 3600, 750)):
    PAD[0] = .14
    fig = Figure(name, h, lods)
    coat = srgb(226, 218, 204) if not calf else srgb(214, 190, 160)
    dark = srgb(150, 138, 128) if not calf else srgb(168, 134, 104)
    sk = fig.layer('skin', coat)
    body = Layer('body', coat)
    Z = [-.74, -.62, -.42, -.12, .20, .44, .60, .70]
    s = 1.0
    body.add(loft([(0, y, z) for y, z in zip([1.10, 1.08, 1.05, 1.00, .985, 1.01, 1.02, 1.00], Z)], np.array([.12, .215, .255, .300, .285, .220, .150, .09]) * (1 if not calf else .82),
                  [.15, .225, .255, .275, .295, .300, .22, .13], np.array([.17, .22, .26, .335, .345, .30, .22, .13]) * (1 if not calf else .82), front=(0, 1, 0), n=6))
    body.add2(ell((.165 if not calf else .125, 1.245, -.44), (.055, .045, .085)), .13)          # hooks
    body.add2(ell((.080, 1.185, -.68), (.045, .060, .055)), .09)          # pins
    body.add2(ell((.155, 1.03, .42), (.090, .25, .15), eul(x=18)), .09)
    body.add(tube([(0, 1.285, -.66), (0, 1.300, -.40), (0, 1.278, -.05), (0, 1.29, .20)], .022, 5), .07)
    if not calf:
        body.add(ell((0, 1.355, .285), (.080, .165, .175), eul(x=-24)), .13)     # hump
        body.add(ell((0, .690, -.37), (.120, .100, .150)), .06)                    # udder
        for sx in (1, -1):
            for z in (-.31, -.43):
                body.add(cone((sx * .060, .62, z), (sx * .064, .555, z + .004), .018, .012), .014)
    else:
        body.add(ell((0, 1.30, .30), (.06, .06, .12)), .08)
    sk.add(body.prim((-.42, .50, -.92), (.42, 1.62, .90)))
    # neck, dewlap
    nk = [(0, 1.10, .44), (0, 1.23, .68), (0, 1.38, .86), (0, 1.50, .985)]
    sk.add(loft(nk, [.155, .108, .084, .076], [.24, .175, .128, .095], [.21, .150, .110, .090], front='-yz', n=6), .08)
    O = [(1.02, 1.34), (.985, 1.22), (.955, 1.06), (.895, .88), (.80, .72), (.67, .605), (.53, .575), (.40, .63), (.32, .74), (.40, .95), (.60, 1.10), (.82, 1.28)]
    if calf:
        O = [(a, b + (.10 if b < 1.0 else 0)) for a, b in O]
    dl = plate([(-z, y) for z, y in O], .016, eul(y=90), (0, 0, 0), lambda u, v: .012 * np.sin(u * 26 + v * 9) * step(1.05, .75, v), .02, taper=.2)
    sk.add(dl, .055)
    # head
    H = [(0, 1.535, 1.005), (0, 1.475, 1.090), (0, 1.390, 1.180), (0, 1.310, 1.262), (0, 1.262, 1.318)]
    hd = Layer('head', coat)
    k = 1.0 if not calf else 1.06
    hd.add(loft(H, np.array([.090, .104, .082, .068, .066]) * k, [.074, .078, .064, .054, .046], [.082, .104, .090, .068, .054], front='yz', n=6, sq=2.35))
    hd.add2(ell((.052, 1.41, 1.075), (.034, .080, .075), eul(x=-25)), .035)
    hd.add2(ell((.086, 1.508, 1.100), (.028, .026, .036)), .022)
    hd.add(ell((0, 1.262, 1.325), (.068, .046, .042)), .025)
    hd.sub2(ell((.040, 1.280, 1.364), (.013, .012, .013), eul(z=30)), .006)
    hd.sub2(tube([(.076, 1.292, 1.245), (.070, 1.254, 1.295), (.038, 1.232, 1.345), (0, 1.230, 1.358)], .0050, 5), .006)
    hd.add2(ell((.089, 1.470, 1.112), (.0245, .0260, .0320)), .006)
    hd.add(ell((0, 1.575, 1.030), (.060, .032, .040)), .03)                # poll
    sk.add(hd.prim((-.14, 1.16, .90), (.14, 1.64, 1.46)), .045)
    ez = Layer('e', coat)
    ez.add(plate([(0, .030), (.07, .056), (.15, .052), (.225, .010), (.245, -.018), (.19, -.050), (.10, -.056), (.03, -.040)], .0085, None, (0, 0, 0), lambda u, v: 5.0 * v * v + .04 * np.sin(u * 9), .05, taper=.3))
    Re = basis((.86, -.44, -.18), (.30, .55, .30))
    ep = xf(ez.prim((-.03, -.10, -.06), (.28, .10, .09)), Re, (.078, 1.530, 1.000), 1.22 if not calf else 1.25)
    sk.add2(ep, .025)
    # legs
    legs = []
    for sd, fr in ((1, 1), (-1, 1), (1, 0), (-1, 0)):
        L = Layer('leg', coat)
        if fr:
            x = .135
            P = [(x + .01, .90, .40), (x + .005, .76, .415), (x, .58, .430), (x, .450, .440), (x, .385, .432), (x, .26, .428), (x, .165, .428), (x, .105, .450), (x, .065, .468)]
            L.add(loft(P, [.090, .072, .050, .049, .036, .032, .040, .036, .042], [.105, .078, .055, .052, .037, .033, .041, .038, .046], [.110, .088, .056, .049, .042, .038, .046, .037, .040], n=5))
            hf = (x, .032, .478)
        else:
            x = .140
            P = [(x + .02, 1.02, -.50), (x + .02, .86, -.46), (x + .010, .70, -.52), (x, .585, -.600), (x, .500, -.640), (x, .40, -.632), (x, .27, -.622), (x, .170, -.614), (x, .108, -.590), (x, .065, -.570)]
            L.add(loft(P, [.120, .108, .078, .050, .045, .037, .033, .041, .036, .042], [.21, .165, .105, .056, .050, .040, .036, .042, .038, .046], [.21, .180, .110, .066, .052, .046, .040, .048, .037, .040], n=5))
            L.add(cone((x, .545, -.690), (x, .49, -.672), .020, .025), .03)
            hf = (x, .032, -.558)
        for q in (1, -1):
            L.add(cone((hf[0] + q * .023, .024, hf[2] + .020), (hf[0] + q * .021, .056, hf[2] - .012), .024, .021), .004)
            L.add(cone((hf[0] + q * .023, .022, hf[2] - .024), (hf[0] + q * .020, .056, hf[2] - .024), .022, .020), .008)
        L.sub(box((hf[0], .02, hf[2] + .04), (.0035, .045, .05), .001), .004)
        pr = L.prim(np.array(P).min(0) - [.16, .1, .26], np.array(P).max(0) + [.16, .3, .26])
        if sd < 0:
            pr = mir(pr)
        legs.append(Layer('l', coat).add(pr)); sk.add(pr, .07)
    # colour
    sk.paint(lambda p, n: .55 * step(.2, .75, p[:, 2] + .35 * wob(p, 3)) * step(.55, .9, p[:, 1]) * (p[:, 2] < .98) + .25 * step(0, 1, wob(p, 4)), dark if not calf else coat * F(.8))
    sk.paint(lambda p, n: .8 * step(1.355, 1.285, p[:, 1] - .3 * (p[:, 2] - 1.32)) * (p[:, 2] > 1.15), srgb(70, 58, 56) if not calf else srgb(120, 88, 76))
    sk.paint(lambda p, n: .6 * step(.62, .55, p[:, 1]) * (np.abs(p[:, 2] + .37) < .2) * (np.abs(p[:, 0]) < .09) + .30 * step(.80, .70, p[:, 1]) * (np.abs(p[:, 2] + .37) < .17) * (np.abs(p[:, 0]) < .105), srgb(214, 160, 144))
    sk.paint(lambda p, n: .7 * np.exp(-(((np.abs(p[:, 0]) - .105) / .035) ** 2 + ((p[:, 1] - 1.471) / .030) ** 2 + ((p[:, 2] - 1.114) / .046) ** 2)), srgb(60, 48, 44))
    sk.paint(lambda p, n: (((p[:, 1] - 1.4685) / .0165) ** 2 + ((p[:, 2] - 1.117) / .0235) ** 2 < 1) & (np.abs(p[:, 0]) > .085), srgb(20, 14, 12), hard=True)
    hoof = lambda p, n: p[:, 1] < .062
    sk.paint(hoof, SILVER if not calf else srgb(84, 70, 60), None, 1.0 if not calf else 0.0, hard=True)
    # tail
    tl = [(0, 1.23, -.75), (0, 1.20, -.815), (0, 1.00, -.845), (0, .74, -.832), (0, .52, -.822)]
    sk.add(tube(tl, [.034, .026, .018, .014, .012], 6), .03)
    tf = fig.layer('tuft', srgb(52, 42, 38))
    tf.add(loft([(0, .60, -.826), (0, .47, -.820), (0, .34, -.815)], [.013, .034, .006], n=6, disp=lambda u, th, p: .005 * np.cos(7 * th + 4 * u), dmax=.008))
    f = sk.__call__
    if not calf:
        g = fig.layer('gold', GOLD, 0, 1.0)
        hp = [(.050, 1.580, 1.005), (.120, 1.620, .970), (.200, 1.690, .945), (.236, 1.785, .955), (.212, 1.875, .995), (.172, 1.930, 1.035)]
        t = tube(hp, [.038, .037, .033, .027, .018, .006], 7)
        g.add2(Prim(lambda p: t.fn(p) - .0016 * np.cos(p[:, 1] * 330) * step(1.76, 1.62, p[:, 1]), t.lo, t.hi))
        # pearl necklace
        pe = fig.layer('pearl', srgb(238, 230, 216))
        P, N = project(f, crom([(np.sin(a) * .13, 1.30 + .15 * np.cos(a), .76 - .15 * np.cos(a)) for a in np.linspace(0, 2 * PI, 17)[:-1]], 3, True), .010)
        C = crom(P, 2, True); L_ = np.linalg.norm(np.diff(C, axis=0), axis=1).sum()
        pe.add(_beads(P, .0135, int(L_ / .029)))
        g.add(cyl(P[24] + N[24] * .012 + A([0, -.045, 0]), .034, .030, .008, r2=.014))
        # fine cloth on the back
        cl = fig.layer('cloth', CLOTH, 1.0)

        def hem(p):
            return .82 + .012 * np.cos(p[:, 2] * 50)

        def cloth(p):
            a = body(p) - F(.016) - .004 * ridge(p[:, 2] * 42 + 3 * np.sin(p[:, 1] * 7), 1.4) * step(1.25, .95, p[:, 1])
            return smax(a, np.maximum(np.maximum(-.50 - p[:, 2], p[:, 2] - .13), hem(p) - p[:, 1]), .006)
        cl.add(Prim(cloth, (-.38, .79, -.53), (.38, 1.36, .16)))
        bd = lambda p: np.minimum(np.minimum(p[:, 2] + .50, .13 - p[:, 2]), p[:, 1] - hem(p))
        cl.paint(lambda p, n: bd(p) < .040, srgb(214, 156, 58), 0.0, hard=True)
        cl.paint(lambda p, n: (bd(p) > .056) & (bd(p) < .072), srgb(150, 40, 38), 0.0, hard=True)
    # flower garland
    rng = np.random.default_rng(2 if calf else 1)
    P, N = project(f, crom([(np.sin(a) * .15, 1.17 + .22 * np.cos(a) - .05, .66 - .13 * np.cos(a)) for a in np.linspace(0, 2 * PI, 17)[:-1]], 2, True), .020)
    cols = [srgb(226, 120, 140), srgb(246, 240, 224), srgb(206, 52, 40), srgb(86, 122, 56)]
    Ls = [fig.layer('fl%d' % i, c) for i, c in enumerate(cols)]
    C = crom(P, 4, True); C = np.vstack([C, C[:1]])
    cu = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))])
    n = int(cu[-1] / (.034 if not calf else .030))
    r0 = .029 if not calf else .024
    for i in range(n):
        q = np.array([np.interp(i / n * cu[-1], cu, C[:, k_]) for k_ in range(3)])
        Ls[[0, 1, 0, 1, 2, 1, 0, 3][i % 8]].add(ell(q, (r0, r0 * .92, r0) + rng.normal(0, .002, 3)))
    # forehead mark and rope
    fig.detail = lambda p: 1 + 1.8 * step(.90, 1.02, p[:, 2]) + .3 * step(.4, .3, p[:, 1])
    bl = Layer('b', coat).add(body.prim((-.42, .50, -.92), (.42, 1.62, .90)))

    def headw(p):
        s = (p[:, 2] - .70) * .75 + (p[:, 1] - 1.28) * .60
        return step(.0, .28, s) * (p[:, 2] > .5) * (p[:, 1] > 1.0), 1.28, .66

    def tailw(p):
        return (p[:, 2] < -.745) * (np.abs(p[:, 0]) < .07) * step(-.755, -.80, p[:, 2]) * step(1.24, 1.0, p[:, 1]), 1.22, -.775
    part_limbs(fig, bl, legs, [(.92, .41)] * 2 + [(.98, -.50)] * 2, [(.80, .54, .5)] * 4, headw, tailw, None, extra=_body_layers(fig, ('cloth',)))
    if calf:
        scale_fig(fig, (.66, .66, .56))
    return fig


def _beads(P, r, nb):
    from sdf import _nearest as nr
    C = crom(P, 3, True); C = np.vstack([C, C[:1]])
    K = len(C) - 1
    return Prim(lambda p: (lambda sd: np.sqrt(sd[1]) - r * (.55 + .55 * np.abs(np.sin(sd[0] / K * PI * nb))))(nr(p, C)), C.min(0) - r * 1.2, C.max(0) + r * 1.2)


def elephant_royal():
    f = elephant('elephant_royal')
    f.meta['bands'] = (.138, 1e3)       # the far model loses its narrow gold borders
    f.meta['coarse'] = lambda: elephant('elephant_royal', coarse=True)
    return f


def elephant_calf():
    f = elephant('elephant_calf', royal=False, S=.46, lods=(16000, 3000, 700))
    return f


def horse_white():
    return horse('horse_white', srgb(236, 230, 220), srgb(244, 240, 232), srgb(108, 92, 78))


def horse_dark():
    return horse('horse_dark', srgb(34, 40, 62), srgb(18, 19, 28), srgb(40, 36, 36))


def cow_white():
    return cow('cow_white')


def calf():
    return cow('calf', True, lods=(13000, 2800, 600))


FIGURES = dict(elephant_royal=elephant_royal, elephant_calf=elephant_calf, horse_white=horse_white, horse_dark=horse_dark, cow_white=cow_white, calf=calf)
