"""Ancient Indian draped dress built on a Human."""
import numpy as np
from sdf import *
from human import *


def shell(base, th, region, lo, hi, fold=None, k=.004):
    def f(p):
        t = F(th) if fold is None else F(th) + fold(p)
        return smax(base(p) - t, region(p), k)
    return Prim(f, lo, hi)


def dhoti(h, hem=.24, top=None, tint=1.0, color=CLOTH, border=None, pleat=True, flare=1.0, seed=0.0, name='dhoti', web=.40, bw=.032):
    """antariya: cloth wound round each leg, pleats falling in front"""
    J = h.J
    top = top or J['hipy'] + .115
    L = h.fig.layer(name, color, tint)
    b = Layer('b', color)
    hy = J['hipy']
    tors = h.torso
    r = J.get('limb', 1.0)
    lo, hi = (-.30, hy - .16, -.26), (.30, top + .02, .30 + h.belly)
    b.add(shell(tors, .014, lambda p: np.maximum(p[:, 1] - top + .012 * np.cos(p[:, 0] * 8) - .012, hy - .12 - p[:, 1]), lo, hi,
                lambda p: .0055 * ridge((p[:, 1] - .16 * np.abs(p[:, 0]) + .05 * np.cos(p[:, 0] * 9)) * 170 + .5 * wob(p, 9, seed)) * step(top, top - .05, p[:, 1])))
    kn, an = np.array(J['knee']), np.array(J['ankle'])
    ys = np.linspace(hy + .01, hem - .03, 6)
    px = np.interp(-ys, [-hy, -(hy - .2), -kn[1], -an[1]], [J['hipx'], J['hipx'] * 1.06, kn[0] * 1.05, an[0] * 1.12])
    pz = np.interp(-ys, [-hy, -kn[1], -an[1]], [-.004, .004, -.018])
    t = (ys[0] - ys) / (ys[0] - ys[-1])
    leg = lambda y: np.interp(-y, [-hy, -(hy - .2), -kn[1] - .02, -.36, -.12], [.096, .094, .078, .080, .074])
    rr = (leg(ys) + .012 * t ** 2 * flare) * r
    for sd in (1, -1):
        def folds(u, th, p, sd=sd):
            y = p[:, 1]
            c = y + .105 * np.cos(th - sd * .8) * (1 - .4 * u) + .006 * wob(p, 5, seed + sd)
            c = c + .012 * np.sin(c * 23 + seed)
            a = ridge(c * 2 * PI / .068, 2.0) * step(.0, .16, u) * step(.95, .55, u) * (.35 + .65 * step(.55, 1.5, np.abs(th - sd * 1.45))) * (.8 + .35 * np.sin(y * 13 + 2 * th + seed))
            v = ridge(8 * th + 1.4 * np.sin(2 * th + seed) + 3 * u * sd, 1.6)
            return .0085 * a + (.002 + .012 * step(.4, 1.0, u)) * v * step(.3, .8, u)
        b.add(loft(np.stack([px * sd, ys, pz], 1), rr * .98, rr * 1.02, rr * 1.04, n=6, disp=folds, dmax=.024, cap=.12), .035)
    # cloth between the legs
    yw = hem + (hy - hem) * (1 - web) if web < 1 else hem - .03
    b.add(loft([(0, hy - .06, .0), (0, (hy + yw) / 2, .0), (0, yw, -.006)], [.07, .060, .020], [.080, .062, .030], [.085, .070, .034], n=5, cap=.6), .055)
    if pleat:
        fz = .100 + h.belly * .9
        pts = [(0, top - .02, fz + .010), (0, hy - .02, fz + .024), (0, hy - .20, .112), (.004, (hem + hy) / 2 - .10, .104), (.008, hem - .02, .108)]
        b.add(ribbon(pts, (0, 0, 1), [.026, .034, .046, .058, .070], .010, n=6, r=.005,
                     fold=lambda u, x, p: .0075 * np.cos(x * 2 * PI / (.022 + .008 * u) + 1.2 * np.sin(u * 5)) * step(0, .15, u), dmax=.012), .010)

    def hy_(p):       # uneven hem, dipping where the pleats fall
        return hem + .010 * np.sin(np.arctan2(p[:, 0], p[:, 2]) * 4 + seed) - .020 * np.exp(-(p[:, 0] / .05) ** 2) * (p[:, 2] > .06)
    b.sub(expr(lambda p: p[:, 1] - hy_(p), (-.5, -.2, -.5), (.5, hem + .03, .5)), .004)
    L.add(b.prim((-.34, hem - .04, -.30), (.34, top + .03, .34 + h.belly)))
    if border is not None:
        L.paint(lambda p, n: step(bw + .001, bw - .001, p[:, 1] - hy_(p)), border, 0.0, hard=True)
    h.dh_top = top
    return L


