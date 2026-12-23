"""Parametric human: anatomy, face, hands, dress and jewellery as SDF layers."""
import numpy as np
from sdf import *

PI = np.pi
# ------------------------------------------------------------------ palette
SKIN = dict(wheat=srgb(196, 146, 104), brown=srgb(168, 116, 78), deep=srgb(136, 90, 60), dusk=srgb(116, 76, 52), fair=srgb(212, 164, 122))
HAIR = srgb(30, 24, 22)
WHITEHAIR = srgb(226, 220, 208)
CLOTH = srgb(232, 224, 208)       # neutral light base for tinted cloth
IVORY = srgb(238, 230, 212)
GOLD = srgb(226, 172, 74)
KOHL = srgb(28, 20, 18)
LIP = srgb(154, 88, 70)
KUM = srgb(176, 34, 30)
SANDAL = srgb(236, 214, 160)
BRASS = srgb(206, 150, 66)
WOOD = srgb(112, 70, 40)
CLAY = srgb(170, 92, 58)


def lerp3(a, b, t):
    return tuple(np.asarray(a) * (1 - t) + np.asarray(b) * t)


# --------------------------------------------------------------------- head
class Head:
    """Sculptural head in local metres (eye line y=0, ears z=0), then placed."""

    def __init__(s, pos, scale=1.0, R=None, female=False, child=False, old=False, skin=SKIN['brown'], beard=None,
                 tilak=None, lips=None):
        s.t, s.s, s.R = A(pos), scale, (np.eye(3, dtype=F) if R is None else A(R))
        s.female, s.child, s.old = female, child, old
        s.skin = skin
        s.tilak, s.lips = tilak, (LIP if lips is None else lips)
        L = s.sk = Layer('head', skin)
        jw = 0.92 if female else 1.0
        if child:
            jw = 0.93
        cr = 1.0 if not child else 1.04
        L.add(ell((0, .030 * cr, -.012), (.0745, .086 * cr, .095)))
        L.add(ell((0, -.022, .022), (.060 * jw, .080, .066)), .03)
        # jaw line
        L.add2(cone((.050 * jw, -.050, .004), (.017 * jw, -.094, .062), .017, .0165), .026)
        L.add(ell((0, -.0965, .0665), (.0175 * jw, .0135, .0145)), .018)          # chin
        L.add2(ell((.0415 * jw, -.026, .052), (.021, .017, .021)), .022)          # cheekbone
        L.add2(ell((.031 * jw, -.054, .054), (.022, .024, .021)), .024)           # cheek
        L.add(ell((0, .046, .058), (.045, .034, .030)), .03)                      # forehead
        # brow ridge, arched
        L.add2(tube([(.010, .0135, .0855), (.024, .0205, .0840), (.040, .0205, .0745), (.053, .0120, .058)],
                    [.0052, .0062, .0058, .0045], 5), .010)
        # sockets
        L.sub2(ell((.0305, .0010, .0935), (.0205, .0115, .0150)), .010)
        # lids: full, lowered (as in Gupta sculpture)
        lid = ell((.0308, -.0012, .0652), (.0185, .0128, .0162), eul(y=12))
        L.add2(lid, .0035)
        lower = tube([(.0140, -.0062, .0765), (.022, -.0108, .0790), (.031, -.0120, .0782), (.0460, -.0062, .0660)],
                     [.0016, .0024, .0024, .0014], 4)
        L.sub2(tube([(.0135, -.0050, .0790), (.022, -.0086, .0825), (.031, -.0096, .0822), (.041, -.0072, .0755), (.0490, -.0020, .0665)],
                    [.0010, .0013, .0013, .0012, .0008], 4), .0015)
        L.add2(lower, .004)
        # nose
        L.add(tube([(0, .014, .0825), (0, -.004, .0880), (0, -.022, .0965), (0, -.0335, .1015)],
                   [.0068, .0066, .0076, .0092], 5), .010)
        L.add(ell((0, -.0350, .1000), (.0088, .0078, .0092)), .006)
        L.add2(ell((.0112, -.0378, .0900), (.0066, .0066, .0095)), .0055)
        L.sub2(ell((.0058, -.0446, .0945), (.0034, .0030, .0052)), .003)
        # mouth mound, lips
        L.add(ell((0, -.0630, .0710), (.0265, .0175, .0150)), .014)
        w = 1.0 if not child else .88
        full = 1.04 if female else 1.0
        L.add2(tube([(0, -.0588, .0868), (.0060, -.0574, .0866), (.0150, -.0596, .0826), (.0250 * w, -.0624, .0745)],
                    [.0036 * full, .0040 * full, .0032 * full, .0013], 4), .0035)
        L.add(tube([(-.0210 * w, -.0640, .0762), (-.011, -.0682, .0824), (0, -.0694, .0844), (.011, -.0682, .0824), (.0210 * w, -.0640, .0762)],
                   [.0014, .0040 * full, .0050 * full, .0040 * full, .0014], 4), .0035)
        L.sub(tube([(-.0262 * w, -.0614, .0755), (-.012, -.0636, .0850), (0, -.0632, .0882), (.012, -.0636, .0850), (.0262 * w, -.0614, .0755)], .0012, 4), .0022)
        L.sub(ell((0, -.0500, .0925), (.0028, .0060, .0026)), .004)               # philtrum
        if old:
            L.sub2(tube([(.0150, -.036, .0880), (.0245, -.048, .0800), (.0280, -.060, .0720)], .0014, 4), .006)
            L.sub2(ell((.058, -.050, .052), (.011, .018, .014)), .025)
            L.sub(tube([(-.03, .056, .0855), (0, .058, .0905), (.03, .056, .0855)], .0010, 4), .005)
        # ears with long lobes
        e = Layer('ear', skin)
        e.add(ell((0, 0, 0), (.0070, .0300, .0175)))
        e.sub(ell((.0085, .004, .002), (.0062, .0185, .0095)), .004)
        e.add(ell((-.001, -.0300, .0045), (.0052, .0140, .0080)), .006)
        ep = xf(e.prim((-.02, -.05, -.03), (.02, .035, .03)), eul(y=-22, z=-6, x=-8), (.0765 if not child else .0775, -.008, -.006))
        L.add2(ep, .007)
        s.prim = xf(L.prim((-.10, -.125, -.12), (.10, .13, .125)), s.R, s.t, s.s)

    def loc(s, p):
        return ((p - s.t) @ s.R) / F(s.s)

    def w(s, q):
        """local -> world point"""
        return A(np.asarray(q)) * s.s @ s.R.T + s.t

    def place(s, prim):
        return xf(prim, s.R, s.t, s.s)

    def paint(s, layer, hair=HAIR, brows=True):
        """features painted on the skin layer"""
        def curve_mask(pts, r, soft, front=True):
            C = crom(pts, 6)
            R = crom(np.asarray(r, float), 6)[:, 0]

            def f(p, n):
                q = s.loc(p)
                m = (np.abs(q[:, 0]) < .09) & (q[:, 1] > -.12) & (q[:, 1] < .12) & (q[:, 2] > .02)
                out = np.zeros(len(p), F)
                if m.any():
                    a = q[m].copy(); a[:, 0] = np.abs(a[:, 0]); a[:, 2] *= F(.30)      # drawn mostly in projection
                    k, d2 = _near(a, C * A([1, 1, .30]))
                    out[m] = 1 - step(0, soft, np.sqrt(d2) - _lp(R, k))
                return out
            return f
        from sdf import _nearest as _near, _lerp as _lp
        warm = np.clip(s.skin * A([1.10, .86, .80]), 0, 1)
        layer.paint(lambda p, n: .55 * np.exp(-((np.abs(s.loc(p)[:, 0]) - .036) ** 2 + (s.loc(p)[:, 1] + .036) ** 2) / .018 ** 2) * (s.loc(p)[:, 2] > .03), warm)
        # shadowed sockets
        layer.paint(lambda p, n: .35 * np.exp(-(((np.abs(s.loc(p)[:, 0]) - .031) / .022) ** 2 + ((s.loc(p)[:, 1] - .005) / .011) ** 2)) * (s.loc(p)[:, 2] > .04), s.skin * F(.55))
        # lips
        kk = .88 if s.child else 1.0
        up = curve_mask([(0, -.0590, .0880), (.007, -.0580, .0880), (.0150, -.0602, .0840), (.0238 * kk, -.0626, .0757)], [.0033, .0037, .0028, .0008], .0016)
        lo = curve_mask([(0, -.0692, .0880), (.011, -.0680, .0855), (.0205 * kk, -.0642, .0780)], [.0046, .0038, .0010], .0016)
        layer.paint(up, s.lips, hard=True); layer.paint(lo, s.lips * F(1.15), hard=True)
        layer.paint(curve_mask([(0, -.0633, .0880), (.012, -.0637, .0850), (.0250 * kk, -.0617, .0760)], [.0007, .0007, .0005], .0012), s.lips * F(.35))
        # kohl along the lash line of the lowered lid
        layer.paint(curve_mask([(.0130, -.0045, .0770), (.021, -.0080, .0800), (.031, -.0090, .0798), (.041, -.0064, .0735), (.0510, -.0010, .064)],
                               [.0010, .0017, .0020, .0017, .0008], .0020), KOHL, hard=True)
        if brows:
            b = [.0019, .0030, .0027, .0009] if s.female or s.child else [.0024, .0036, .0032, .0012]
            layer.paint(curve_mask([(.0105, .0175, .0900), (.024, .0225, .0880), (.040, .0215, .0785), (.0555, .0125, .058)], b, .0022), hair * F(.75) + s.skin * F(.18), hard=True)
        if s.tilak == 'urdhva':       # two upright lines joined at the nose bridge
            layer.paint(curve_mask([(.0050, .058, .094), (.0052, .035, .093), (.0040, .014, .092), (.0004, .002, .093)], [.0019] * 4, .0016), SANDAL, hard=True)
            layer.paint(curve_mask([(0, .002, .092), (0, -.010, .096)], [.0036, .0020], .0016), SANDAL, hard=True)
        elif s.tilak == 'bindi':
            layer.paint(curve_mask([(0, .0275, .094), (0, .0285, .094)], [.0060, .0060], .0015), KUM, hard=True)
        elif s.tilak == 'line':
            layer.paint(curve_mask([(0, .030, .094), (0, .046, .094)], [.0030, .0014], .0015), KUM, hard=True)


