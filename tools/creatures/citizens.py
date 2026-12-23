"""The citizens of Dvaraka."""
import numpy as np
from sdf import *
from human import *
from human import _align
from dress import *

RED, INDIGO, GREEN, OCHRE, MAROON = srgb(158, 40, 32), srgb(44, 62, 112), srgb(48, 96, 66), srgb(204, 138, 48), srgb(112, 32, 40)
WHITE = srgb(240, 236, 224)
JASMINE = srgb(248, 244, 230)
LOTUS = srgb(226, 132, 150)


def swag_front(h, side=1, w=.07, **k):
    """uttariya over one shoulder, falling before and behind"""
    sy = h.J['sh'][1]
    b = .0 + h.belly
    x = side * (.115 if not h.female else .095)
    pts = [(x * 1.05, sy - .62, .165 + b, 1), (x * 1.05, sy - .40, .150 + b * 1.1, 1), (x, sy - .16, .14), (x * .98, sy + .02, .08), (x, sy + .07, -.02), (x, sy + .0, -.10), (x * 1.02, sy - .20, -.15), (x * 1.05, sy - .50, -.175, 1)]
    return shawl(h, pts, w, nrm={0: (.1 * side, 0, 1), 1: (.1 * side, 0, 1), 7: (0, 0, -1)}, **k)


def both_shoulders(h, w=.062, **k):
    """shawl round the neck, both ends hanging before the body"""
    sy = h.J['sh'][1]
    b = h.belly
    x = .105
    pts = [(-x * 1.05, sy - .56, .160 + b, 1), (-x, sy - .34, .150 + b, 1), (-x * .95, sy - .12, .13), (-x * .92, sy + .035, .06), (-.075, sy + .075, -.05), (0, sy + .045, -.115),
           (.075, sy + .075, -.05), (x * .92, sy + .035, .06), (x * .95, sy - .12, .13), (x, sy - .36, .150 + b, 1), (x * 1.05, sy - .64, .160 + b, 1)]
    return shawl(h, pts, w, nrm={0: (0, 0, 1), 1: (0, 0, 1), 9: (0, 0, 1), 10: (0, 0, 1)}, **k)


# ------------------------------------------------------------------ standing men
def man_a():
    """merchant"""
    h = Human('man_a', skin='wheat', belly=.035, girth=1.08, head=dict(tilak='urdhva'))
    h.arm(1); h.arm(-1); h.legs(); h.finish_head()
    h.hair('short'); h.moustache()
    dhoti(h, hem=.14, border=RED)
    sash(h, color=MAROON, w=.028, side=-1)
    swag_front(h, 1, .075, border=GOLD, color=IVORY)
    h.turban(1.0, knob='front')
    h.earrings(); h.necklace(1.455, .15, .0052); h.necklace(1.45, .24, .0040, pend=.014)
    h.bangles(1, 2, armlet=True); h.bangles(-1, 2, armlet=True)
    h.limbs(); h.details()
    return h.fig


def man_b():
    """artisan"""
    h = Human('man_b', skin='deep', girth=.97)
    h.arm(1); h.arm(-1, el=(-.236, 1.115, -.055), wr=(-.262, .885, .030)); h.legs(); h.finish_head()
    h.hair('topknot'); h.moustache()
    dhoti(h, hem=.36, seed=2.0, flare=.95, border=INDIGO)
    sash(h, color=INDIGO, w=.024, side=1, long=.24)
    h.necklace(1.455, .10, .0036, layer=h.fig.layer('cord', srgb(70, 40, 28)))
    g = h.earrings(.009)
    h.bangles(-1, 1)
    h.limbs(); h.details()
    return h.fig


def man_elder():
    h = Human('man_elder', skin='wheat', girth=.95, hair=WHITEHAIR, head=dict(old=True, tilak='urdhva'), J=dict(eye=(0, 1.592, .040)))
    h.arm(1)
    # right hand on the staff
    sx, sz = -.330, .250
    h.arm(-1, el=(-.262, 1.130, .010), wr=(-.312, 1.085, .200), D=(.10, .12, 1), N=(-1, .1, .1), curl=(62, 70, 40), thumb=(-30, 50))
    h.legs(); h.finish_head()
    h.hair('lowbun'); h.beard(length=.13)
    dhoti(h, hem=.12, tint=1.0, seed=4.0, border=srgb(150, 60, 40))
    both_shoulders(h, .070, color=WHITE, tint=0.0, border=OCHRE)
    st = h.fig.layer('staff', WOOD)
    st.add(cone((sx + .012, 0.014, sz + .02), (sx, 1.42, sz + .012), .013, .0155))
    st.add(ell((sx, 1.43, sz + .012), (.024, .024, .024)), .01)
    h.earrings(.009)
    h.necklace(1.455, .16, .0050, layer=h.fig.layer('tulasi', srgb(120, 78, 46)))
    h.limbs(arms=(1, 0)); h.details()
    return h.fig


def man_brahmin():
    h = Human('man_brahmin', skin='fair', head=dict(tilak='urdhva'))
    h.arm(1)
    h.arm(-1, el=(-.240, 1.120, -.030), wr=(-.262, .985, .180), D=(.05, -.25, 1), N=(-.5, .85, .1), curl=(50, 62, 40), thumb=(-20, 40))
    h.legs(); h.finish_head()
    h.hair('topknot')
    dhoti(h, hem=.12, color=WHITE, tint=.35, seed=1.0, border=OCHRE)
    swag_front(h, 1, .070, color=WHITE, tint=.35, border=OCHRE, seed=1.0)
    thread(h)
    # kamandalu, hung from the right hand by its loop
    k = h.fig.layer('kamandalu', BRASS, 0, 1.0)
    c = np.array([-.262, .775, .268])
    k.add(ell(c, (.066, .060, .066)))
    k.add(cyl(c + [0, .068, 0], .030, .022, .006), .014)
    k.add(torus(c + [0, .090, 0], .034, .006), .004)
    k.add(tube([c + [0, .01, .055], c + [0, .04, .088], c + [0, .066, .094]], [.014, .010, .009], 4), .010)
    k.add(torus(c + [0, .128, 0], .046, .0050, eul(x=90, y=90), sx=.8, sz=1.15))
    k.add(cyl(c + [0, -.060, 0], .036, .008, .003), .008)
    h.necklace(1.455, .13, .0048, layer=h.fig.layer('tulasi', srgb(120, 78, 46)))
    h.limbs(arms=(1, 0)); h.details()
    return h.fig