def sash(h, y=None, w=.030, color=KUM, tint=0.0, ends=True, th=.027, side=-1, name='sash', long=.34, border=None):
    """waist cloth (katibandha) with a knot and hanging ends"""
    y = y if y is not None else h.dh_top - .035
    L = h.fig.layer(name, color, tint)
    T = h.torso
    b = Layer('b', color)
    b.add(shell(T, th, lambda p: np.abs(p[:, 1] - y - .02 * np.sin(p[:, 0] * 9 + 1) * side) - w, (-.3, y - .1, -.26), (.3, y + .1, .30 + h.belly),
                lambda p: .0035 * np.cos((p[:, 1] - .10 * p[:, 0]) * 2 * PI / .019), .008))
    if ends:
        q, n = project(lambda p: T(p), [(side * .065, y, .14 + h.belly)], .032)
        k = q[0]
        b.add(ell(k, (.024, .020, .016)), .008)
        z = k[2]
        for dx, l in ((-.012, long), (.020, long * .82)):
            b.add(ribbon([k, k + A([dx, -.06, .016]), k + A([dx * 1.8, -l * .5, .020]), k + A([dx * 2.0, -l, .012])], (.15 * side, 0, 1), [.010, .018, .024, .030], .0045,
                         fold=lambda u, x, p: .005 * np.cos(x * 2 * PI / .019 + 2 * u), dmax=.008), .006)
    L.add(b.prim((-.32, y - long - .04, -.28), (.32, y + .12, .36 + h.belly)))
    return L


def shawl(h, pts, w=.075, th=.006, name='uttariya', color=CLOTH, tint=0.0, border=None, off=.014, folds=4, proj=None, base=None, seed=0.0, amp=.0065, n=7, nrm=None, bw=.012, layer=None, over=None, ends=(1, 1)):
    """strip of cloth following body-projected points. pts: list of (x,y,z[,free]); free=1 keeps the point."""
    L = layer or h.fig.layer(name, color, tint)
    base = base or h.fig.field
    P = np.array([q[:3] for q in pts], float)
    fr = np.array([len(q) > 3 and q[3] for q in pts], bool)
    Q, N = project(base, P, off)
    Q = np.where(fr[:, None], P, Q)
    N = N.astype(float)
    skin = over or Prim(h.trunk().__call__, (-.4, .3, -.3), (.4, h.neck[1] + .06, .35))
    if nrm is not None:
        for i, v in nrm.items():
            N[i] = v
    for _ in range(2):
        M = N.copy(); M[1:-1] = .25 * N[:-2] + .5 * N[1:-1] + .25 * N[2:]
        N = M / np.linalg.norm(M, axis=1, keepdims=True)
    W = np.asarray(w, float)
    # lift the path wherever a chord between the control points would sink into the body
    Q = crom(Q, 4).astype(float); N = crom(N, 4).astype(float); N /= np.linalg.norm(N, axis=1, keepdims=True)
    if W.ndim:
        W = crom(W, 4)[:, 0].astype(float)
    n = 2
    for _ in range(3):
        d = base(A(Q))
        push = np.maximum(off - d, 0)
        push = np.maximum(push, np.convolve(np.pad(push, 1, mode='edge'), [.25, .5, .25], 'valid'))
        Q = Q + N * push[:, None]
    wm = float(W.max())
    lam = 2 * wm / folds
    C = crom(Q, n)

    def fold(u, x, p):
        return amp * (.75 + .5 * np.abs(2 * u - 1)) * (np.cos(x * 2 * PI / lam + 1.1 * np.sin(u * 7 + seed)) + .35 * np.cos(x * 4.4 * PI / lam + 3 * u + seed))
    L.add(ribbon(Q, N, W, th, n, fold, amp * 1.6, over=skin), .004)
    if border is not None:
        from sdf import _nearest, _lerp, _frames
        T_, N_, S_ = _frames(C, crom(N, n))
        W_ = np.full(len(C), wm, F) if W.ndim == 0 else crom(W, n)[:, 0]

        def m(p, nn):
            s, _ = _nearest(p, C)
            x = ((p - _lerp(C, s)) * _lerp(S_, s)).sum(1)
            e = step(bw + .001, bw - .001, _lerp(W_, s) - np.abs(x))
            K = len(C) - 1
            seg = np.linalg.norm(np.diff(C, axis=0), axis=1); cu = A(np.concatenate([[0], np.cumsum(seg)]))
            l = _lerp(cu, s)
            return np.maximum(e, np.maximum(ends[0] * step(.031, .029, l), ends[1] * step(.031, .029, cu[-1] - l)))
        L.paint(m, border, 0.0, hard=True)
    return L