# --------------------------------------------------------------------- hand
def hand(W, D, N, side, s=1.0, curl=(12, 18, 14), spread=0.0, thumb=(0, 0), grip=False):
    """W wrist, D finger direction, N back-of-hand normal, side +1 left / -1 right.
    curl: degrees at the three finger joints. returns Layer-like Prim"""
    D = np.asarray(D, float); D /= np.linalg.norm(D)
    N = np.asarray(N, float); N = N - (N @ D) * D; N /= np.linalg.norm(N)
    X = np.cross(D, N)
    R = A(np.stack([X, D, N], 1))
    L = Layer('hand', SKIN['brown'])
    L.add(ell((0, .044, .000), (.0400, .056, .0165)))
    L.add(ell((side * .024, .032, -.008), (.017, .032, .014)), .012)       # thenar
    L.add(ell((-side * .024, .036, -.007), (.014, .036, .012)), .012)
    xs = [.0285, .0098, -.0090, -.0270]
    ln = [.071, .079, .073, .058]
    y0 = [.083, .088, .085, .076]
    for i in range(4):
        x = side * xs[i]
        ang = np.radians(np.cumsum(curl) * (1 + .06 * i))
        spr = side * (1.5 - i) * np.radians(2.5 + spread)
        p = np.array([x, y0[i] - .012, .001])
        pts = [p]
        seg = [ln[i] * .50 + .012, ln[i] * .29, ln[i] * .21]
        for a, l in zip(ang, seg):
            d = np.array([np.sin(spr), np.cos(a), -np.sin(a)]); d /= np.linalg.norm(d)
            p = p + d * l
            pts.append(p)
        L.add(tube(pts, [.0088, .0084, .0074, .0062], 3), .0055)
    ta, tb = np.radians(thumb[0]), np.radians(thumb[1])
    b0 = np.array([side * .026, .018, -.006])
    d1 = np.array([side * np.sin(.72 - ta), np.cos(.72 - ta), -.25 - np.sin(tb)]); d1 /= np.linalg.norm(d1)
    d2 = np.array([side * np.sin(.32 - ta), np.cos(.32 - ta), -.25 - 1.5 * np.sin(tb)]); d2 /= np.linalg.norm(d2)
    b1 = b0 + d1 * .040; b2 = b1 + d2 * .032; b3 = b2 + d2 * .022
    L.add(tube([b0, b1, b2, b3], [.0125, .0108, .0094, .0072], 3), .010)
    return xf(L.prim((-.09, -.03, -.12), (.09, .20, .05)), R, W, s)