def guard():
    h = Human('guard', skin='deep', girth=1.03, J=dict(limb=1.05))
    h.arm(1)
    sx, sz = -.345, .175
    h.arm(-1, el=(-.285, 1.150, -.030), wr=(-.330, 1.175, .120), D=(.05, .1, 1), N=(-1, .1, .1), curl=(62, 70, 40), thumb=(-30, 50))
    h.legs(); h.finish_head()
    h.hair('short'); h.moustache()
    dhoti(h, hem=.40, seed=3.0, border=GOLD, flare=.92)
    sash(h, color=RED, w=.036, side=1, long=.36)
    h.fig.meta['full'] = 1.76       # measure detail against the man, not the spear
    # crossed chest band
    b = h.fig.layer('band', RED, 0)
    base = h.body()
    for s_ in (1, -1):
        b.add(shell(base, .008, lambda p, s_=s_: np.maximum(np.abs((p[:, 0] * s_) * .80 - (p[:, 1] - 1.235) * .60) - .020, 1.05 - p[:, 1]), (-.22, 1.02, -.2), (.22, 1.47, .2), None, .003))
    h.turban(1.0, knob='side')
    h.earrings(.012); h.necklace(1.455, .09, .0055)
    h.bangles(1, 2, armlet=True, t=.0055); h.bangles(-1, 2, armlet=True, t=.0055)
    g = h.metal()
    base2 = h.fig.field
    g.add(ell((0, 1.235, .150), (.026, .026, .012)))
    st = h.fig.layer('shaft', WOOD)
    st.add(cone((sx, 0.015, sz), (sx, 2.12, sz), .0145, .0125))
    ir = h.fig.layer('blade', srgb(190, 186, 178), 0, 1.0)

    def leaf(p):
        q = p - A([sx, 2.24, sz])
        t = np.clip((q[:, 1] + .12) / .26, 0, 1)
        w = .034 * np.sin(np.pi * np.clip(t, 0, 1) ** .62) + .002
        return np.maximum((np.abs(q[:, 0]) / w + np.abs(q[:, 2]) / (w * .33 + .001) - 1) * w * .3, np.abs(q[:, 1] - .01) - .13)
    ir.add(expr(leaf, (sx - .045, 2.10, sz - .02), (sx + .045, 2.39, sz + .02)))
    ir.add(cyl((sx, 2.115, sz), .019, .025, .004))
    ts = h.fig.layer('tassel', RED)
    ts.add(cyl((sx, 2.06, sz), .030, .035, .010, r2=.016))
    h.limbs(arms=(1, 0)); h.details()
    return h.fig


# ------------------------------------------------------------------ standing women
def woman_base(name, skin='wheat', hair='bun', flowers=JASMINE, **k):
    h = Human(name, female=True, skin=skin, head=dict(tilak='bindi'), **k)
    return h


def woman_a():
    """basket of flowers on the left hip"""
    h = woman_base('woman_a', 'wheat')
    bc = np.array([.262, .985, .035])
    h.arm(1, el=(.300, 1.095, -.090), wr=(.372, .975, .070), D=(-.15, -.30, .9), N=(1, .25, .2), curl=(22, 26, 18), thumb=(0, 20))
    h.arm(-1); h.legs(); h.finish_head()
    h.hair('bun', flowers=JASMINE)
    skirt(h, seed=0.0, border=GOLD)
    bodice(h, MAROON, border=GOLD)
    pallu(h, border=GOLD)
    b = h.fig.layer('basket', srgb(176, 128, 72))

    def weave(p):
        q = p - A(bc); a = np.arctan2(q[:, 0], q[:, 2])
        return .0028 * np.cos(q[:, 1] * 2 * PI / .0145)
    cy = cyl(bc, .098, .052, .012, r2=.128)
    b.add(Prim(lambda p: cy.fn(p) - weave(p), cy.lo - .004, cy.hi + .004))
    b.add(torus(bc + [0, .050, 0], .126, .009), .004)
    b.sub(ell(bc + [0, .060, 0], (.112, .05, .112)), .004)
    b.paint(lambda p, n: .55 * ridge(np.arctan2(p[:, 0] - bc[0], p[:, 2] - bc[2]) * 14, 1) * step(.02, .01, np.abs(p[:, 1] - bc[1])), srgb(120, 66, 34))
    rng = np.random.default_rng(3)
    for nm, col in (('f1', LOTUS), ('f2', JASMINE), ('f3', srgb(214, 70, 50)), ('f4', srgb(88, 118, 56))):
        l = h.fig.layer(nm, col)
        for _ in range(9):
            r, a = .095 * np.sqrt(rng.random()), rng.random() * 6.28
            l.add(ell(bc + [r * np.cos(a), .050 + .040 * (1 - (r / .1) ** 2) + rng.random() * .010, r * np.sin(a)], (.026, .018, .026)), .004)
    h.earrings(.014); h.necklace(1.352, .08, .0044); h.necklace(1.345, .16, .0036, pend=.012)
    h.bangles(1, 4, armlet=True); h.bangles(-1, 4, armlet=True); h.anklets()
    h.limbs(legs=.62, arms=(0, 1), skirt=True); h.details()
    return h.fig