def skirt(h, hem=.045, top=None, color=CLOTH, tint=1.0, border=GOLD, flare=1.0, seed=0.0, pleats=True, name='sari', bw=.045):
    """lower drape of a sari / antariya reaching the ankles"""
    J = h.J
    hy = J['hipy']
    top = top or hy + .115
    L = h.fig.layer(name, color, tint)
    b = Layer('b', color)
    ys = np.linspace(top - .005, hem, 7)
    fr = (ys - hem) / (top - hem)
    li = J.get('limb', 1.0)
    rx = np.interp(1 - fr, [0, .13, .28, .55, .8, 1], [.128, .170, .188, .168, .172, .190]) * li * np.where(fr < .5, flare, 1)
    rf = np.interp(1 - fr, [0, .13, .28, .55, .8, 1], [.090, .098, .112, .122, .135, .160]) * li * np.where(fr < .5, flare, 1)
    rb = np.interp(1 - fr, [0, .13, .28, .55, .8, 1], [.086, .118, .142, .122, .130, .155]) * li * np.where(fr < .5, flare, 1)

    def folds(u, th, p):
        x, y = p[:, 0], p[:, 1]
        side = 1 - .75 * np.exp(-(th / .55) ** 2)
        g = ridge(8 * th + 1.8 * np.sin(2 * th + seed) + .9 * np.sin(3 * u + th * 2 + seed), 1.7)
        g2 = ridge(17 * th + 2.0 * np.sin(3 * th + 1 + seed) + 1.5 * u, 1.4)
        a = .020 * step(.22, 1.0, u) * g + .006 * step(.35, 1, u) * g2
        # swags across the thighs from the right hip
        c = y + .30 * x + .10 * np.cos(th * 1.2) + .012 * wob(p, 6, seed)
        sw = ridge(c * 2 * PI / .062, 2) * step(.05, .18, u) * step(.62, .36, u) * step(.2, .8, np.abs(th))
        return a * side + .0060 * sw - .010 * step(.2, 1, u)
    b.add(loft([(0, y, z) for y, z in zip(ys, np.interp(1 - fr, [0, .3, .6, 1], [.006, -.004, .004, .010]))], rx, rf, rb, n=6, disp=folds, dmax=.03, cap=.08))
    hip = h.trunk()
    b.add(shell(hip, .011, lambda p: np.maximum(p[:, 1] - top + .010, hem + .10 - p[:, 1]), (-.26, hem + .10, -.25), (.26, top + .01, .25),
                lambda p: .004 * ridge((p[:, 1] + .30 * p[:, 0]) * 2 * PI / .062, 2)), .02)
    if pleats:
        P = [(.010, top - .012, .098), (.012, hy - .03, .124), (.014, hy - .25, .138), (.016, hem + .22, .148), (.018, hem + .02, .172)]
        b.add(ribbon(P, (0, 0, 1), np.array([.026, .036, .050, .066, .084]) * li, .010, n=6, r=.005,
                     fold=lambda u, x, p: .0085 * np.cos(x * 2 * PI / (.021 + .012 * u) + .8 * np.sin(u * 4)) * step(0, .12, u), dmax=.014), .012)
    b.sub(expr(lambda p: p[:, 1] - hem - .006 * np.sin(np.arctan2(p[:, 0], p[:, 2]) * 5 + seed), (-.6, -.3, -.6), (.6, hem + .02, .6)), .004)
    L.add(b.prim((-.36, hem - .03, -.34), (.36, top + .03, .38)))
    if border is not None:
        L.paint(lambda p, n: step(bw + .001, bw - .001, p[:, 1] - hem - .006 * np.sin(np.arctan2(p[:, 0], p[:, 2]) * 5 + seed)), border, 0.0, hard=True)
    h.dh_top = top
    return L