def foot(x, y0, z, side, s=1.0, turn=6):
    """bare foot, ankle above (x, *, z)"""
    L = Layer('foot', SKIN['brown'])
    L.add(loft([(0, .040, -.055), (0, .036, -.020), (.003, .034, .040), (.006, .024, .100), (.008, .017, .145)],
               [.030, .031, .036, .046, .042], [.040, .037, .034, .023, .015], front=(0, 1, 0), n=4))
    L.add(ell((0, .070, -.018), (.031, .045, .040)), .03)
    L.add2(ell((.030, .074, -.015), (.010, .012, .013)), .015)
    toes = [(-.030, .168, .0155, .030), (-.010, .170, .0110, .024), (.0085, .163, .0102, .022), (.0255, .153, .0096, .020), (.0410, .138, .0092, .018)]
    for tx, tz, r, l in toes:
        L.add(cone((tx + .004, .015, tz - l), (tx, r * .92, tz - r * .4), r * .85, r), .005)
    pr = L.prim((-.07, -.01, -.11), (.07, .13, .20))
    if side < 0:
        pr = mir(pr)
    return xf(pr, eul(y=side * turn), (x, y0, z), s)


# --------------------------------------------------------------------- body
MALE = dict(H=1.72, crown=1.72, hipx=.090, hipy=.905, knee=(.094, .495, .012), ankle=(.094, .085, -.020),
            sh=(.182, 1.386, -.014), el=(.232, 1.120, -.030), wr=(.250, .875, .040), eye=(0, 1.605, .018))
FEMALE = dict(H=1.62, crown=1.62, hipx=.086, hipy=.875, knee=(.080, .475, .012), ankle=(.076, .080, -.018),
              sh=(.150, 1.306, -.014), el=(.198, 1.055, -.030), wr=(.222, .830, .040), eye=(0, 1.512, .016))


def limb2(pts, r, k=.03):
    return loft(pts, r[0], r[1], n=6)


HEADL = ('skin', 'hair', 'beard', 'moustache', 'turban', 'flowers', 'gold', 'ribbon')
LEGL = ('skin', 'gold', 'dhoti', 'sari', 'sash', 'uttariya', 'pallu', 'pallu_back')