def woman_b():
    """water pot steadied on the head"""
    h = woman_base('woman_b', 'brown')
    top = h.J['eye'][1] + .118
    pc = np.array([0, top + .150, -.005])
    h.arm(1, el=(.312, 1.395, .000), wr=(.215, 1.625, .030), D=(-.42, .80, .05), N=(.85, .42, .1), curl=(14, 20, 14), thumb=(10, 0))
    h.arm(-1); h.legs(); h.finish_head()
    h.hair('lowbun', flowers=LOTUS)
    skirt(h, seed=2.1, border=RED)
    bodice(h, GREEN, border=GOLD)
    pallu(h, border=RED, side=-1, seed=2.0)
    r = h.fig.layer('ring', srgb(196, 160, 96))
    r.add(torus((0, top + .012, -.008), .052, .018))
    p_ = h.fig.layer('pot', CLAY)
    p_.add(ell(pc, (.150, .132, .150)))
    p_.add(cyl(pc + [0, .130, 0], .060, .030, .008), .035)
    p_.add(torus(pc + [0, .158, 0], .072, .011), .008)
    p_.sub(cyl(pc + [0, .170, 0], .056, .040, .006), .004)
    p_.paint(lambda p, n: step(.0135, .0125, np.abs(p[:, 1] - pc[1] - .045 - .008 * np.sin(np.arctan2(p[:, 0], p[:, 2]) * 12))) , srgb(236, 214, 176), hard=True)
    h.earrings(.013); h.necklace(1.352, .07, .0044)
    h.bangles(1, 4); h.bangles(-1, 4, armlet=True); h.anklets()
    h.limbs(legs=.62, arms=(0, 1), head=0, skirt=True); h.details()
    return h.fig


def woman_c():
    """offering tray with a lamp, head covered by the end of the drape"""
    h = woman_base('woman_c', 'fair')
    tc = np.array([0, 1.115, .330])
    for s_ in (1, -1):
        h.arm(s_, el=(s_ * .215, 1.070, .010), wr=(s_ * .150, 1.082, .215), D=(-s_ * .35, .06, .9), N=(s_ * .25, -1, .0), curl=(8, 14, 10), thumb=(25, 0))
    h.legs(); h.finish_head()
    h.hair(None)
    skirt(h, seed=4.0, border=GOLD)
    bodice(h, INDIGO, border=GOLD)
    pallu(h, border=GOLD, seed=3.0)
    veil(h, border=GOLD)
    t = h.fig.layer('tray', BRASS, 0, 1.0)
    t.add(cyl(tc, .135, .009, .004)); t.add(torus(tc + [0, .010, 0], .135, .008), .004)
    t.add(cyl(tc + [0, .022, .010], .026, .016, .004, r2=.034))
    fl = h.fig.layer('flame', srgb(255, 196, 92))
    fl.add(tube([tc + [0, .036, .010], tc + [0, .052, .010], tc + [0, .078, .010]], [.006, .010, .002], 4))
    rng = np.random.default_rng(5)
    for nm, col in (('f1', LOTUS), ('f2', JASMINE), ('f3', srgb(214, 60, 44))):
        l = h.fig.layer(nm, col)
        for _ in range(5):
            r, a = .060 + .050 * rng.random(), rng.random() * 6.28
            l.add(ell(tc + [r * np.cos(a), .020, r * np.sin(a)], (.022, .014, .022)), .003)
    h.earrings(.013); h.necklace(1.352, .08, .0044); h.necklace(1.345, .15, .0036, pend=.012)
    h.bangles(1, 4, armlet=False); h.bangles(-1, 4, armlet=False); h.anklets()
    h.limbs(legs=.62, arms=(0, 0), head=0, skirt=True); h.details()
    return h.fig


def veil(h, color=CLOTH, tint=1.0, border=GOLD, long=.46):
    """cloth drawn over the hair, falling on the shoulders and back"""
    H = h.head
    L = h.fig.layer('veil', color, tint)
    b = Layer('b', color)
    sy = h.J['sh'][1]
    e = H.t

    def folds(u, th, p):
        return .0050 * step(.25, .6, u) * np.cos(th * 11 + 2 * np.sin(u * 5)) * step(1.2, 2.0, np.abs(th)) + .0030 * np.cos((p[:, 1] - .5 * np.abs(p[:, 0])) * 110) * step(0, .2, u) * step(.75, .45, u)
    pts = [e + A([0, .036, -.032]), e + A([0, -.03, -.045]), e + A([0, -.12, -.050]), (0, sy + .010, -.040), (0, sy - .12, -.060), (0, sy - .28, -.095), (0, sy - long, -.120)]
    b.add(loft(pts, [.090, .097, .108, .150, .178, .176, .172], [.10, .09, .08, .105, .11, .08, .06], [.096, .100, .090, .092, .100, .080, .062], n=6, disp=folds, dmax=.012, cap=1.0))
    zc = e[2]

    def front(p):
        y = p[:, 1] - e[1]
        zcut = zc + .034 - .062 * step(-.07, -.22, y) - .050 * step(-.22, -.34, y)
        return smax(zcut - p[:, 2], y - .070, .03)
    hem = lambda p: p[:, 1] - sy + long - .02 + .20 * np.abs(p[:, 0]) - .006 * np.sin(p[:, 0] * 60)
    b.sub(expr(lambda p: front(p), (-.5, sy - .6, -.3), (.5, 1.8, .4)), .004)
    b.sub(expr(hem, (-.5, sy - .9, -.5), (.5, sy - .2, .5)), .004)
    # hollow under the front edge
    b.sub(ell(e + A([0, .016, .020]), (.081, .096, .090)), .004)
    L.add(b.prim((-.22, sy - long - .06, -.24), (.22, e[1] + .16, .16)))
    if border is not None:
        L.paint(lambda p, n: np.maximum(step(.0155, .0145, front(p)), step(.0265, .0255, hem(p))), border, 0.0, hard=True)
    return L


