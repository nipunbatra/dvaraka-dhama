"""Peafowl, swan, sarus crane, dove."""
import numpy as np
from sdf import *
from human import KOHL

PI = np.pi
BLUE = srgb(18, 62, 140)
TEAL = srgb(16, 118, 112)
EMER = srgb(34, 120, 62)
BRONZE = srgb(150, 118, 48)
COPPER = srgb(168, 92, 40)


def finish_limb(fig, parts):
    """parts: list of (part, fn(p)->weight, y, z)"""
    def f(p, lid):
        out = np.zeros((len(p), 4), F)
        for part, fn, y, z in parts:
            w = fn(p); m = w > 0
            out[m] = np.stack([np.full(m.sum(), part, F), w[m].astype(F), np.full(m.sum(), y, F), np.full(m.sum(), z, F)], 1)
        return out
    fig.limb = f


def birdfoot(L, x, z, s, web=False, y=0.0):
    toes = [(0, 1.0), (-28, .82), (28, .82), (180, .45)]
    for a, l in toes:
        a = np.radians(a)
        L.add(tube([(x, y + .012 * s, z), (x + np.sin(a) * .035 * s * l, y + .010 * s, z + np.cos(a) * .035 * s * l), (x + np.sin(a) * .070 * s * l, y + .004 * s, z + np.cos(a) * .070 * s * l)],
                   [.0075 * s, .0062 * s, .0030 * s], 3), .004 * s)


# ------------------------------------------------------------------ peacock
def peacock_body(name, h, lods, open_=False):
    """standing bird, body centre at z=0; back height about .62 m"""
    PAD[0] = .08
    fig = Figure(name, h, lods)
    sk = fig.layer('body', BLUE)
    B = Layer('b', BLUE)
    tilt = 0.0
    B.add(loft([(0, .455, -.235), (0, .465, -.12), (0, .475, .02), (0, .500, .125), (0, .560, .185)], [.045, .088, .112, .098, .062], [.045, .080, .092, .098, .066], [.045, .085, .108, .100, .064], front='yz', n=6))
    nk = [(0, .530, .150), (0, .660, .205), (0, .790, .185), (0, .900, .165), (0, .975, .200)]
    B.add(loft(nk, [.066, .042, .029, .0235, .024], [.070, .044, .030, .0245, .025], n=6, front='-yz'), .06)
    B.add(ell((0, .992, .214), (.0255, .028, .036)), .02)
    B.add2(ell((.062, .40, -.02), (.040, .085, .060)), .035)
    sk.add(B.prim((-.22, .24, -.40), (.22, 1.06, .32)))
    # feather texture: scale-like tone on the back and breast
    sk.paint(lambda p, n: step(.62, .50, p[:, 1]) * step(.13, .03, p[:, 2]) * step(.42, .50, p[:, 1]), EMER)
    sk.paint(lambda p, n: .75 * step(.47, .40, p[:, 1]), srgb(30, 38, 44))
    sk.paint(lambda p, n: .45 * (np.cos(p[:, 1] * 230 + 2.5 * np.cos(np.arctan2(p[:, 0], p[:, 2] - .1) * 9)) > .3) * (p[:, 1] > .50) * (p[:, 1] < .92), srgb(28, 128, 176))
    sk.paint(lambda p, n: ((np.abs(p[:, 0]) > .012) & (((p[:, 2] - .222) / .024) ** 2 + ((p[:, 1] - 1.0085) / .0050) ** 2 < 1)) | ((np.abs(p[:, 0]) > .010) & (((p[:, 2] - .220) / .020) ** 2 + ((p[:, 1] - .9835) / .0065) ** 2 < 1)), srgb(238, 236, 226), hard=True)
    ey = fig.layer('eye', srgb(24, 16, 12))
    ey.add2(ell((.0205, .9965, .2260), (.0060, .0052, .0062)))
    bk = fig.layer('beak', srgb(120, 108, 92))
    bk.add(tube([(0, .992, .238), (0, .990, .262), (0, .980, .283)], [.0115, .0080, .0022], 5))
    # crest: a fan of wire-like stems with blue tips
    cr = fig.layer('crest', srgb(24, 70, 130))
    for i in range(7):
        a = np.radians((i - 3) * 13)
        d = np.array([.012 * np.sin(a) * 1.0, np.cos(a), np.sin(a)])
        b = np.array([0, 1.012, .206]); t = b + d * .062
        cr.add(cone(b, t, .0034, .0030)); cr.add(ell(t + d * .008, (.0055, .0125, .0095), rot('x', np.degrees(a))), .002)
    # wing: barred buff and brown coverts, chestnut primaries
    wg = fig.layer('wing', srgb(186, 168, 132))
    O = [(.115, .02), (.09, .085), (.0, .098), (-.12, .075), (-.25, .030), (-.33, -.018), (-.24, -.045), (-.10, -.068), (.03, -.062)]
    for sx in (1, -1):
        pl = plate([(-u, v) for u, v in O], .010, eul(y=90), (0, 0, 0), None, taper=.3)
        base = Prim(B.__call__, (-.22, .24, -.42), (.22, .70, .32))

        def w(p, sx=sx):
            q = p.copy(); q[:, 0] = 0
            d2 = pl.fn(q - A([0, .505, .005]))
            fe = .0025 * np.cos((p[:, 1] - .505 + .55 * (p[:, 2])) * 210) * step(.0, -.1, p[:, 2])
            thick = np.maximum(np.abs(p[:, 0]) - (.114 - .33 * np.maximum(-p[:, 2] - .05, 0)) - 0, 0) * 0
            return smax(smax(base(p) - F(.014) - fe, d2, .004), -p[:, 0] * sx + F(.02), .004)
        wg.add(Prim(w, (-.16, .40, -.36), (.16, .63, .14)))
    wg.paint(lambda p, n: .72 * (np.cos(p[:, 2] * 175 + 60 * (p[:, 1] - .5) + 1.6 * np.sin(p[:, 1] * 120)) > .1), srgb(52, 42, 34))
    wg.paint(lambda p, n: step(-.06, -.12, p[:, 2] + .5 * (p[:, 1] - .5)) * step(.530, .505, p[:, 1]), srgb(150, 84, 44))
    lg = fig.layer('leg', srgb(150, 132, 112))
    for sx in (1, -1):
        lg.add(tube([(sx * .058, .33, -.015), (sx * .056, .225, -.040), (sx * .054, .115, -.020), (sx * .054, .014, -.005)], [.018, .0115, .0085, .0088], 5))
        birdfoot(lg, sx * .054, -.004, 1.05)
        lg.add(cone((sx * .052, .062, -.020), (sx * .050, .058, -.042), .0055, .002), .003)
    return fig, B