class Human:
    def __init__(s, name, female=False, h=.0035, skin='brown', head={}, J={}, arms=None, legs=True, belly=0.0, girth=1.0,
                 lods=(13500, 2500, 600), headscale=1.0, headR=None, bust=1.0, hair=HAIR, lean=0.0):
        s.fig = Figure(name, h, lods)
        s.female, s.hairc = female, hair
        s.J = dict(FEMALE if female else MALE); s.J.update(J)
        s.skinc = SKIN[skin] if isinstance(skin, str) else skin
        s.torso = Layer('torso', s.skinc)
        s.girth, s.belly, s.bust = girth, belly, bust
        (s._torso_f if female else s._torso_m)()
        s.skin = s.fig.layer('skin', s.skinc)
        s.skin.add(s.torso.prim((-.30, .70, -.24), (.30, 1.56, .26)))
        s.head = Head(s.J['eye'], headscale * (.96 if female else 1.0), headR, female=female, skin=s.skinc, **head)
        s.arms_l = Layer('arms', s.skinc)
        s.legs_l = Layer('legs', s.skinc)
        s.elbow_flex = {}

    # torsos -----------------------------------------------------------------
    def _torso_m(s):
        g, T = s.girth, s.torso
        Y = np.array([.80, .86, .93, 1.00, 1.08, 1.16, 1.25, 1.33, 1.395, 1.445, 1.485, 1.53])
        rx = np.array([.100, .140, .150, .141, .132, .140, .156, .166, .140, .074, .057, .055]) * np.where(Y < 1.4, g, 1)
        rf = np.array([.070, .085, .093, .094, .092, .098, .110, .112, .085, .062, .056, .054]) * np.where(Y < 1.4, g, 1)
        rb = np.array([.070, .095, .108, .098, .085, .088, .098, .104, .092, .068, .058, .056]) * np.where(Y < 1.4, g, 1)
        zc = [0, 0, 0, 0, .004, .002, -.004, -.010, -.016, -.014, -.008, -.002]
        T.add(loft([(0, y, z) for y, z in zip(Y, zc)], rx, rf, rb, n=5))
        T.add2(ell((.070, 1.318, .058), (.078, .056, .044), eul(z=-10)), .045)
        T.add2(cone((.028, 1.505, -.026), (.165, 1.398, -.024), .030, .030), .055)
        T.add2(cone((.020, 1.432, .046), (.158, 1.440, -.004), .0085, .0095), .020)
        T.add2(ell((.128, 1.27, -.040), (.036, .105, .055)), .045)
        T.add2(ell((.075, .895, -.052), (.080, .085, .070)), .04)
        T.add2(ell((.078, 1.335, -.082), (.060, .075, .030)), .035)
        T.sub(tube([(0, 1.02, -.110), (0, 1.12, -.100), (0, 1.25, -.116), (0, 1.36, -.128)], .006, 5), .035)
        T.sub(tube([(0, 1.10, .108), (0, 1.22, .118), (0, 1.33, .118)], .004, 5), .03)
        if s.belly:
            b = s.belly
            T.add(ell((0, 1.085, .045), (.128 + .3 * b, .110, .060 + b)), .06)
        T.sub(ell((0, 1.055, .100 + s.belly), (.006, .008, .016)), .008)
        s.neck = (0, 1.47, -.010)

    def _torso_f(s):
        g, T = s.girth, s.torso
        Y = np.array([.76, .82, .885, .95, 1.02, 1.09, 1.165, 1.24, 1.305, 1.352, 1.392, 1.44])
        rx = np.array([.110, .158, .168, .150, .122, .114, .122, .130, .114, .062, .0475, .046])
        rf = np.array([.070, .085, .090, .088, .080, .080, .088, .090, .072, .052, .047, .045])
        rb = np.array([.075, .105, .118, .098, .076, .074, .082, .088, .080, .057, .049, .048])
        zc = [0, 0, 0, .002, .008, .008, .002, -.006, -.014, -.012, -.006, 0]
        T.add(loft([(0, y, z) for y, z in zip(Y, zc)], rx * g, rf * g, rb * g, n=5))
        b = s.bust
        if b > 0:
            T.add2(ell((.064, 1.205, .062), (.054 * b, .053 * b, .050 * b)), .028)
        T.add2(cone((.022, 1.405, -.022), (.132, 1.326, -.024), .023, .024), .045)
        T.add2(cone((.016, 1.342, .040), (.130, 1.348, -.004), .007, .008), .018)
        T.add2(ell((.078, .860, -.058), (.086, .088, .072)), .04)
        T.sub(tube([(0, .97, -.098), (0, 1.05, -.080), (0, 1.17, -.092), (0, 1.28, -.108)], .005, 5), .03)
        s.neck = (0, 1.378, -.008)

    # limbs --------------------------------------------------------------------
    def arm(s, side, el=None, wr=None, D=None, N=None, curl=(12, 18, 14), thumb=(0, 0), k=.035, hs=None, spread=0):
        J, f = s.J, s.female
        m = np.array([side, 1, 1.])
        sh = np.array(J['sh']) * m
        el = np.array(J['el'] if el is None else el, float) * (m if el is None else 1)
        wr = np.array(J['wr'] if wr is None else wr, float) * (m if wr is None else 1)
        r = .86 if f else 1.0
        r *= s.J.get('limb', 1.0)
        L = Layer('arm', s.skinc)
        up = el - sh
        L.add(loft([sh, sh + up * .35, sh + up * .7, el], np.array([.050, .046, .042, .037]) * r, np.array([.054, .050, .043, .038]) * r, n=5))
        L.add(ell(sh + np.array([side * .012, -.012, 0]), A((.044, .062, .052)) * r), .035)
        fo = wr - el
        L.add(loft([el, el + fo * .28, el + fo * .65, wr], np.array([.036, .041, .032, .0245]) * r, np.array([.038, .042, .032, .0225]) * r, n=5), .02)
        D = fo if D is None else np.array(D, float)
        N = np.array([side, 0, .15]) if N is None else np.array(N, float)
        hs = hs or (.94 if f else 1.04) * s.J.get('hand', 1.0)
        Dn = D / np.linalg.norm(D)
        L.add(hand(wr - Dn * .004, D, N, side, hs, curl, spread, thumb), .014)
        pts = np.array([sh, el, wr, wr + Dn * .19])
        pr = L.prim(pts.min(0) - .10, pts.max(0) + .10)
        s.arms_l.add(pr)
        s.skin.add(pr, k)
        j = dict(sh=sh, el=el, wr=wr, D=Dn, N=N, r=r, hand=wr + Dn * .085 * hs)
        s.J['armL' if side > 0 else 'armR'] = j
        return j

    def legs(s, turn=6, r=1.0):
        J = s.J
        r *= J.get('limb', 1.0)
        for sd in (1, -1):
            m = np.array([sd, 1, 1.])
            hp = np.array([J['hipx'], J['hipy'], -.005]) * m
            kn, an = np.array(J['knee']) * m, np.array(J['ankle']) * m
            f = 1.06 if s.female else 1.0
            L = Layer('leg', s.skinc)
            t = kn - hp
            L.add(loft([hp, hp + t * .4, hp + t * .8, kn], np.array([.080, .073, .058, .050]) * f * r, np.array([.084, .078, .060, .053]) * f * r, n=4))
            c = an - kn
            L.add(loft([kn, kn + c * .3 + [0, 0, -.012], kn + c * .7, an], np.array([.050, .054, .040, .031]) * r, np.array([.050, .046, .038, .033]) * r,
                       np.array([.050, .062, .042, .034]) * r, n=4), .02)
            fs = J.get('foot', .94 if s.female else 1.0)
            L.add(foot(an[0], 0, an[2], sd, fs, turn), .02)
            pr = L.prim(np.minimum(hp, an) - [.12, .12, .14], np.maximum(hp, an) + [.12, .12, .22])
            s.legs_l.add(pr); s.skin.add(pr, .03)
        s.skin.paint(lambda p, n: .35 * step(.05, .0, p[:, 1]), s.skinc * F(.72))
        if not s.female:
            s.skin.paint(lambda p, n: step(.0095, .006, np.sqrt((np.abs(p[:, 0]) - .088) ** 2 + (p[:, 1] - 1.300) ** 2)) * (p[:, 2] > .05) * .7, s.skinc * F(.55))

    def finish_head(s, **k):
        s.skin.add(s.head.prim, .018)
        e, k_ = s.J['eye'], s.head.s
        s.fig.fine += [(1, e[1] - .085 * k_, e[1] + .035 * k_, .5), (0, e[0] - .055 * k_, e[0] + .055 * k_, .55), (2, e[2] + .05 * k_, e[2] + .105 * k_, .6)]
        s.head.paint(s.skin, s.hairc if s.hairc is not WHITEHAIR else srgb(200, 192, 178), **k)

    def body(s):
        """torso + arms field, for draping"""
        L = Layer('b', s.skinc)
        for o in s.skin.ops:
            L.ops.append(o)
        return L

    def trunk(s):
        """torso and legs, without arms and head (what garments wrap)"""
        L = Layer('trunk', s.skinc).add(s.torso.prim((-.30, .70, -.24), (.30, 1.50, .26)))
        for o in s.legs_l.ops:
            L.add(o[1], .03)
        return L

    # hair ---------------------------------------------------------------------
    def hair(s, style='bun', flowers=None, color=None, part=True, down=0.0):
        H = s.head
        c = s.hairc if color is None else color
        L = s.fig.layer('hair', c)
        cap = Layer('cap', c)
        str_ = lambda u, th, p: 0

        def strands(p):      # combed back
            a = np.arctan2(p[:, 0], .06 + np.abs(p[:, 1] + .02)) * 34
            return .0012 * np.cos(a) * step(.07, .02, p[:, 2] - .03)
        base = ell((0, .032, -.014), (.0815, .0925, .1015))
        cap.add(Prim(lambda p: base.fn(p) - strands(p), base.lo - .004, base.hi + .004))
        if part:
            cap.sub(tube([(0, .125, -.02), (0, .118, .04), (0, .085, .085)], .0016, 5), .006)
        # carve face opening: region in front of a curved plane
        def face(p):
            x = np.abs(p[:, 0])
            hl = .062 - .010 * (x / .05) ** 2 * (x < .05) - .010 * step(.04, .075, x)        # hairline height
            a = (p[:, 1] - hl)                         # above hairline stays
            b = (.018 - p[:, 2]) - .15 * (p[:, 1] - .02)   # behind the temples stays
            return smax(a, b, .035) * F(.8)
        cap.sub(expr(face, (-.2, -.2, -.2), (.2, .2, .2)), .008)
        cap.sub(box((0, -.110, 0), (.2, .058, .2)), .01)
        L.add(H.place(cap.prim((-.10, -.12, -.13), (.10, .14, .11))))
        fl = None
        if style in ('bun', 'sidebun', 'lowbun'):
            c0 = dict(bun=(0, .040, -.128), sidebun=(.050, .055, -.112), lowbun=(0, -.022, -.122))[style]
            r = .047
            bun = ell(c0, (r * 1.08, r, r * .88))
            C = A(c0)

            def coil(p):
                q = p - C
                a = np.arctan2(q[:, 1], q[:, 0]); rr = np.sqrt(q[:, 0] ** 2 + q[:, 1] ** 2)
                return .0022 * np.cos(rr * 380 - a)
            L.add(H.place(Prim(lambda p: bun.fn(p) - coil(p), bun.lo - .004, bun.hi + .004)), .012)
            if flowers is not None:
                fl = s.fig.layer('flowers', flowers)
                R = 13
                ax = eul(x=90)
                for i in range(R):
                    a = i / R * 2 * PI
                    q = C + A([np.cos(a) * .050, np.sin(a) * .047, .012])
                    fl.add(H.place(ell(q, (.0125, .0125, .0095))), .003)
        elif style == 'topknot':
            tk = ell((0, .138, -.020), (.032, .034, .032))
            L.add(H.place(tk), .012)
            L.add(H.place(torus((0, .116, -.018), .022, .007, eul(x=-8))), .003)
        elif style == 'braid':
            pts = [H.w((0, .0, -.10)), H.w((0, -.06, -.112))]
            y1 = pts[-1][1]
            zb = -.150 if not s.female else -.128
            L.add(H.place(ell((0, .0, -.105), (.034, .040, .022))), .015)
            path = [pts[0], pts[1], (0, y1 - .10, zb), (0, y1 - .22, zb + .015), (0, y1 - .36, zb + .01), (0, y1 - .46, zb - .02)]
            t = tube(path, [.020, .019, .018, .016, .013, .007], 6)
            L.add(Prim(lambda p: t.fn(p) - .0035 * np.abs(np.sin(p[:, 1] * 75 + np.sign(p[:, 0]) * .9)), t.lo - .005, t.hi + .005), .01)
        elif style == 'short':
            L.add(H.place(ell((0, -.02, -.075), (.060, .055, .035))), .02)
        s.hairlayer = L
        return L

    def beard(s, color=WHITEHAIR, length=.13):
        H = s.head
        L = s.fig.layer('beard', color)
        b = Layer('b', color)

        def top(p):       # beard line: below the lip in front, climbing to the ear
            return -.0765 + .060 * step(.074, .006, p[:, 2]) - .010 * np.exp(-((p[:, 2] - .045) / .014) ** 2)
        inner = H.sk

        def jaw(p):
            t = top(p)
            th = .0085 * step(.0, .022, t - p[:, 1]) + .0012
            return smax(inner(p) - th - .0014 * np.cos(p[:, 0] * 420 + 40 * p[:, 1] + 60 * p[:, 2]), np.maximum(p[:, 1] - t, .000 - p[:, 2]), .004)
        b.add(expr(jaw, (-.09, -.13, -.02), (.09, .0, .11)))
        l = length

        def st(u, th, p):
            return .0022 * np.cos(p[:, 0] * 420 + 10 * np.sin(p[:, 1] * 40)) * step(0, .3, u)
        b.add(loft([(0, -.078, .070), (0, -.11, .076), (0, -.11 - l * .5, .068), (0, -.11 - l, .050)], [.036, .037, .027, .007],
                   [.018, .021, .017, .006], n=6, disp=st, dmax=.004), .014)
        b.sub(ell((0, -.0650, .098), (.0230, .0088, .016)), .003)
        b.add2(tube([(.002, -.0525, .0915), (.014, -.0545, .0880), (.026, -.0650, .0760), (.032, -.082, .066)], [.0042, .0054, .0050, .0026], 5), .003)
        L.add(H.place(b.prim((-.09, -.13 - l, -.02), (.09, .0, .12))))
        L.paint(lambda p, n: .5 + .5 * np.cos(p[:, 0] * 520 / H.s + 22 * p[:, 1]), color * F(.80))
        return L

    def moustache(s, color=None):
        H = s.head
        c = s.hairc if color is None else color
        L = s.fig.layer('moustache', c)
        L.add2(H.place(tube([(.001, -.0520, .0915), (.013, -.0525, .0890), (.026, -.0560, .0785), (.035, -.0520, .0700)], [.0026, .0040, .0032, .0012], 5)))
        return L

    # turban ---------------------------------------------------------------------
    def turban(s, tint=1.0, color=CLOTH, knob='front', jewel=True, size=1.0, accent=None):
        H = s.head
        L = s.fig.layer('turban', color, tint)
        t = Layer('t', color)
        z = size

        def wrap(c, r, ty, R, tw, sx=.98, sz=1.14, tt=.021):
            pr = torus((0, 0, 0), r, tt * z, None, sx, sz, ty * z)

            def f(p):
                a = np.arctan2(p[:, 0], p[:, 2])
                rr = np.sqrt((p[:, 0] / sx) ** 2 + (p[:, 2] / sz) ** 2) - r
                b = np.arctan2(p[:, 1], rr)
                return pr.fn(p) - .0022 * np.cos(4 * b + tw * a)
            return xf(Prim(f, pr.lo - .003, pr.hi + .003), R, c)
        t.add(ell((0, .078, -.012), (.080 * z, .062 * z, .094 * z)))
        t.add(wrap((0, .050, -.012), .0745, .020, eul(x=-14, z=8), 3), .004)
        t.add(wrap((0, .062, -.013), .0755, .022, eul(x=-16, z=-13), -3), .004)
        t.add(wrap((0, .086, -.015), .0670, .023, eul(x=-12, z=15), 3), .004)
        t.add(wrap((0, .105, -.018), .0520, .022, eul(x=-10, z=-12), -4), .004)
        t.add(wrap((0, .124, -.020), .0320, .020, eul(x=-8, z=6), 3), .004)
        if knob == 'front':
            kb = ell((.010, .122, .058), (.036, .034, .034))
            t.add(Prim(lambda p: kb.fn(p) - .002 * np.cos(np.arctan2(p[:, 1] - .122, p[:, 0] - .01) * 9), kb.lo - .003, kb.hi + .003), .006)
        elif knob == 'side':
            kb = ell((-.074, .110, .020), (.034, .036, .036))
            t.add(Prim(lambda p: kb.fn(p) - .002 * np.cos(np.arctan2(p[:, 1] - .110, p[:, 2] - .02) * 9), kb.lo - .003, kb.hi + .003), .006)
        elif knob == 'tail':
            t.add(ribbon([(.02, .05, -.112), (.025, .0, -.128), (.03, -.07, -.135), (.032, -.15, -.150)], (0, 0, -1), [.018, .024, .030, .036], .004,
                         fold=lambda u, x, p: .004 * np.cos(x * 260), dmax=.006), .006)
        L.add(H.place(t.prim((-.14, -.20, -.18), (.14, .19, .14))))
        if accent is not None:
            L.paint(lambda p, n: step(.35, .75, np.cos(H.loc(p)[:, 1] * 150 + H.loc(p)[:, 0] * 42)) * (H.loc(p)[:, 1] > .02), accent, 0.0, hard=True)
        if jewel:
            j = s.metal()
            zf = .098 if knob != 'front' else .103
            yf = .072 if knob != 'front' else .100
            j.add(H.place(ell((0, yf, zf), (.012, .015, .006))))
            j.add(H.place(torus((0, yf, zf - .001), .0150, .0024, eul(x=90))))
        return L

    # jewellery --------------------------------------------------------------------
    def metal(s):
        for l in s.fig.layers:
            if l.name == 'gold':
                return l
        return s.fig.layer('gold', GOLD, 0, 1.0)

    def earrings(s, r=.013):
        g, H = s.metal(), s.head
        c = (.0815, -.054, .002)
        g.add2(H.place(torus(c, r, .0036, eul(x=90, y=70)))) if s.head.R is None else None
        for sx in (1, -1):
            g.add(H.place(torus((c[0] * sx, c[1], c[2]), r, .0036, eul(x=90, y=70 * sx))))
            g.add(H.place(sphere((c[0] * sx, c[1] - r, c[2] + .001), .0058)))
        return g

    def necklace(s, y, drop, r=.0045, beads=True, layer=None, w=.075, pend=0.0, off=.004):
        """ring round the neck resting on the chest: from (0,y) dropping 'drop' at front"""
        g = layer or s.metal()
        b = s.body()
        n = 28
        P = []
        for i in range(n):
            a = i / n * 2 * PI
            fr = .5 + .5 * np.cos(a)
            P.append((np.sin(a) * (w * (1 - .30 * fr * (drop > .12))), y - drop * fr ** 1.5 + .012 * (1 - fr), .012 + np.cos(a) * (.105)))
        P, _ = project(b, P, r * .6 + off * .3)
        t = tube(P, r, 3, closed=True)
        if beads:
            L_ = np.linalg.norm(np.diff(np.vstack([P, P[:1]]), axis=0), axis=1).sum()
            nb = int(L_ / (r * 3.0))
            C = crom(P, 6, True)
            fn0 = t.fn
            from sdf import _nearest as _nr
            C2 = np.vstack([C, C[:1]])
            tt = Prim(lambda p: (lambda sd: np.sqrt(sd[1]) - r * (.62 + .55 * np.abs(np.sin(sd[0] / (len(C2) - 1) * PI * nb))))(_nr(p, C2)), t.lo - .004, t.hi + .004)
            g.add(tt)
        else:
            g.add(t)
        if pend:
            q = P[0]
            g.add(ell(q + A([0, -pend * .7, .003]), (pend * .75, pend, pend * .4)), .002)
        return P

    def bangles(s, side, n=2, r=None, armlet=False, layer=None, t=.0042):
        g = layer or s.metal()
        j = s.J['armL' if side > 0 else 'armR']
        fo = j['wr'] - j['el']; L = np.linalg.norm(fo); d = fo / L
        rr = (r or .0295) * j['r']
        up = np.array([0, 1, 0.]) if abs(d[1]) < .9 else np.array([1, 0, 0.])
        for i in range(n):
            c = j['wr'] - d * (.020 + i * .0125)
            g.add(torus(c, rr + .0016 * i, t, _align(d), ty=t * 1.15))
        if armlet:
            u = j['el'] - j['sh']; l2 = np.linalg.norm(u); u = u / l2
            c = j['sh'] + u * l2 * .56
            g.add(torus(c, .0475 * j['r'], .0046, _align(u), ty=.0085))
            f = np.array([0, 0, 1.]); f = f - (f @ u) * u; f /= np.linalg.norm(f)
            f = f * .75 + np.array([.65 * side, 0, 0]); f /= np.linalg.norm(f)
            g.add(ell(c + f * .051 * j['r'], (.010, .013, .010)), .004)

    def anklets(s, y=.105):
        g = s.metal()
        for sd in (1, -1):
            a = s.J['ankle']
            g.add(torus((a[0] * sd, y, a[2] + .002), .040 * s.J.get('limb', 1), .0055))

    # limb weights -------------------------------------------------------------------
    def limbs(s, legs=1.0, arms=(1, 1), head=1.0, hip=None, skirt=False, armpivot=None, extra=None):
        J = s.J
        hy = J['hipy'] if hip is None else hip
        ny = s.neck[1]
        tors = s.torso.prim((-.30, .70, -.24), (.30, 1.56, .26))
        torl = Layer('t', s.skinc).add(tors)
        shy, shz = J['sh'][1], J['sh'][2]

        def f(p, lid):
            n = len(p)
            out = np.zeros((n, 4), F)
            x, y = p[:, 0], p[:, 1]
            # head
            w = step(ny - .015, ny + .055, y) * step(.16, .11, np.abs(x)) * head
            m = w > 0
            out[m] = np.stack([np.full(m.sum(), 5, F), w[m], np.full(m.sum(), ny, F), np.full(m.sum(), s.neck[2], F)], 1)
            # legs
            if legs > 0:
                ln = (hy - J['ankle'][1])
                w = step(hy + .02, hy - ln * (.75 if skirt else .38), y) * (step(-.0, .075 if skirt else .035, np.abs(x))) * legs
                m = (y < hy + .02) & (w > 0)
                out[m] = np.stack([np.where(x[m] > 0, 1, 2).astype(F), w[m], np.full(m.sum(), hy, F), np.full(m.sum(), 0, F)], 1)
            # arms
            ta = torl(p); aa = s.arms_l(p)
            for i, sd in enumerate((1, -1)):
                if arms[i] <= 0 or not s.arms_l.ops:
                    continue
                w = step(.0, .030, ta - aa) * step(shy + .015, shy - .13, y) * step(.07, .12, x * sd) * arms[i] * (aa < .035)
                m = w > 0
                out[m] = np.stack([np.full(m.sum(), 8 + i, F), w[m], np.full(m.sum(), shy, F), np.full(m.sum(), shz, F)], 1)
            # each limb moves only the layers that belong to it; hand-held props stay rigid
            nm = np.array([l.name for l in s.fig.layers])[np.asarray(lid, int)]
            part = out[:, 0]
            keep = np.where(part == 5, np.isin(nm, HEADL), np.where(part >= 8, np.isin(nm, ('skin', 'gold')), np.isin(nm, LEGL)))
            out[~keep] = 0
            if extra is not None:
                extra(p, lid, out)
            return out
        s.fig.limb = f

    def details(s, face=4.0, hands=1.8, rest=1.0):
        H = s.head
        js = [s.J[k] for k in ('armL', 'armR') if k in s.J]

        def f(p):
            q = H.loc(p)
            w = np.full(len(p), rest, F)
            fm = step(.0, .035, q[:, 2]) * step(.14, .10, np.linalg.norm(q, axis=1)) * step(.07, .05, q[:, 1])
            w += (face - rest) * fm
            w += 2.2 * (1 - fm) * step(-.05, -.02, q[:, 2]) * step(.15, .13, np.linalg.norm(q, axis=1)) * step(-.06, -.03, q[:, 1])
            for j in js:
                d = np.linalg.norm(p - A(j['hand']), axis=1)
                w = np.maximum(w, rest + (hands - rest) * step(.13, .09, d))
            return w
        s.fig.detail = f

        def lk(p, layer, sub):
            q = H.loc(p)
            hd = (np.linalg.norm(q, axis=1) < .16) & (q[:, 1] < .115)
            return np.where(hd & (sub > 0) & (layer == 0), .0042 * H.s, np.where(hd & (q[:, 2] > .0), .011 * H.s, 0)).astype(F)
        s.fig.lock = lk


def _align(d):
    """rotation taking local Y to d"""
    d = np.asarray(d, float); d = d / np.linalg.norm(d)
    a = np.array([0, 0, 1.]) if abs(d[2]) < .9 else np.array([1., 0, 0])
    x = np.cross(d, a); x /= np.linalg.norm(x)
    return A(np.stack([x, d, np.cross(x, d)], 1))