# ------------------------------------------------------------------ children
def girl():
    h = Human('girl', female=True, skin='wheat', bust=0, headscale=1.36, head=dict(tilak='bindi', child=True), J=dict(eye=(0, 1.548, .010), hand=.95, limb=.94, foot=.95), lods=(11000, 2300, 560))
    h.arm(1)
    h.arm(-1, el=(-.215, 1.075, .020), wr=(-.165, 1.175, .215), D=(.25, .65, .7), N=(-.6, .1, -.5), curl=(48, 60, 40), thumb=(-20, 40))
    h.legs(); h.finish_head()
    h.hair('braid')
    skirt(h, hem=.10, seed=1.0, border=GOLD, flare=1.05)
    bodice(h, GREEN, border=GOLD, y1=h.J['sh'][1] - .010, y0=h.J['sh'][1] - .325)
    shawl(h, [(-.10, .80, .150, 1), (-.095, 1.02, .15), (-.02, 1.16, .15), (.075, 1.29, .10), (.10, 1.355, -.02), (.09, 1.27, -.11), (.06, 1.10, -.13), (.05, .90, -.175, 1)], .042, color=OCHRE, tint=0, border=MAROON, seed=2, folds=3)
    lotus_bud(h, (-.135, 1.235, .285), (.05, .9, .25))
    h.earrings(.010); h.necklace(1.352, .06, .0042)
    h.bangles(1, 2); h.bangles(-1, 2); h.anklets(.115)
    h.limbs(legs=.62, arms=(1, 0), skirt=True); h.details()
    h.fig.meta['scale'] = .70
    return h.fig


def lotus_bud(h, c, d, s=1.0):
    c = np.array(c, float); d = np.array(d, float) / np.linalg.norm(d)
    g = h.fig.layer('stem', srgb(84, 116, 60)); g.add(cone(c - d * .13, c + d * .06, .0045, .0050))
    l = h.fig.layer('lotus', LOTUS)
    R = _align(d); t = c + d * .10
    l.add(xf(ell((0, 0, 0), (.020, .042, .020)), R, t))
    for i in range(6):
        a = i / 6 * 2 * PI
        l.add(xf(ell((np.sin(a) * .020, -.008, np.cos(a) * .020), (.0135, .036, .0065), eul(x=18) if False else rot('y', np.degrees(a)) @ rot('x', 16)), R, t), .003)


def boy():
    h = Human('boy', skin='brown', headscale=1.34, head=dict(child=True, tilak='line'), girth=.88, J=dict(eye=(0, 1.645, .012), hand=.95, limb=.90, foot=.95, sh=(.160, 1.386, -.014), el=(.208, 1.120, -.030), wr=(.226, .885, .040)), lods=(11000, 2300, 560))
    h.arm(1); h.arm(-1); h.legs(); h.finish_head()
    h.hair('topknot')
    dhoti(h, hem=.42, seed=5.0, border=RED)
    sash(h, color=GREEN, w=.024, side=1, long=.22)
    h.earrings(.009); h.necklace(1.455, .10, .0045)
    h.bangles(1, 1); h.bangles(-1, 1)
    h.limbs(); h.details()
    h.fig.meta['scale'] = .68
    return h.fig


# ------------------------------------------------------------------ seated figures
SEAT = .79        # ground level, in standing coordinates, for a cross-legged figure


def cross_legged(h, border=None, color=CLOTH, tint=1.0, seed=0.0, foot_out=True, wide=1.0):
    """drape and legs of a cross-legged sitter"""
    J = h.J
    g = J['hipy'] - .115          # ground in standing coordinates
    sk, li = h.skin, J.get('limb', 1.0)
    kx = .335 * wide * (1.0 if not h.female else .92)
    f = .96 if h.female else 1.0
    kn = lambda s_: np.array([s_ * kx, g + .082, .235])
    an = {1: np.array([-.085, g + .058, .235]), -1: np.array([.095, g + .055, .335])}
    for s_ in (1, -1):
        L = Layer('leg', h.skinc)
        L.add(loft([kn(s_), kn(s_) * .5 + an[s_] * .5 + [0, .010, .012], an[s_]], np.array([.055, .052, .034]) * f, np.array([.058, .052, .034]) * f, n=4, front=(0, 1, 0)))
        fp = foot(0, 0, 0, s_, .92 * f, 0)
        d = np.array([-s_ * .94, -.05, .30]); up = np.array([-.10 * s_, .55, .82])
        x = np.cross(up, d); x /= np.linalg.norm(x); d = d / np.linalg.norm(d); u = np.cross(d, x)
        R = A(np.stack([x, u, d], 1))
        L.add(xf(fp, R, an[s_] + np.array([0, -.028, -.035])), .02)
        pr = L.prim(np.minimum(kn(s_), an[s_]) - .20, np.maximum(kn(s_), an[s_]) + .20)
        sk.add(pr, .01); h.legs_l.add(pr)
    top = J['hipy'] + .115
    lay = h.fig.layer('dhoti', color, tint)
    b = Layer('b', color)
    b.add(shell(h.torso, .014, lambda p: np.maximum(p[:, 1] - top, g - .02 - p[:, 1]), (-.30, g - .02, -.26), (.30, top + .02, .30 + h.belly),
                lambda p: .0055 * ridge((p[:, 1] - .16 * np.abs(p[:, 0]) + .05 * np.cos(p[:, 0] * 9)) * 170 + .5 * wob(p, 9, seed)) * step(top, top - .05, p[:, 1])))

    def fo(sd):
        def fold(u, th, p):
            c = np.sqrt((p[:, 0] - sd * .07) ** 2 + (p[:, 2] + .02) ** 2) + .05 * np.cos(th * 2) + .010 * wob(p, 7, seed)
            return .0095 * ridge(c * 2 * PI / .062, 1.8) * step(.05, .3, u) * step(1.0, .80, u)
        return fold
    for s_ in (1, -1):
        b.add(loft([(s_ * .075, J['hipy'] + .005, -.010), (s_ * .20, g + .115, .110), tuple(kn(s_) + [0, .004, .004])], np.array([.105, .102, .082]) * f * li, np.array([.105, .098, .078]) * f * li, n=6, front=(0, 1, 0), disp=fo(s_), dmax=.014), .03)
        cut = .62 if s_ < 0 else .70
        e = kn(s_) * (1 - cut) + an[s_] * cut
        b.add(loft([tuple(kn(s_) + [0, .004, .004]), tuple((kn(s_) + e) / 2 + [0, .010, .012]), tuple(e)], np.array([.080, .072, .064]) * f, np.array([.078, .070, .060]) * f, n=6, front=(0, 1, 0), disp=fo(s_), dmax=.014, cap=.3), .03)
    # cloth stretched across the lap and pooling on the floor
    b.add(ell((0, g + .075, .110), (.205, .062, .150)), .05)

    def pool(p):
        a = np.arctan2(p[:, 0], p[:, 2] - .12)
        r = np.sqrt((p[:, 0] / 1.32) ** 2 + ((p[:, 2] - .12) / 1.0) ** 2)
        R_ = .275 + .012 * np.cos(9 * a + seed) + .006 * np.cos(17 * a)
        top_ = .010 + .012 * ridge(a * 15 + 1.2 * np.sin(3 * a + seed), 1.5) * step(.10, .24, r) + .02 * step(.24, .10, r)
        return np.maximum(r - R_, p[:, 1] - g - top_) * .8
    b.add(Prim(pool, (-.42, g - .02, -.20), (.42, g + .06, .44)), .018)
    b.sub(expr(lambda p: p[:, 1] - g, (-.8, g - .2, -.8), (.8, g + .01, .8)))
    # leave the crossed feet showing
    lay.add(b.prim((-.50, g - .02, -.30), (.50, top + .03, .52)))
    if border is not None:
        lay.paint(lambda p, n: ((p[:, 1] < g + .035) & (np.sqrt((p[:, 0] / 1.32) ** 2 + (p[:, 2] - .12) ** 2) > .247)), border, 0.0, hard=True)
    h.dh_top = top
    h.fig.meta['shift'] = (0, -g, 0)
    h.fig.meta['floor'] = h.ground = g
    return g