EYES = {0: [(0, srgb(12, 18, 70)), (.27, srgb(16, 24, 98)), (.32, srgb(28, 140, 164)), (.54, srgb(26, 146, 142)), (.59, srgb(158, 92, 40)), (.84, srgb(140, 88, 36)), (1.0, srgb(104, 124, 50))],
        1: [(0, srgb(16, 24, 92)), (.34, srgb(26, 130, 158)), (.58, srgb(120, 110, 60)), (1.0, srgb(112, 112, 46))],
        2: [(0, srgb(18, 60, 130)), (.5, srgb(60, 116, 96)), (1.0, srgb(112, 110, 46))]}


def eyespot(P, U, V, N, r, lift, out, seg=10, stretch=1.12, lod=0):
    """concentric-ring 'eye' of a train feather as a slightly domed disc. appends (v, f, c, n)"""
    rings = EYES[lod]
    v, c, n, f = [P + N * lift], [rings[0][1]], [N], []
    for k, (rr, col) in enumerate(rings[1:]):
        for i in range(seg):
            a = i / seg * 2 * PI
            x, y = np.sin(a) * rr, np.cos(a) * rr
            sq = 1 - .30 * max(0, np.cos(a)) ** 6 if k < 2 and lod == 0 else 1.0     # notched heart
            v.append(P + (U * x + V * y * stretch * sq) * r + N * lift * (1 - .7 * rr * rr)); c.append(col); n.append(N + (U * x + V * y) * .35)
    for i in range(seg):
        f.append((0, 1 + (i + 1) % seg, 1 + i))
        for k in range(len(rings) - 2):
            a, b = 1 + k * seg + i, 1 + k * seg + (i + 1) % seg
            f.append((a, b, b + seg)); f.append((a, b + seg, a + seg))
    out.append((np.array(v), np.array(f), np.array(c), np.array(n)))