def bodice(h, color, tint=0.0, y0=None, y1=None, sleeve=False, border=None, th=.007):
    """wrapped breast cloth (stanapatta), back included"""
    J = h.J
    shy = J['sh'][1]
    y1 = y1 or shy - .030
    y0 = y0 or shy - .215
    L = h.fig.layer('bodice', color, tint)
    T = h.torso

    def reg(p):
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        up = y - (y1 + .030 * step(.03, .10, np.abs(x)) - .012 * step(.05, -.05, z))
        return np.maximum(up, y0 - .008 * np.cos(x * 20) - y)
    L.add(shell(T, th, reg, (-.22, y0 - .03, -.2), (.22, y1 + .06, .2),
                lambda p: .0018 * np.cos((p[:, 1] + .25 * np.abs(p[:, 0])) * 2 * PI / .024 + .4 * wob(p, 10)), .003))
    if border is not None:
        L.paint(lambda p, n: np.maximum(1 - step(.010, .014, p[:, 1] - y0 + .008 * np.cos(p[:, 0] * 20)), step(-.014, -.010, reg(p)) * (p[:, 1] > (y0 + y1) / 2)), border, 0.0, hard=True)
    return L


def pallu(h, color=CLOTH, tint=1.0, border=GOLD, side=1, hang=.62, seed=0.0, layer=None, hw=.088):
    """upper end of the sari: across the chest from the right hip, over the left shoulder, hanging behind"""
    J = h.J
    shy = J['sh'][1]
    L = h.fig.layer('pallu', color, tint)
    base = h.fig.field
    lo = h.dh_top - .025
        # centre line from right waist to left shoulder
    ax, ay = -.075 * side, lo - .035
    bx, by = .092 * side, shy + .05
    d = np.array([bx - ax, by - ay]); d /= np.linalg.norm(d)
    pv = np.array([d[1], -d[0]]) * side

    def cv(p):
        return (p[:, 0] - ax) * pv[0] + (p[:, 1] - ay) * pv[1]

    def reg(p):
        t = np.clip(((p[:, 0] - ax) * d[0] + (p[:, 1] - ay) * d[1]) / .42, 0, 1)
        w = hw + .035 * (1 - t) - .022 * step(.6, 1, t)
        r = np.abs(cv(p)) - w
        return np.maximum(np.maximum(np.maximum(r, -.035 - p[:, 2]), lo - .02 - p[:, 1]), p[:, 1] - shy - .066)
    b0 = Layer('b0', color)
    tr = h.trunk()
    b0.ops = [(0, Prim(lambda p: tr(p) - F(.007), (-.3, lo - .1, -.25), (.3, shy + .12, .25)), 0)]
    L.add(shell(b0, .010, reg, (-.24, lo - .04, -.20), (.24, shy + .10, .22),
                lambda p: .0055 * ridge(cv(p) * 2 * PI / .032 + .25 * np.sin(p[:, 1] * 9 + seed), 1.6), .004))
    if border is not None:
        def m(p, n):
            t = np.clip(((p[:, 0] - ax) * d[0] + (p[:, 1] - ay) * d[1]) / .42, 0, 1)
            w = hw + .035 * (1 - t) - .022 * step(.6, 1, t)
            return step(.0175, .0165, w - np.abs(cv(p))) * (p[:, 2] > -.05)
        L.paint(m, border, 0.0, hard=True)
    # hanging end behind
    x0 = .088 * side
    T2 = Layer('h', color)
    pts = [(x0, shy + .050, .055), (x0 * 1.0, shy + .070, -.030), (x0 * 1.0, shy - .02, -.13), (x0 * .98, shy - .16, -.15), (x0 * .95, lo - .075, -.17, 1), (x0 * .92, shy - hang, -.190, 1)]
    shawl(h, pts, [.052, .055, .066, .074, .080, .086], .0055, color=color, tint=tint, border=border, folds=4, seed=seed, base=b0, off=.012,
          nrm={4: (0, 0, -1), 5: (0, 0, -1)}, name='pallu_back', bw=.016, ends=(0, 1))
    return L


def thread(h, color=srgb(244, 238, 220)):
    """sacred thread from left shoulder to right hip"""
    L = h.fig.layer('thread', color)
    b = h.body()
    shy = h.J['sh'][1]
    P = [(.075, shy + .06, -.02), (.070, shy + .02, .08), (.020, shy - .10, .14), (-.050, shy - .22, .14), (-.115, shy - .33, .10), (-.150, shy - .37, .0),
         (-.11, shy - .32, -.10), (-.03, shy - .20, -.13), (.05, shy - .05, -.14), (.078, shy + .04, -.09)]
    Q, _ = project(b, crom(np.array(P), 3, True), .002)
    L.add(tube(Q, .0034, 3, closed=True))
    return L


def cylinder_between(a, b, r, r2=None):
    return cone(a, b, r, r if r2 is None else r2)