def cushion(h, g, color=MAROON, r=.42, t=.07, z=.10):
    L = h.fig.layer('cushion', color)
    L.add(box((0, g - t / 2, z), (r, t / 2, r * .80), t * .48))
    L.paint(lambda p, n: np.abs(p[:, 1] - g + t / 2) < .009, GOLD, hard=True)
    h.fig.meta['shift'] = (0, -(g - t), 0)
    h.fig.meta['floor'] = g - t


def sitter(name, female=False, arms=(), **k):
    lods = k.pop('lods', (12500, 2500, 600))
    h = Human(name, female=female, lods=lods, **k)
    return h


def musician_mridangam():
    h = sitter('musician_mridangam', skin='deep', head=dict(tilak='urdhva'))
    c = np.array([0, 1.055, .300])
    hl = .300
    h.arm(1, el=(.345, 1.150, .035), wr=(.362, 1.120, .235), D=(-.22, -.05, 1), N=(1, .15, .2), curl=(6, 8, 6), thumb=(10, 0))
    h.arm(-1, el=(-.350, 1.150, .035), wr=(-.385, 1.150, .230), D=(.38, -.02, 1), N=(-1, .2, .35), curl=(8, 10, 8), thumb=(10, 0))
    g = cross_legged(h, border=RED, seed=1.0)
    h.finish_head(); h.hair('topknot'); h.moustache()
    d = h.fig.layer('drum', srgb(140, 72, 38))
    R = eul(z=90)

    def barrel(p):
        x = p[:, 0] - c[0]
        r = np.sqrt((p[:, 1] - c[1]) ** 2 + (p[:, 2] - c[2]) ** 2)
        u = np.clip(x / hl, -1, 1)
        rr = .150 - .050 * np.abs(u + .12) ** 2.2
        a = np.arctan2(p[:, 1] - c[1], p[:, 2] - c[2])
        lace = .0032 * step(.75, .95, np.abs(np.cos(a * 9 + 3.0 * np.abs(((u * 2) % 2) - 1)))) * (np.abs(u) < .84)
        return np.maximum((r - rr - lace) * .9, np.abs(x) - hl)
    d.add(Prim(barrel, c - [hl, .16, .16], c + [hl, .16, .16]))
    d.paint(lambda p, n: (np.abs(p[:, 0]) > hl - .004) & (np.sqrt((p[:, 1] - c[1]) ** 2 + (p[:, 2] - c[2]) ** 2) < .045), srgb(26, 20, 18), hard=True)
    d.paint(lambda p, n: np.abs(p[:, 0]) > hl - .004, srgb(226, 204, 168), hard=True)
    d.paint(lambda p, n: np.abs(p[:, 0]) > hl - .030, srgb(196, 160, 112), hard=True)
    d.paint(lambda p, n: .7 * step(.75, .95, np.abs(np.cos(np.arctan2(p[:, 1] - c[1], p[:, 2] - c[2]) * 9 + 3.0 * np.abs((((p[:, 0] / hl) * 2) % 2) - 1)))), srgb(222, 196, 152))
    sash(h, color=GREEN, w=.026, side=-1, long=.02, ends=False)
    swag_back(h, OCHRE, RED)
    h.earrings(.010); h.necklace(1.455, .12, .0045); h.bangles(1, 1); h.bangles(-1, 1, armlet=True)
    h.limbs(legs=0, arms=(0, 0)); h.details()
    return h.fig


def swag_back(h, color, border, side=1):
    """short uttariya: over the left shoulder, ends tucked behind"""
    sy = h.J['sh'][1]
    x = side * .110
    pts = [(-x * .55, sy - .30, .14), (-.01, sy - .18, .14), (x * .80, sy - .04, .12), (x, sy + .060, .01), (x, sy - .01, -.10), (x * .95, sy - .22, -.15), (x * .9, sy - .46, -.165, 1)]
    return shawl(h, pts, [.036, .045, .052, .055, .060, .066, .070], color=color, tint=0, border=border, seed=1.5, nrm={6: (0, 0, -1)})