def merge(parts, flip_check=True):
    vs, fs, cs, ns, o = [], [], [], [], 0
    for v, f, c, n in parts:
        n = n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-9)
        # orient triangles with their normals
        fnn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
        fl = (fnn * n[f].mean(1)).sum(1) < 0
        f = f.copy(); f[fl] = f[fl][:, ::-1]
        vs.append(v); fs.append(f + o); cs.append(c); ns.append(n); o += len(v)
    return dict(v=np.vstack(vs), f=np.vstack(fs), color=np.vstack(cs), n=np.vstack(ns))


def strip(C, U, W, N, col, bow=0.0):
    """feather blade along centre line C (K,3) with half widths W (K), side vectors U, normals N; colours (K,3) at the shaft, darker at the rim"""
    K = len(C)
    v = np.concatenate([C + N * bow, C + U * W[:, None], C - U * W[:, None]])
    c = np.concatenate([col * 1.15, col * .72, col * .72]); n = np.concatenate([N, N + U * .45, N - U * .45])
    f = []
    for i in range(K - 1):
        a, b, d = i, K + i, 2 * K + i
        f += [(a, b, b + 1), (a, b + 1, a + 1), (a, d + 1, d), (a, a + 1, d + 1)]
    return v, np.array(f), np.clip(c, 0, 1), n


def peacock_open():
    fig, B = peacock_body('peacock_open', .0026, (9000, 2200, 420), True)
    fig.layers[0].add(ell((0, .470, -.225), (.075, .078, .060)), .04)
    fan(fig)
    fig.meta['ao'] = .16
    fig.detail = lambda p: 1 + 2.0 * step(.93, .96, p[:, 1])
    finish_limb(fig, [(5, lambda p: step(.60, .86, p[:, 1]) * (p[:, 2] > .02) * (np.abs(p[:, 0]) < .08), .62, .19)])
    # the fan itself stays part 0; its rustle can be driven by the app with height
    return fig


def fan(fig):
    """displayed train: about 150 feathers in staggered rows on a shallow cone, front and back"""
    rng = np.random.default_rng(7)
    base = np.array([0, .47, -.20])
    lean = np.radians(12)
    Rmax = 1.30

    def surf(a, r):
        """a = angle from vertical, r = length along the feather; the fan is a shallow dish leaning forward at the top"""
        x, y = np.sin(a) * r, np.cos(a) * r
        z = .26 * (r / Rmax) ** 2 - .05
        y2 = y * np.cos(lean) - z * np.sin(lean) * 0
        return base + np.array([x, y2, z + y * np.sin(lean) * .35])

    def frame(a, r):
        P = surf(a, r); V = surf(a, r + .01) - P; V /= np.linalg.norm(V)
        U = surf(a + .01, r) - P; U = U - (U @ V) * V; U /= np.linalg.norm(U)
        N = np.cross(V, U); N = N if N[2] > 0 else -N
        return P, U, V, N
    amax = np.radians(104)
    rows = [(1.30, 33, 0), (1.215, 32, 1), (1.12, 31, 0), (1.02, 28, 1), (.91, 25, 0), (.79, 21, 1), (.665, 17, 0), (.53, 12, 1)]
    for lod in (0, 1, 2):
        out = []
        green, gold_ = srgb(44, 108, 54), srgb(120, 116, 46)
        # backing sheets: overlapping barbs, darker, radiating
        nA = (132, 44, 20)[lod]; nR = (10, 5, 4)[lod]
        rs = np.linspace(0, 1, nR) ** .9
        jit = rng.normal(0, 1, nA + 1)
        for side in (1, -1):
            v, c, n, f = [], [], [], []
            for i in range(nA + 1):
                a = -amax + 2 * amax * i / nA
                rim = 1.318 + (.030 * np.abs(np.sin(i * PI / 4)) + .008 * jit[i] if lod == 0 else 0) - .10 * np.abs(a / amax) ** 6
                for k, t in enumerate(rs):
                    P, U, V, N = frame(a, max(t * rim, .02))
                    v.append(P - N * (.012 if side > 0 else .020)); n.append(N * side + U * ((.40 if side > 0 else .16) * np.cos(i * PI) if lod == 0 else 0))
                    if side > 0:
                        base_c = green * (1 - t) * .75 + (gold_ * .62 + green * .38) * t
                        base_c = base_c * (1.18 if i % 2 else .62)
                        if t < .34:
                            base_c = lerp(srgb(20, 74, 96), base_c, t / .34)
                    else:
                        base_c = lerp(srgb(74, 66, 54), srgb(112, 104, 74), t) * (1.45 if i % 4 == 0 else .80 + .12 * jit[i]) * (.72 + .28 * np.cos(t * 9) ** 2)
                    c.append(base_c)
            for i in range(nA):
                for k in range(nR - 1):
                    a0 = i * nR + k; b0 = a0 + nR
                    f += [(a0, a0 + 1, b0 + 1), (a0, b0 + 1, b0)]
            out.append((np.array(v), np.array(f), np.clip(np.array(c), 0, 1), np.array(n)))
        # stiff grey-brown tail feathers propping the fan behind
        if lod < 2:
            for i in range(9 if lod == 0 else 5):
                a = np.radians(-72 + 144 * i / (8 if lod == 0 else 4))
                rr = np.linspace(.06, .62, 5 if lod == 0 else 3)
                fr = [frame(a, r) for r in rr]
                N = -np.array([q[3] for q in fr])
                C = np.array([q[0] for q in fr]) + N * .045; U = np.array([q[1] for q in fr])
                W = np.interp(rr, [.06, .3, .55, .62], [.02, .055, .062, .030])
                out.append(strip(C, U, W, N, np.repeat(srgb(104, 94, 78)[None], len(rr), 0)))
        # train feathers
        for ri, (R, nf, odd) in enumerate(rows):
            if lod == 2 and ri not in (0, 2, 4, 6):
                continue
            m = nf if lod == 0 else (nf * 2 // 3 if lod == 1 else nf // 2 - 2)
            for i in range(m):
                a = (-amax + 2 * amax * (i + .5 * odd + .25) / m) * (1 if R > .6 else .92)
                a += rng.normal(0, .006)
                r = R * (1 - .075 * np.abs(a / amax) ** 6) + rng.normal(0, .008)
                P, U, V, N = frame(a, r)
                size = np.interp(R, [.5, .9, 1.3], [.026, .038, .045]) * (1.0 if lod == 0 else 1.45 if lod == 1 else 2.0)
                lift = .006 + .0035 * (len(rows) - ri)
                if lod == 0:
                    # loose barbs behind each eye
                    rr = np.array([r - .20, r - .10, r - .02, r + .045, r + .066])
                    fr = [frame(a, q) for q in rr]
                    C = np.array([q[0] for q in fr]) + np.array([q[3] for q in fr]) * lift * .75
                    W = np.array([.010, .026, .050, .040, .008]) * (size / .045)
                    if True:
                        out.append(strip(C, np.array([q[1] for q in fr]), W, np.array([q[3] for q in fr]), np.array([green, green * 1.1, gold_, gold_ * 1.05, green])))
                eyespot(P, U, V, N, size, lift + .004, out, seg=(9, 6, 5)[lod], lod=lod)
        # small bronze-green scales at the root of the train
        if lod < 2:
            for ri, (R, nf) in enumerate([(.44, 17), (.36, 15), (.28, 13), (.20, 10)]):
                for i in range(nf if lod == 0 else nf // 2):
                    a = -amax * .95 + 2 * amax * .95 * (i + .5 * (ri % 2) + .25) / (nf if lod == 0 else nf // 2)
                    P, U, V, N = frame(a, R)
                    w = .036 * (1 if lod == 0 else 1.6)
                    vv = np.array([P + N * .034, P + U * w * .9 + N * .024, P + U * w * .5 + V * .048 + N * .022, P + V * .062 + N * .022, P - U * w * .5 + V * .048 + N * .022, P - U * w * .9 + N * .024, P - V * .05 + N * .022])
                    cc = np.array([srgb(60, 150, 90), srgb(24, 88, 62), srgb(150, 126, 52), srgb(160, 130, 56), srgb(150, 126, 52), srgb(24, 88, 62), srgb(16, 78, 84)])
                    nn = np.array([N, N + U * .5, N + V * .4 + U * .3, N + V * .5, N + V * .4 - U * .3, N - U * .5, N])
                    out.append((vv, np.array([(0, k, k % 6 + 1) for k in range(1, 7)]), cc, nn))
        m = merge(out)
        m['lods'] = (lod,)
        fig.extra.append(m)
    fig.lods = tuple(l + len([e for e in fig.extra if i in e['lods']][0]['f']) for i, l in enumerate(fig.lods))


def lerp(a, b, t):
    return np.asarray(a) * (1 - t) + np.asarray(b) * t


def peacock_closed():
    fig, B = peacock_body('peacock_closed', .0028, (9500, 2100, 420))
    # the folded train: long low loft sweeping back to the ground
    tr = fig.layer('train', srgb(58, 110, 52))
    path = [(0, .505, -.08), (0, .485, -.28), (0, .400, -.56), (0, .275, -.90), (0, .160, -1.24), (0, .085, -1.56), (0, .050, -1.78)]
    wx, wz = [.075, .110, .142, .162, .165, .138, .05], [.058, .072, .074, .064, .048, .032, .012]

    def fe(u, th, p):
        return .0075 * np.cos(p[:, 0] * 210 / (1 + 1.2 * u) + 2 * np.sin(u * 14)) * step(.05, .2, u) * step(.98, .7, u) + .0035 * np.cos(u * 95 + 4 * np.cos(p[:, 0] * 60)) * step(.3, .05, u)
    tl = loft(path, wx, wz, np.array(wz) * .7, front='yz', n=8, disp=fe, dmax=.012, sq=2.2)
    tr.add(tl)
    tr.paint(lambda p, n: step(-.20, -.02, p[:, 2]) * 1.0, EMER)
    tr.paint(lambda p, n: .8 * (np.cos(p[:, 2] * 150 + 4 * np.cos(p[:, 0] * 60)) > .35) * step(-.62, -.30, p[:, 2]) * (n[:, 1] > .1), srgb(166, 134, 54))
    tr.paint(lambda p, n: .55 * step(.2, .9, np.cos(p[:, 0] * 260 / (1 + 1.2 * np.clip(-p[:, 2] / 1.8, 0, 1)))) * step(-.25, -.6, p[:, 2]), srgb(136, 122, 52))
    tr.paint(lambda p, n: .8 * (n[:, 1] < -.2), srgb(70, 62, 50))
    # eye-spots laid on the upper surface
    C = crom(path, 8)
    W = crom(np.array(wx), 8)[:, 0]; Hh = crom(np.array(wz), 8)[:, 0]
    rng = np.random.default_rng(3)
    for lod in (0, 1, 2):
        out = []
        rows = 15 if lod == 0 else 7 if lod == 1 else 4
        for ri in range(rows):
            u = np.interp(ri / (rows - 1), [0, 1], [.33, .965])
            s = u * (len(C) - 1); i = int(s); fr = s - i
            c = C[i] * (1 - fr) + C[min(i + 1, len(C) - 1)] * fr
            w = np.interp(s, np.arange(len(W)), W); hh = np.interp(s, np.arange(len(Hh)), Hh)
            T = C[min(i + 1, len(C) - 1)] - C[i]; T = T / np.linalg.norm(T)
            Nn = np.array([0, -T[2], T[1]]); Nn = Nn if Nn[1] > 0 else -Nn
            nf = max(2, int(round(w * 2.2 / .062))) if lod == 0 else max(2, int(round(w * 2 / .10))) if lod == 1 else 2
            for k in range(nf):
                t = (k + .5 * (ri % 2) + .25) / nf * 2 - 1
                t = np.clip(t, -.88, .88)
                phi = t * 1.25
                x = np.sin(phi) * w * 1.02; dy = np.cos(phi) * hh * 1.02
                P = c + np.array([x, 0, 0]) + Nn * (dy + .004) + T * rng.normal(0, .010)
                N = Nn * np.cos(phi) + np.array([np.sin(phi), 0, 0]) * min(1.0, 1.5 * hh / w + .15); N /= np.linalg.norm(N)
                V = T; U = np.cross(V, N); U /= np.linalg.norm(U)
                size = (.026 + .010 * (ri / rows)) * (1, 1.5, 2.2)[lod]
                if lod == 0:
                    rr = np.array([-1.9, -.9, 0, 1.0, 1.45]) * size
                    Cc = P + V * rr[:, None] + N * .001
                    out.append(strip(Cc, np.repeat(U[None], 5, 0), np.array([.3, .8, 1.2, .9, .15]) * size, np.repeat(N[None], 5, 0), np.array([srgb(44, 108, 54), srgb(70, 116, 52), srgb(120, 116, 46), srgb(126, 120, 48), srgb(60, 110, 50)])))
                eyespot(P, U, V, N, size * .86, .006, out, seg=(9, 6, 5)[lod], lod=lod)
        m = merge(out); m['lods'] = (lod,); fig.extra.append(m)
    fig.lods = tuple(l + len([e for e in fig.extra if i in e['lods']][0]['f']) for i, l in enumerate(fig.lods))
    fig.detail = lambda p: 1 + 2.0 * step(.93, .96, p[:, 1]) + .4 * step(-.1, 0, p[:, 2])
    fig.meta['ao'] = .22
    lw = lambda sx: (lambda p: (p[:, 0] * sx > .015) * (p[:, 1] < .33) * step(.33, .22, p[:, 1]) * (p[:, 2] > -.12) * (p[:, 2] < .12))
    finish_limb(fig, [(1, lw(1), .36, -.01), (2, lw(-1), .36, -.01), (5, lambda p: step(.60, .86, p[:, 1]) * (p[:, 2] > .02) * (np.abs(p[:, 0]) < .08), .62, .19)])
    return fig


# ------------------------------------------------------------------ swan
def swan():
    PAD[0] = .12
    fig = Figure('swan', .0045, (9000, 1800, 400))
    W = srgb(240, 238, 230)
    sk = fig.layer('body', W)
    B = Layer('b', W)
    B.add(loft([(0, .16, -.56), (0, .135, -.44), (0, .105, -.22), (0, .095, .04), (0, .105, .26), (0, .15, .385)], [.030, .100, .185, .205, .170, .085], [.030, .085, .135, .150, .130, .075], [.030, .095, .145, .160, .135, .080], front='yz', n=6))
    nk = [(0, .150, .300), (0, .230, .425), (0, .390, .445), (0, .545, .365), (0, .690, .335), (0, .790, .400), (0, .800, .478)]
    B.add(tube(nk, [.095, .064, .046, .038, .035, .036, .037], 8), .08)
    B.add(ell((0, .795, .488), (.036, .038, .055)), .025)
    sk.add(B.prim((-.25, -.12, -.62), (.25, .86, .60)))
    wg = fig.layer('wing', srgb(246, 244, 238))
    for sx in (1, -1):
        def w(p, sx=sx):
            # arched folded wing: a shell over the flank lifted at the back
            z = p[:, 2]
            u = np.clip((.27 - z) / .82, 0, 1)
            yc = .185 + .115 * np.sin(PI * np.clip(u * .92, 0, 1)) ** .8
            hh = .135 * np.sin(PI * np.clip(u * .86 + .10, 0, 1)) ** .75 + .006
            xc = .150 * np.sin(PI * np.clip(u * .80 + .16, 0, 1)) + .012
            q = np.sqrt(((p[:, 0] * sx - xc) / .070) ** 2 + ((p[:, 1] - yc + .035) / hh) ** 2)
            d = (q - 1) * .055
            fe = .0060 * np.cos((p[:, 1] - .42 * (z - .1)) * 2 * PI / .052) * step(.25, .55, u) + .0040 * np.cos(p[:, 1] * 150 + 4 * np.cos(z * 60)) * step(.45, .2, u)
            return smax(d - fe, np.maximum(z - .25, -.60 - z), .03)
        wg.add(Prim(w, (min(0, sx * .26), .0, -.63), (max(0, sx * .26), .40, .28)), .004)
    wg.paint(lambda p, n: .35 * step(.2, -.6, np.cos((p[:, 1] - .42 * (p[:, 2] - .1)) * 2 * PI / .052)) * step(.1, -.1, p[:, 2]), srgb(196, 196, 200))
    sk.paint(lambda p, n: .4 * step(.06, -.02, p[:, 1]), srgb(190, 186, 172))
    tl = fig.layer('tail', srgb(242, 240, 232))
    tl.add(ell((0, .205, -.58), (.075, .018, .105), eul(x=16)))
    bk = fig.layer('beak', srgb(206, 74, 34))
    bk.add(loft([(0, .795, .525), (0, .782, .565), (0, .765, .610), (0, .758, .632)], [.023, .019, .018, .011], [.024, .013, .008, .005], [.014, .010, .007, .004], front='yz', n=5))
    lo = fig.layer('lore', srgb(24, 22, 22))
    lo.add2(tube([(.018, .802, .530), (.029, .806, .508)], [.0095, .0050], 4)); lo.add2(sphere((.0325, .812, .502), .0062))
    fig.ground = False
    fig.meta['ao'] = .30
    fig.detail = lambda p: 1 + 1.6 * step(.70, .74, p[:, 1])
    finish_limb(fig, [(5, lambda p: step(.24, .62, p[:, 1]) * (p[:, 2] > .28), .22, .42)])
    return fig


# ------------------------------------------------------------------ sarus crane
def crane():
    PAD[0] = .10
    fig = Figure('crane', .0042, (9000, 1800, 420))
    G = srgb(176, 180, 184)
    sk = fig.layer('body', G)
    B = Layer('b', G)
    B.add(loft([(0, .80, -.32), (0, .845, -.18), (0, .885, .00), (0, .925, .15), (0, .985, .245)], [.040, .095, .125, .105, .055], [.045, .085, .105, .100, .060], [.040, .090, .125, .110, .055], front='yz', n=6))
    nk = [(0, .955, .200), (0, 1.080, .300), (0, 1.220, .285), (0, 1.360, .250), (0, 1.475, .265), (0, 1.530, .315)]
    B.add(tube(nk, [.062, .040, .029, .025, .0245, .026], 8), .06)
    B.add(ell((0, 1.535, .325), (.0265, .0285, .042)), .018)
    B.add2(ell((.055, .770, -.02), (.038, .100, .055)), .04)
    sk.add(B.prim((-.20, .60, -.42), (.20, 1.60, .42)))
    sk.paint(lambda p, n: .75 * step(1.00, 1.20, p[:, 1]), srgb(232, 230, 224))
    red = lambda p, n: (p[:, 1] > 1.300 + .030 * np.sin(p[:, 0] * 90 + p[:, 2] * 50)) & ~((p[:, 1] > 1.545 - .25 * (p[:, 2] - .33)) & (p[:, 2] > .27))
    sk.paint(red, srgb(176, 40, 30), hard=True)
    wg = fig.layer('wing', srgb(160, 165, 171))
    base = Prim(B.__call__, (-.24, .62, -.46), (.24, 1.05, .30))

    def w(p):
        z = p[:, 2]
        u = np.clip((.16 - z) / .62, 0, 1)
        fe = .0055 * np.cos((p[:, 1] - .30 * z) * 2 * PI / .040) * step(.15, .5, u)
        yb = .815 - .10 * u + .02 * np.cos(z * 60)
        d = smax(base(p) - F(.018) * step(.16, -.02, z) - F(.001) - fe, np.maximum(yb - p[:, 1], z - .16), .008)
        return d
    wg.add(Prim(w, (-.20, .62, -.42), (.20, 1.06, .20)))
    # drooping tertials
    for i in range(7):
        x = (i - 3) * .026
        wg.add(tube([(x, .955 - abs(x) * .5, -.10), (x * 1.5, .895, -.27), (x * 1.6, .790 - .012 * (i % 3), -.42), (x * 1.5, .690 + .02 * (i % 2), -.500)], [.030, .032, .024, .006], 6), .012)
    wg.paint(lambda p, n: step(.02, .15, p[:, 2]), lerp(G, srgb(232, 230, 224), .15))
    wg.paint(lambda p, n: step(-.26, -.42, p[:, 2]) * .75, srgb(82, 86, 94))
    wg.paint(lambda p, n: .35 * step(.2, -.6, np.cos((p[:, 1] - .30 * p[:, 2]) * 2 * PI / .040)), srgb(104, 108, 116))
    bk = fig.layer('beak', srgb(128, 128, 104))
    bk.add(loft([(0, 1.532, .355), (0, 1.522, .420), (0, 1.508, .500), (0, 1.500, .545)], [.0135, .0095, .0065, .0025], [.0140, .0095, .0060, .0025], front='yz', n=4))
    ey = fig.layer('eye', srgb(210, 110, 30)); ey.add2(sphere((.0235, 1.541, .340), .0062))
    lg = fig.layer('leg', srgb(190, 112, 104))
    for sx in (1, -1):
        lg.add(tube([(sx * .055, .700, -.020), (sx * .052, .590, -.030), (sx * .050, .430, -.040), (sx * .050, .400, -.040), (sx * .050, .370, -.036), (sx * .050, .200, -.018), (sx * .050, .014, .0)], [.022, .0125, .0115, .0160, .0115, .0095, .0110], 5))
        birdfoot(lg, sx * .050, .0, 1.5)
    fig.detail = lambda p: 1 + 1.6 * step(1.42, 1.48, p[:, 1])
    lw = lambda sx: (lambda p: (p[:, 0] * sx > .008) * (p[:, 1] < .68) * step(.68, .50, p[:, 1]) * (p[:, 2] > -.13))
    finish_limb(fig, [(1, lw(1), .70, -.02), (2, lw(-1), .70, -.02), (5, lambda p: step(1.0, 1.35, p[:, 1]) * (p[:, 2] > .15), 1.0, .24)])
    return fig


# ------------------------------------------------------------------ dove
def dove():
    PAD[0] = .05
    fig = Figure('dove', .0016, (3200, 900, 220))
    fig.ground = False
    fig.meta['ao'] = .05
    G = srgb(190, 186, 184)
    sk = fig.layer('body', G)
    B = Layer('b', G)
    B.add(loft([(0, .004, -.125), (0, .004, -.075), (0, .000, -.020), (0, .000, .035), (0, .012, .080), (0, .024, .108)], [.014, .026, .037, .036, .023, .017], [.008, .021, .032, .033, .023, .017], [.008, .023, .036, .036, .023, .016], front='yz', n=6))
    B.add(ell((0, .028, .115), (.0165, .0175, .0210)), .010)
    sk.add(B.prim((-.05, -.05, -.14), (.05, .06, .15)))
    sk.paint(lambda p, n: .55 * np.exp(-((p[:, 2] - .070) / .025) ** 2), srgb(150, 122, 146))
    sk.paint(lambda p, n: .35 * step(.0, .8, n[:, 1]), srgb(150, 148, 152))
    bk = fig.layer('beak', srgb(70, 60, 58)); bk.add(cone((0, .026, .133), (0, .022, .150), .0050, .0018))
    ey = fig.layer('eye', srgb(190, 90, 30)); ey.add2(sphere((.0145, .032, .121), .0032))
    # tail fan
    T = Layer('t', G)
    tail = fig.layer('tail', srgb(180, 177, 178))
    O = [(-.013, .0), (-.030, -.055), (-.054, -.110), (-.030, -.123), (0, -.128), (.030, -.123), (.054, -.110), (.030, -.055), (.013, .0)]
    tail.add(plate(O, .0030, basis((1, 0, 0), (0, -.06, 1)), (0, .006, -.095), lambda u, v: .0012 * np.cos(np.arctan2(u, -v + .03) * 24) - .10 * np.abs(u) ** 1.2, .02, taper=.2))
    tail.paint(lambda p, n: step(-.190, -.198, p[:, 2]) * step(-.214, -.206, p[:, 2]), srgb(70, 68, 74))
    wg = fig.layer('wing', srgb(196, 193, 192))
    # wing outline: u outward, v forward; long primaries, bent at the wrist
    O = [(-.006, .042), (.060, .062), (.120, .074), (.165, .062), (.225, .024), (.285, -.030), (.318, -.070), (.290, -.068), (.262, -.078), (.232, -.080), (.200, -.092), (.165, -.092), (.120, -.088), (.070, -.086), (.020, -.072), (-.006, -.050)]

    def bend(u, v):
        return .16 * u - .55 * np.maximum(u - .10, 0) ** 2 * 1.0 - 1.6 * (v - .02) ** 2 + .0014 * np.cos(np.arctan2(u - .02, .16 - v) * 60) * step(.03, -.03, v)
    pl = plate(O, .0034, np.stack([A([1, 0, 0]), A([0, 0, 1]), A([0, -1, 0])], 1) @ rot('y', 0), (.018, .014, .010), lambda u, v: -bend(u, v), .06, taper=.35, smooth=3)
    wg.add2(pl)
    wg.add2(tube([(.016, .014, .040), (.080, .026, .066), (.135, .030, .080), (.170, .030, .068)], [.0105, .0085, .0065, .0030], 5), .010)
    ox = lambda p: np.abs(p[:, 0]) - .018
    wg.paint(lambda p, n: .85 * step(.205, .245, ox(p)) * step(.02, -.02, p[:, 2] - .30 * (.26 - ox(p))), srgb(84, 82, 88))
    for a, b in ((-.034, -.022), (-.062, -.050)):
        wg.paint(lambda p, n, a=a, b=b: .8 * (p[:, 2] > a) * (p[:, 2] < b) * (ox(p) < .13) * (ox(p) > .015) * (n[:, 1] > 0), srgb(70, 68, 76))
    fig.detail = lambda p: 1 + .6 * step(.09, .10, p[:, 2]) * (np.abs(p[:, 0]) < .03)
    ww = lambda sx: (lambda p: step(.024, .055, p[:, 0] * sx))
    finish_limb(fig, [(10, ww(1), .014, .010), (11, ww(-1), .014, .010)])
    return fig


FIGURES = dict(peacock_closed=peacock_closed, peacock_open=peacock_open, swan=swan, crane=crane, dove=dove)