def musician_vina():
    h = sitter('musician_vina', skin='wheat', head=dict(old=True, tilak='urdhva'), hair=srgb(150, 144, 136))
    a, b = np.array([-.47, 1.215, .340]), np.array([.40, 1.560, .115])
    P = lambda t: a + (b - a) * t
    h.arm(1, el=(.300, 1.150, .085), wr=(.200, 1.335, .215), D=(-.45, .82, .10), N=(.35, .10, .95), curl=(34, 46, 30), thumb=(-10, 30))
    h.arm(-1, el=(-.340, 1.160, .055), wr=(-.225, 1.245, .250), D=(.75, .20, .40), N=(-.25, .10, 1), curl=(28, 40, 26), thumb=(0, 20))
    g = cross_legged(h, border=OCHRE, seed=3.0)
    h.finish_head(); h.hair('lowbun'); h.beard(srgb(196, 190, 180), length=.06)
    v = h.fig.layer('vina', srgb(150, 84, 42))
    v.add(cone(a, b, .021, .021))
    v.add(tube([a, a + [-.04, -.012, .015], a + [-.075, -.045, .02]], [.021, .023, .013], 4), .01)
    v.add(ell(b + [.02, .008, -.006], (.030, .028, .028)), .01)
    go = h.fig.layer('gourd', srgb(206, 140, 62))
    ax = (b - a) / np.linalg.norm(b - a)
    for t, off, r in ((.17, np.array([.01, -.128, -.025]), .125), (.90, np.array([.02, -.055, -.115]), .118)):
        c = P(t) + off
        rib = ell(c, (r, r * .96, r))
        go.add(Prim(lambda p, c=c, rib=rib: rib.fn(p) - .0025 * np.cos(np.arctan2(p[:, 2] - c[2], p[:, 0] - c[0]) * 12), rib.lo - .004, rib.hi + .004))
        v.add(cone(P(t), c, .024, .030), .012)
    st = h.fig.layer('string', srgb(236, 214, 160))
    nrm = np.cross(ax, np.cross([0, .4, 1.], ax)); nrm /= np.linalg.norm(nrm)
    st.add(cone(P(.02) + nrm * .036, P(.97) + nrm * .030, .0030, .0030))
    for t in np.linspace(.32, .86, 9):
        v.add(xf(box((0, 0, 0), (.020, .003, .013), .002), basis(np.cross(ax, nrm), ax), P(t) + nrm * .022))
    swag_back(h, WHITE, OCHRE)
    h.earrings(.009); h.necklace(1.455, .13, .0048, layer=h.fig.layer('tulasi', srgb(120, 78, 46))); h.bangles(-1, 1)
    h.limbs(legs=0, arms=(0, 0), head=0); h.details()
    return h.fig


def musician_flute():
    """an elderly flautist, standing; plainly a townsman"""
    h = Human('musician_flute', skin='brown', girth=1.02, belly=.012, head=dict(old=True, tilak='line'), hair=srgb(140, 134, 128))
    m = np.array([0, 1.546, .122])
    e = np.array([-.56, 1.500, .190])
    h.arm(1, el=(.215, 1.180, .150), wr=(.010, 1.445, .235), D=(-.86, .42, -.12), N=(.05, .12, 1), curl=(26, 34, 24), thumb=(10, 30))
    h.arm(-1, el=(-.400, 1.225, .040), wr=(-.375, 1.425, .175), D=(.28, .88, .12), N=(-.10, .10, -1), curl=(30, 40, 26), thumb=(10, 30))
    h.legs(); h.finish_head()
    h.hair('short'); h.beard(srgb(200, 194, 184), length=.045)
    dhoti(h, hem=.16, border=INDIGO, seed=6.0)
    sash(h, color=INDIGO, side=1, w=.026)
    both_shoulders(h, .056, color=OCHRE, tint=0, border=MAROON, seed=1)
    h.turban(1.0, knob='tail', jewel=False)
    f = h.fig.layer('flute', srgb(196, 150, 84))
    f.add(cone(m + (m - e) * .07, e, .0120, .0110))
    f.paint(lambda p, n: (np.abs(p[:, 0] + .10) < .006) | (np.abs(p[:, 0] + .53) < .008) | (np.abs(p[:, 0] - .030) < .005), srgb(150, 40, 34), hard=True)
    h.earrings(.009); h.bangles(1, 1); h.bangles(-1, 1)
    h.limbs(legs=0, arms=(0, 0), head=0); h.details()
    return h.fig


def musician_cymbals():
    h = Human('musician_cymbals', skin='wheat', head=dict(tilak='urdhva'))
    for s_ in (1, -1):
        h.arm(s_, el=(s_ * .262, 1.130, .060), wr=(s_ * .125, 1.205, .255), D=(-s_ * .38, .42, .70), N=(s_ * .85, .30, .10), curl=(34, 48, 34), thumb=(-10, 30))
    h.legs(); h.finish_head(); h.hair('topknot'); h.moustache()
    dhoti(h, hem=.15, border=GREEN, seed=7.0)
    sash(h, color=OCHRE, side=-1, w=.026)
    swag_front(h, 1, .064, color=WHITE, tint=0, border=GREEN, seed=2)
    cy = h.fig.layer('gold', GOLD, 0, 1.0)
    for s_ in (1, -1):
        c = np.array([s_ * .030, 1.285, .365])
        R = eul(z=-90 * s_, y=0)
        cy.add(cyl(c, .062, .0045, .002, R))
        cy.add(ell(c + [s_ * .008, 0, 0], (.016, .026, .026)), .004)
    h.earrings(.010); h.necklace(1.455, .15, .0045); h.bangles(1, 1); h.bangles(-1, 1)
    h.limbs(legs=0, arms=(0, 0)); h.details()
    return h.fig


def merchant_seated():
    h = sitter('merchant_seated', skin='wheat', belly=.045, girth=1.08, head=dict(tilak='urdhva'))
    h.arm(1, el=(.330, 1.130, .040), wr=(.330, 1.015, .250), D=(-.05, -.45, .9), N=(.1, .95, .4), curl=(14, 20, 14), thumb=(10, 0))
    h.arm(-1, el=(-.290, 1.110, .030), wr=(-.225, 1.130, .270), D=(.10, .20, 1), N=(-.15, -1, .1), curl=(16, 24, 18), thumb=(15, 0))
    g = cross_legged(h, border=GOLD, seed=2.0)
    h.finish_head(); h.hair('short'); h.moustache()
    sash(h, color=MAROON, side=-1, long=.02, ends=False)
    both_shoulders_short(h, IVORY, GOLD)
    h.turban(1.0, knob='front')
    h.earrings(.013); h.necklace(1.455, .14, .0052); h.necklace(1.45, .22, .0040, pend=.014)
    h.bangles(1, 2, armlet=True); h.bangles(-1, 2, armlet=True)
    cushion(h, g)
    h.fig.meta['bands'] = (.0525, 1e3)
    h.fig.meta['voxel'] = 1.3        # finer sampling opens tunnels between shawl and belly that block the far LOD
    h.limbs(legs=0, arms=(0, 0)); h.details()
    return h.fig


def both_shoulders_short(h, color, border, w=.056):
    sy = h.J['sh'][1]; b = h.belly; x = .105
    pts = [(-x * 1.1, sy - .36, .172 + b, 1), (-x, sy - .20, .165 + b * .6), (-x * .92, sy + .02, .07), (-.075, sy + .075, -.05), (0, sy + .045, -.115), (.075, sy + .075, -.05), (x * .92, sy + .02, .07), (x, sy - .20, .165 + b * .6), (x * 1.1, sy - .40, .172 + b, 1)]
    return shawl(h, pts, w, color=color, tint=0, border=border, off=.022, nrm={0: (0, .2, 1), 8: (0, .2, 1)})


def flower_seller_seated():
    h = sitter('flower_seller_seated', female=True, skin='brown', head=dict(tilak='bindi'))
    sy = h.J['sh'][1]
    h.arm(1, el=(.262, 1.050, .050), wr=(.150, 1.075, .240), D=(-.45, .10, .85), N=(.35, .85, -.2), curl=(30, 42, 30), thumb=(-10, 30))
    h.arm(-1, el=(-.262, 1.060, .045), wr=(-.165, 1.150, .225), D=(.40, .25, .85), N=(-.35, .85, -.2), curl=(34, 46, 30), thumb=(-10, 30))
    g = cross_legged(h, border=RED, seed=4.0)
    h.finish_head(); h.hair('bun', flowers=JASMINE)
    bodice(h, INDIGO, border=GOLD)
    pallu(h, border=RED, hang=.50, seed=5.0)
    # garland being strung
    rng = np.random.default_rng(8)
    path = crom([(-.085, 1.165, .335), (-.045, 1.085, .375), (.010, 1.045, .385), (.060, 1.060, .365), (.085, 1.095, .345), (.105, 1.020, .375), (.105, .920, .395), (.075, g + .11, .425)], 8)
    cu = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))])
    L1, L2 = h.fig.layer('g1', JASMINE), h.fig.layer('g2', srgb(214, 70, 50))
    for i, s_ in enumerate(np.arange(0, cu[-1], .021)):
        q = [np.interp(s_, cu, path[:, k]) for k in range(3)]
        (L2 if i % 5 == 4 else L1).add(ell(q, (.0150, .0140, .0150)), .002)
    # broad basket in front
    bc = np.array([-.03, g + .055, .610])
    b = h.fig.layer('basket', srgb(176, 128, 72))
    cy = cyl(bc, .150, .055, .012, r2=.195)
    b.add(Prim(lambda p: cy.fn(p) - .0028 * np.cos((p[:, 1] - bc[1]) * 2 * PI / .0155), cy.lo - .004, cy.hi + .004))
    b.add(torus(bc + [0, .054, 0], .193, .010), .004)
    b.sub(ell(bc + [0, .062, 0], (.178, .05, .178)), .004)
    for nm, col, n_ in (('f1', LOTUS, 13), ('f2', JASMINE, 13), ('f3', srgb(206, 52, 40), 10), ('f4', srgb(88, 118, 56), 8)):
        l = h.fig.layer(nm, col)
        for _ in range(n_):
            r, a = .155 * np.sqrt(rng.random()), rng.random() * 6.28
            l.add(ell(bc + [r * np.cos(a), .054 + .045 * (1 - (r / .16) ** 2) + rng.random() * .010, r * np.sin(a)], (.030, .020, .030)), .004)
    h.earrings(.012); h.necklace(1.352, .07, .0044); h.bangles(1, 4); h.bangles(-1, 4)
    h.limbs(legs=0, arms=(0, 0)); h.details()
    return h.fig


def devotee_folded_hands():
    h = Human('devotee_folded_hands', skin='brown', head=dict(tilak='urdhva'), J=dict(eye=(0, 1.600, .030)), headR=eul(x=10))
    for s_ in (1, -1):
        h.arm(s_, el=(s_ * .262, 1.135, .040), wr=(s_ * .031, 1.215, .195), D=(-s_ * .085, .90, .38), N=(s_ * 1, .10, .02), curl=(1, 2, 1), thumb=(34, -10), spread=-2.2)
    h.legs(); h.finish_head(); h.hair('topknot')
    dhoti(h, hem=.13, border=OCHRE, seed=8.0)
    both_shoulders(h, .062, color=IVORY, tint=0, border=OCHRE, seed=4)
    h.necklace(1.455, .12, .0048, layer=h.fig.layer('tulasi', srgb(120, 78, 46)))
    h.earrings(.009)
    h.limbs(legs=0, arms=(0, 0)); h.details()
    return h.fig


def rower_seated():
    """on a thwart 0.42 m above the boards; hands closed on an oar handle lying along X"""
    h = sitter('rower_seated', skin='deep', girth=1.03, J=dict(limb=1.04), lods=(12000, 2400, 560))
    G = .385                    # boards, in standing coordinates
    grip = np.array([0, 1.140, .468])
    for s_ in (1, -1):
        h.arm(s_, el=(s_ * .235, 1.150, .165), wr=(s_ * .150, 1.168, .385), D=(-s_ * .05, .10, 1), N=(0, 1, -.1), curl=(74, 82, 52), thumb=(-34, 80))
    sk = h.skin
    lay = h.fig.layer('dhoti', CLOTH, 1.0)
    b = Layer('b', CLOTH)
    top = 1.02
    b.add(shell(h.torso, .014, lambda p: np.maximum(p[:, 1] - top, .72 - p[:, 1]), (-.30, .70, -.26), (.30, top + .02, .30), lambda p: .005 * ridge((p[:, 1] - .16 * np.abs(p[:, 0])) * 170 + .5 * wob(p, 9))))
    for s_ in (1, -1):
        hp, kn, an = np.array([s_ * .085, .885, .0]), np.array([s_ * .125, .878, .405]), np.array([s_ * .115, G + .085, .455])
        L = Layer('leg', h.skinc)
        L.add(loft([hp, (hp + kn) / 2, kn], [.080, .072, .054], [.080, .072, .056], n=4, front=(0, 1, 0)))
        c = an - kn
        L.add(loft([kn, kn + c * .3 + [0, 0, -.014], kn + c * .7, an], [.052, .056, .041, .032], [.052, .047, .038, .034], [.052, .064, .043, .035], n=4), .02)
        L.add(foot(an[0], G, an[2], s_, 1.0, 5), .02)
        pr = L.prim(np.minimum(hp, an) - [.12, .10, .12], np.maximum(hp, an) + [.12, .12, .22])
        sk.add(pr, .03); h.legs_l.add(pr)

        def fo(u, th, p, s_=s_):
            c_ = p[:, 2] + .05 * np.cos(th - s_ * .8) + .012 * np.sin(p[:, 2] * 24 + s_)
            return .0085 * ridge(c_ * 2 * PI / .064, 1.9) * step(.0, .2, u)
        b.add(loft([hp, (hp + kn) / 2, kn + [0, .004, .010], kn + [0, -.055, .040]], [.100, .092, .076, .078], [.098, .090, .074, .070], [.10, .098, .090, .066], n=6, front='yz', disp=fo, dmax=.014, cap=.4), .035)
    b.add(ell((0, .845, .17), (.10, .035, .17)), .05)
    lay.add(b.prim((-.34, .69, -.30), (.34, top + .02, .56)))
    lay.paint(lambda p, n: (p[:, 2] > .425) & (p[:, 1] < .842), INDIGO, 0.0, hard=True)
    h.dh_top = top
    h.finish_head(); h.hair('short'); h.moustache()
    sash(h, color=RED, side=1, w=.024, ends=False)
    h.turban(1.0, knob='tail', jewel=False)
    h.necklace(1.455, .10, .0036, layer=h.fig.layer('cord', srgb(70, 40, 28)))
    h.bangles(-1, 1)
    h.fig.meta['shift'] = (0, -G, 0)

    def limb(p, lid):
        out = np.zeros((len(p), 4), F)
        w = step(.90, 1.10, p[:, 1]) * ((p[:, 2] < .33) | (p[:, 1] > 1.04))
        m = w > 0
        out[m] = np.stack([np.full(m.sum(), 5, F), w[m].astype(F), np.full(m.sum(), .90, F), np.zeros(m.sum(), F)], 1)
        return out
    h.fig.limb = limb; h.details()
    h.fig.meta['note'] = 'oar handle axis X through (0, %.3f, %.3f)' % (grip[1] - G, grip[2])
    return h.fig


def rower_oar():
    """prop for rower_seated: origin at the middle of the grip, shaft along +X, blade at the far end"""
    f = Figure('rower_oar', .008, (700, 260, 90))
    w = f.layer('oar', srgb(134, 92, 56))
    w.add(cone((-.30, 0, 0), (2.35, 0, 0), .0190, .0230))
    w.add(sphere((-.30, 0, 0), .026), .01)

    def blade(p):
        t = np.clip((p[:, 0] - 2.20) / .80, 0, 1)
        hw = .085 * np.sin(PI * np.clip(t * .86 + .06, 0, 1)) ** .55
        return smax(np.abs(p[:, 1]) - hw, smax(np.abs(p[:, 2]) - .013, np.abs(p[:, 0] - 2.60) - .40, .01), .012) * .8
    w.add(Prim(blade, (2.18, -.10, -.02), (3.02, .10, .02)), .02)
    w.paint(lambda p, n: (np.abs(p[:, 0] - 2.28) < .035) | (np.abs(p[:, 0] - 2.40) < .012), srgb(156, 44, 36), hard=True)
    w.paint(lambda p, n: .5 * step(.55, .75, p[:, 0]) * step(.95, .75, p[:, 0]), srgb(70, 50, 36))
    f.ground = False
    return f


FIGURES = dict(man_a=man_a, man_b=man_b, man_elder=man_elder, man_brahmin=man_brahmin, guard=guard, woman_a=woman_a, woman_b=woman_b, woman_c=woman_c,
               girl=girl, boy=boy, musician_mridangam=musician_mridangam, musician_vina=musician_vina, musician_flute=musician_flute, musician_cymbals=musician_cymbals,
               merchant_seated=merchant_seated, flower_seller_seated=flower_seller_seated, devotee_folded_hands=devotee_folded_hands, rower_seated=rower_seated, rower_oar=rower_oar)
