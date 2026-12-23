"""Small signed-distance-field modelling kit (numpy) used for every creature.

Space is glTF: +X = figure's left, +Y = up, +Z = front. Units: metres.
A Prim is a callable SDF with a bounding box; a Layer is a list of boolean
operations on Prims with one base colour; a Figure is the union of layers.
"""
import json, os, subprocess, sys, tempfile, time
import numpy as np

F = np.float32
HERE = os.path.dirname(os.path.abspath(__file__))


def A(x):
    return np.asarray(x, dtype=F)


def srgb(r, g=None, b=None):
    """0..255 sRGB -> linear float triple."""
    if g is None:
        s = r.lstrip('#')
        r, g, b = (int(s[i:i + 2], 16) for i in (0, 2, 4))
    c = np.array([r, g, b], dtype=np.float64) / 255.0
    return A(np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4))


def smin(a, b, k):
    if k <= 0:
        return np.minimum(a, b)
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.minimum(a, b) - h * h * k * F(0.25)


def smax(a, b, k):
    return -smin(-a, -b, k)


def step(a, b, x):
    """smoothstep"""
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def ridge(phi, p=1.6):
    """rounded ridge / sharp valley profile 0..1 for cloth folds"""
    return (0.5 + 0.5 * np.cos(phi)) ** p


def wob(p, f=1.0, seed=0.0):
    """cheap smooth noise about -1..1"""
    x, y, z = p[:, 0] * f, p[:, 1] * f, p[:, 2] * f
    s = seed
    return (np.sin(1.7 * x + 2.3 * y + 0.9 * z + s) + np.sin(-2.1 * x + 1.3 * y + 2.7 * z + 1.7 * s + 1.1)
            + np.sin(2.9 * x - 1.9 * y + 1.6 * z + 2.3 * s + 2.9)
            + 0.6 * np.sin(5.1 * x + 3.7 * y - 4.3 * z + s * 3.1)) / F(3.0)


class Prim:
    __slots__ = ('fn', 'lo', 'hi')

    def __init__(self, fn, lo, hi):
        self.fn, self.lo, self.hi = fn, A(lo), A(hi)

    def __call__(self, p, pad=0.08):
        q = np.maximum(np.maximum(self.lo - p, p - self.hi), 0)
        bd = np.sqrt((q * q).sum(1))
        near = bd < pad
        n = int(near.sum())
        if n == 0:
            return bd + F(1e-3)
        if n == len(p):
            return self.fn(p).astype(F)
        d = bd + F(1e-3)
        d[near] = self.fn(p[near])
        return d


def rot(axis, deg):
    a = np.radians(deg)
    c, s = np.cos(a), np.sin(a)
    if axis == 'x':
        return A([[1, 0, 0], [0, c, -s], [0, s, c]])
    if axis == 'y':
        return A([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    return A([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def eul(x=0, y=0, z=0):
    """apply x, then y, then z rotation (degrees)"""
    return rot('z', z) @ rot('y', y) @ rot('x', x)


def xf(prim, R=None, t=(0, 0, 0), s=1.0):
    """place a prim modelled at the origin: world = R * (s*local) + t"""
    R = np.eye(3, dtype=F) if R is None else A(R)
    t = A(t)
    c = np.array([[prim.lo[0] if i & 1 else prim.hi[0], prim.lo[1] if i & 2 else prim.hi[1],
                   prim.lo[2] if i & 4 else prim.hi[2]] for i in range(8)], dtype=F) * s
    w = c @ R.T + t
    fn = prim.fn
    return Prim(lambda p: fn(((p - t) @ R) / F(s)) * F(s), w.min(0), w.max(0))


def mir(prim):
    m = A([-1, 1, 1])
    fn = prim.fn
    return Prim(lambda p: fn(p * m), [-prim.hi[0], prim.lo[1], prim.lo[2]], [-prim.lo[0], prim.hi[1], prim.hi[2]])


# ---------------------------------------------------------------- primitives
def sphere(c, r):
    c = A(c)
    return Prim(lambda p: np.sqrt(((p - c) ** 2).sum(1)) - F(r), c - r, c + r)


def _ell(q, r):
    k0 = np.sqrt(((q / r) ** 2).sum(1))
    k1 = np.sqrt(((q / (r * r)) ** 2).sum(1)) + F(1e-9)
    return np.where(k0 < 1e-3, -r.min(), k0 * (k0 - 1) / k1)


def ell(c, r, R=None):
    c, r = A(c), A(r)
    if R is None:
        return Prim(lambda p: _ell(p - c, r), c - r, c + r)
    return xf(Prim(lambda p: _ell(p, r), -r, r), R, c)


def cone(a, b, ra, rb):
    """capsule with linearly varying radius (round cone approximation)"""
    a, b = A(a), A(b)
    ab = b - a
    L2 = float((ab * ab).sum()) + 1e-12
    m = max(ra, rb)

    def fn(p):
        q = p - a
        t = np.clip((q @ ab) / F(L2), 0, 1)
        d = q - t[:, None] * ab
        return np.sqrt((d * d).sum(1)) - (F(ra) + (F(rb) - F(ra)) * t)
    return Prim(fn, np.minimum(a, b) - m, np.maximum(a, b) + m)


def box(c, half, r=0.0, R=None):
    half = A(half)

    def fn(p):
        q = np.abs(p) - (half - F(r))
        return np.sqrt((np.maximum(q, 0) ** 2).sum(1)) + np.minimum(q.max(1), 0) - F(r)
    return xf(Prim(fn, -half, half), R, c)


def cyl(c, r, hh, rd=0.004, R=None, r2=None):
    """cylinder (or cone frustum) along local Y"""
    r2 = r if r2 is None else r2
    m = max(r, r2)

    def fn(p):
        rr = F(r) + (F(r2) - F(r)) * np.clip((p[:, 1] + hh) / (2 * hh), 0, 1)
        dx = np.sqrt(p[:, 0] ** 2 + p[:, 2] ** 2) - (rr - F(rd))
        dy = np.abs(p[:, 1]) - F(hh - rd)
        return np.minimum(np.maximum(dx, dy), 0) + np.sqrt(np.maximum(dx, 0) ** 2 + np.maximum(dy, 0) ** 2) - F(rd)
    return xf(Prim(fn, [-m, -hh, -m], [m, hh, m]), R, c)


def torus(c, r, t, R=None, sx=1.0, sz=1.0, ty=None):
    """ring around local Y; sx, sz squash; ty = vertical radius"""
    ty = ty or t

    def fn(p):
        x, z = p[:, 0] / F(sx), p[:, 2] / F(sz)
        rr = np.sqrt(x * x + z * z) + F(1e-6)
        # true-ish planar distance
        ex, ez = x / rr * F(r * sx), z / rr * F(r * sz)
        dr = np.sqrt((p[:, 0] - ex) ** 2 + (p[:, 2] - ez) ** 2)
        q = np.sqrt((dr / F(t)) ** 2 + (p[:, 1] / F(ty)) ** 2)
        return (q - 1) * F(min(t, ty))
    m = [r * sx + t, ty, r * sz + t]
    return xf(Prim(fn, -A(m), A(m)), R, c)


def crom(P, n=8, closed=False):
    """Catmull-Rom resample. P: (M,D) -> (K,D)"""
    P = np.asarray(P, dtype=np.float64)
    if P.ndim == 1:
        P = P[:, None]
    M = len(P)
    if M == 2 and not closed:
        t = np.linspace(0, 1, n + 1)[:, None]
        return A(P[0] * (1 - t) + P[1] * t)
    if closed:
        Q = np.vstack([P[-1], P, P[0], P[1]])
        segs = M
    else:
        Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
        segs = M - 1
    out = []
    for i in range(segs):
        p0, p1, p2, p3 = Q[i], Q[i + 1], Q[i + 2], Q[i + 3]
        t = np.linspace(0, 1, n, endpoint=False)[:, None]
        out.append(0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t ** 2
                          + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    if not closed:
        out.append(P[-1:])
    return A(np.vstack(out))


def _nearest(p, C):
    """closest point on polyline C: returns param (float index), point, d2"""
    best = np.full(len(p), 1e9, F)
    bi = np.zeros(len(p), F)
    for i in range(len(C) - 1):
        a, ab = C[i], C[i + 1] - C[i]
        L2 = float((ab * ab).sum()) + 1e-12
        q = p - a
        t = np.clip((q @ ab) / F(L2), 0, 1)
        r = q - t[:, None] * ab
        d2 = (r * r).sum(1)
        m = d2 < best
        best[m] = d2[m]
        bi[m] = i + t[m]
    return bi, best


def _lerp(arr, s):
    i = np.minimum(s.astype(np.int32), len(arr) - 2)
    f = (s - i).astype(F)
    if arr.ndim > 1:
        f = f[:, None]
    return arr[i] * (1 - f) + arr[i + 1] * f


def _frames(C, front):
    T = np.gradient(C, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9
    if isinstance(front, str):        # path in the YZ plane: normal = tangent turned by 90 degrees in that plane
        sg = -1.0 if front == '-yz' else 1.0
        return A(T), A(np.stack([T[:, 0] * 0, T[:, 2] * sg, -T[:, 1] * sg], 1)), A(np.cross(T, np.stack([T[:, 0] * 0, T[:, 2] * sg, -T[:, 1] * sg], 1)))
    fr = np.asarray(front, dtype=np.float64)
    if fr.ndim == 1:
        fr = np.repeat(fr[None], len(C), 0)
    N = fr - (fr * T).sum(1, keepdims=True) * T
    N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
    S = np.cross(T, N)
    return A(T), A(N), A(S)


def tube(pts, rad, n=6, closed=False):
    """round tube through points with varying radius"""
    C = crom(pts, n, closed)
    if closed:
        C = np.vstack([C, C[:1]])
    r = np.asarray(rad, dtype=np.float64)
    if r.ndim == 0:
        R = np.full(len(C), float(r), F)
    else:
        R = np.maximum(crom(r, n)[:, 0], 1e-4)
    m = float(R.max())

    def fn(p):
        s, d2 = _nearest(p, C)
        return np.sqrt(d2) - _lerp(R, s)
    return Prim(fn, C.min(0) - m, C.max(0) + m)


def loft(pts, rx, rz=None, rb=None, front=(0, 0, 1), n=6, disp=None, dmax=0.0, sq=2.0, cap=1.0):
    """Generalised cylinder with elliptical sections.
    rx: half width along S = T x front; rz: half depth toward front; rb: toward back (default rz).
    disp(u01, theta, p) adds outward displacement; u01 = 0..1 along the path, theta = 0 at front, + toward S.
    sq: superellipse exponent; cap: roundness of end caps as a fraction of radius."""
    rz = rx if rz is None else rz
    C = crom(pts, n)
    K = len(C)

    def res(r):
        r = np.asarray(r, dtype=np.float64)
        return np.full(K, float(r), F) if r.ndim == 0 else np.maximum(crom(r, n)[:, 0], 1e-4)
    RX, RZ = res(rx), res(rz)
    RB = RZ if rb is None else res(rb)
    fr = front
    if not isinstance(front, str):
        fr = np.asarray(front, dtype=np.float64)
        if fr.ndim == 2:
            fr = crom(fr, n)
    T, N, S = _frames(C, fr)
    m = float(max(RX.max(), RZ.max(), RB.max())) + dmax
    sqf = F(sq)

    def fn(p):
        s, _ = _nearest(p, C)
        c = _lerp(C, s)
        w = p - c
        t_, n_, s_ = _lerp(T, s), _lerp(N, s), _lerp(S, s)
        u, v, a = (w * s_).sum(1), (w * n_).sum(1), (w * t_).sum(1)
        ax = _lerp(RX, s)
        az = np.where(v > 0, _lerp(RZ, s), _lerp(RB, s))
        aa = np.minimum(ax, az) * F(cap)
        if sq == 2.0:
            k0 = np.sqrt((u / ax) ** 2 + (v / az) ** 2 + (a / aa) ** 2) + F(1e-6)
            k1 = np.sqrt((u / ax ** 2) ** 2 + (v / az ** 2) ** 2 + (a / aa ** 2) ** 2) + F(1e-6)
            d = k0 * (k0 - 1) / k1
        else:
            k0 = (np.abs(u / ax) ** sqf + np.abs(v / az) ** sqf + np.abs(a / aa) ** sqf) ** (1 / sqf) + F(1e-6)
            L = np.sqrt(u * u + v * v + a * a)
            d = L * (1 - 1 / k0)
            d = np.where(k0 < 0.3, -np.minimum(ax, az) * 0.5, d)
        d = np.maximum(d, -np.minimum(ax, az))
        if disp is not None:
            d = d - disp(s / F(K - 1), np.arctan2(u, v), p)
        return d
    return Prim(fn, C.min(0) - m, C.max(0) + m)


def ribbon(pts, normals, width, th, n=6, fold=None, dmax=0.0, r=None, over=None, oth=.008):
    """strip of cloth: path, outward normals, half-width(s) and half-thickness.
    fold(u01, x, p) = offset along the normal, x = signed cross position (m).
    over: optional field; the cloth also covers it (thickness oth) wherever it would poke through."""
    C = crom(pts, n)
    K = len(C)
    W = np.asarray(width, dtype=np.float64)
    W = np.full(K, float(W), F) if W.ndim == 0 else np.maximum(crom(W, n)[:, 0], 1e-4)
    nr = np.asarray(normals, dtype=np.float64)
    nr = np.repeat(nr[None], K, 0) if nr.ndim == 1 else crom(nr, n)
    T, N, S = _frames(C, nr)
    m = float(W.max()) + th + dmax + (.03 if over is not None else 0)
    r = th if r is None else r

    def fn(p):
        s, _ = _nearest(p, C)
        w = p - _lerp(C, s)
        t_, n_, s_ = _lerp(T, s), _lerp(N, s), _lerp(S, s)
        u, v, a = (w * s_).sum(1), (w * n_).sum(1), (w * t_).sum(1)
        fo = fold(s / F(K - 1), u, p) if fold is not None else F(0)
        v0 = v
        v = v - fo
        qx, qy, qz = np.abs(u) - (_lerp(W, s) - F(r)), np.abs(v) - F(th - r), np.abs(a)
        o = np.sqrt(np.maximum(qx, 0) ** 2 + np.maximum(qy, 0) ** 2 + qz ** 2)
        d = (o + np.minimum(np.maximum(qx, qy), 0) - F(r)) * F(0.85)
        if over is not None:
            m2 = (np.abs(v0) < .055) & (np.abs(u) < _lerp(W, s) + .01)
            if m2.any():
                e = over(p[m2]) - F(oth) - (fo[m2] * F(.6) if fold is not None else 0)
                g = np.maximum(np.maximum(np.abs(u[m2]) - _lerp(W, s)[m2], np.abs(v0[m2]) - F(.045)), np.abs(a[m2]) - F(.003))
                d[m2] = np.minimum(d[m2], smax(e, g, F(.004)))
        return d
    return Prim(fn, C.min(0) - m, C.max(0) + m)


def expr(fn, lo, hi):
    return Prim(fn, lo, hi)


# ------------------------------------------------------------------- figure
PAD = [0.08]      # culling margin; must exceed the largest blend radius used around a nested part


class Layer:
    def __init__(self, name, color, tint=0.0, metal=0.0, ao=1.0):
        self.name, self.color, self.tint, self.metal = name, A(color), tint, metal
        self.ops, self.paints = [], []

    def add(self, prim, k=0.0):
        self.ops.append((0, prim, k)); return self

    def add2(self, prim, k=0.0):
        self.add(prim, k); return self.add(mir(prim), k)

    def sub(self, prim, k=0.0):
        self.ops.append((1, prim, k)); return self

    def sub2(self, prim, k=0.0):
        self.sub(prim, k); return self.sub(mir(prim), k)

    def inter(self, prim, k=0.0):
        self.ops.append((2, prim, k)); return self

    def paint(self, fn, color=None, tint=None, metal=None, hard=False):
        """fn(p, n) -> mask 0..1 ; color may be a callable(p,n)->Nx3. hard: mesh is cut along mask = 0.5"""
        self.paints.append((fn, color, tint, metal, hard)); return self

    def __call__(self, p):
        d = np.full(len(p), 10.0, F)
        for op, prim, k in self.ops:
            pad = max(PAD[0], 2.5 * k)
            e = prim(p, pad) if isinstance(prim, Prim) else prim(p)
            if op == 0:
                d = smin(d, e, k)
            elif op == 1:
                d = smax(d, -e, k)
            else:
                d = smax(d, e, k)
        return d

    def prim(self, lo, hi):
        """freeze as Prim with explicit bounds"""
        return Prim(self.__call__, lo, hi)


def grad(f, p, e=0.002):
    g = np.empty_like(p)
    for i in range(3):
        o = np.zeros(3, F); o[i] = e
        g[:, i] = f(p + o) - f(p - o)
    return g / (np.linalg.norm(g, axis=1, keepdims=True) + 1e-9)


def project(f, pts, offset=0.0, it=14):
    """push points onto the iso-surface f = offset; returns points, normals"""
    p = A(pts).copy()
    for _ in range(it):
        d = f(p) - F(offset)
        p = p - (0.8 * d)[:, None] * grad(f, p, 0.003)
    return p, grad(f, p, 0.006)


class Figure:
    def __init__(self, name, h, lods=(12000, 2500, 500)):
        self.name, self.h, self.lods = name, h, lods
        self.layers, self.limb, self.detail, self.lock = [], None, None, None
        self.extra = []          # directly built meshes (dicts with v,f,color,tint,metal,limb)
        self.ground = True
        self.fine = []
        self.meta = {}

    def layer(self, *a, **k):
        l = Layer(*a, **k); self.layers.append(l); return l

    def bounds(self):
        lo, hi = np.full(3, 1e9), np.full(3, -1e9)
        for l in self.layers:
            for op, prim, k in l.ops:
                if op == 0 and isinstance(prim, Prim):
                    lo = np.minimum(lo, prim.lo - k * 0.3); hi = np.maximum(hi, prim.hi + k * 0.3)
        return lo, hi

    def field(self, p):
        d = np.full(len(p), 10.0, F)
        for l in self.layers:
            d = np.minimum(d, l(p))
        if 'floor' in self.meta:
            d = np.maximum(d, F(self.meta['floor']) - p[:, 1])
        return d

    def polygonise(self, h=None, iso=0.0):
        """iso > 0 inflates the surface a little, which closes pinholes and tunnels for the distant models"""
        from skimage.measure import marching_cubes
        h = h or self.h
        lo, hi = self.bounds()
        lo = lo - 3.37 * h * np.array([1, 1.013, .987]); hi = hi + 3 * h
        if self.ground:
            lo[1] = max(lo[1], -4 * h - 0.01 - self.meta.get('shift', (0, 0, 0))[1])
        B = 10
        ax = [self._axis(i, lo[i], hi[i], h, B) for i in range(3)]
        nx, ny, nz = [len(q) for q in ax]
        nb = np.array([(len(q) - 1) // B for q in ax])
        bc = np.stack(np.meshgrid(*[np.arange(k) for k in nb], indexing='ij'), -1).reshape(-1, 3)
        b0 = np.stack([ax[i][bc[:, i] * B] for i in range(3)], 1)
        b1 = np.stack([ax[i][bc[:, i] * B + B] for i in range(3)], 1)
        cen = A((b0 + b1) / 2)
        half = np.linalg.norm(b1 - b0, axis=1) / 2
        dc = np.empty(len(cen), F)
        CH = 40000
        for i in range(0, len(cen), CH):
            dc[i:i + CH] = self.field(cen[i:i + CH])
        act = np.abs(dc) < half * 1.7 + 0.004 + iso
        vol = np.full((nx, ny, nz), 1.0, F)
        # inside / outside fill
        big = (dc.reshape(nb) < 0)
        rep = np.repeat(np.repeat(np.repeat(big, B, 0), B, 1), B, 2)
        vol[:-1, :-1, :-1][rep] = -1.0
        o = np.stack(np.meshgrid(*[np.arange(B + 1)] * 3, indexing='ij'), -1).reshape(-1, 3)
        ab = bc[act]
        per = 24
        for i in range(0, len(ab), per):
            idx = (ab[i:i + per, None, :] * B + o[None]).reshape(-1, 3)
            v = self.field(A(np.stack([ax[k][idx[:, k]] for k in range(3)], 1)))
            vol[idx[:, 0], idx[:, 1], idx[:, 2]] = v
        V, Fc, _, _ = marching_cubes(vol, iso)
        V = A(np.stack([np.interp(V[:, k], np.arange(len(ax[k])), ax[k]) for k in range(3)], 1))
        Fc = Fc[:, ::-1].copy()
        return V, Fc.astype(np.uint32)

    def _axis(self, i, lo, hi, h, B):
        """rectilinear grid line positions; self.fine = [(axis, a, b, factor)] refines slabs"""
        t, x = [lo], lo
        while x < hi or (len(t) - 1) % B:
            f = 1.0
            for ax, a, b, k in self.fine:
                if ax == i:
                    f = min(f, k + (1 - k) * float(np.clip(max(a - x, x - b) / (6 * h), 0, 1)))
            x = x + h * f
            t.append(x)
        return np.array(t)

    def labels(self, V, N):
        """layer id * 16 + index of the hard paint covering the vertex"""
        lab = np.empty(len(V), np.int64)
        CH = 60000
        for s in range(0, len(V), CH):
            v = V[s:s + CH]
            lab[s:s + CH] = np.stack([l(v) for l in self.layers], 1).argmin(1) * 16
        for i, l in enumerate(self.layers):
            for j, pt in enumerate(l.paints):
                if pt[4]:
                    m = np.nonzero(lab // 16 == i)[0]
                    if len(m):
                        w = pt[0](V[m], N[m]) > .5
                        lab[m[w]] = i * 16 + j + 1
        return lab

    def shade(self, V, N, lab):
        col = np.zeros((len(V), 3), F); tint = np.zeros(len(V), F); metal = np.zeros(len(V), F)
        for u in np.unique(lab):
            l, h = self.layers[u // 16], u % 16
            m = lab == u
            p, nn = V[m], N[m]
            c = np.repeat(l.color[None], len(p), 0); t = np.full(len(p), l.tint, F); me = np.full(len(p), l.metal, F)
            for j, (fn, pc, pt, pm, hard) in enumerate(l.paints):
                if hard and j + 1 != h:
                    continue
                w = np.ones(len(p), F) if hard else np.clip(fn(p, nn), 0, 1).astype(F)
                if pc is not None:
                    cc = pc(p, nn) if callable(pc) else A(pc)[None]
                    c = c * (1 - w[:, None]) + cc * w[:, None]
                if pt is not None:
                    t = t * (1 - w) + pt * w
                if pm is not None:
                    me = me * (1 - w) + pm * w
            col[m], tint[m], metal[m] = c, t, me
        return col, tint, metal


def split_labels(V, Fc, lab, it=6):
    """cut the mesh along label boundaries; smooths the cut lines. returns V, F, label, source vertex"""
    L = lab[Fc]
    t = np.where((L[:, 0] == L[:, 1]) | (L[:, 0] == L[:, 2]), L[:, 0], np.where(L[:, 1] == L[:, 2], L[:, 1], L.min(1)))
    for _ in range(3):      # majority filter removes specks
        E = np.concatenate([Fc[:, [0, 1]], Fc[:, [1, 2]], Fc[:, [2, 0]]]).astype(np.int64); E.sort(1)
        key = E[:, 0] * len(V) + E[:, 1]
        o = np.argsort(key, kind='stable'); ti = np.tile(np.arange(len(Fc)), 3)[o]; k = key[o]
        eq = np.nonzero(k[1:] == k[:-1])[0]
        i, j = ti[eq], ti[eq + 1]
        nb = np.full((len(Fc), 3), -1, np.int64); cnt = np.zeros(len(Fc), np.int64)
        for p_, q_ in ((i, j), (j, i)):
            od = np.argsort(p_, kind='stable'); ps = p_[od]
            first = np.r_[True, ps[1:] != ps[:-1]]; pos = np.arange(len(ps)) - np.maximum.accumulate(np.where(first, np.arange(len(ps)), 0))
            slot = cnt[ps] + pos; ok = slot < 3
            nb[ps[ok], slot[ok]] = t[q_[od][ok]]
            cnt += np.bincount(p_, minlength=len(Fc))
        ch = (nb[:, 0] == nb[:, 1]) & (nb[:, 0] >= 0) | (nb[:, 0] == nb[:, 2]) & (nb[:, 0] >= 0)
        t2 = np.where(ch, nb[:, 0], np.where((nb[:, 1] == nb[:, 2]) & (nb[:, 1] >= 0), nb[:, 1], t))
        if (t2 == t).all():
            break
        t = t2
    # absorb small islands into their surroundings
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    if len(eq):
        for _ in range(2):
            m = t[i] == t[j]
            _, comp = connected_components(coo_matrix((np.ones(m.sum(), np.int8), (i[m], j[m])), shape=(len(t),) * 2), directed=False)
            small = np.bincount(comp)[comp] < 16
            a_, b_ = np.concatenate([i, j]), np.concatenate([j, i])
            s_ = small[a_] & ~small[b_]
            if not s_.any():
                break
            repl = np.full(comp.max() + 1, -1, np.int64); repl[comp[a_[s_]]] = t[b_[s_]]
            t = np.where(small & (repl[comp] >= 0), repl[comp], t)
    # boundary edges: the two triangles on an edge carry different labels
    E = np.concatenate([Fc[:, [0, 1]], Fc[:, [1, 2]], Fc[:, [2, 0]]]).astype(np.int64)
    tl = np.concatenate([t, t, t])
    E.sort(1)
    key = E[:, 0] * len(V) + E[:, 1]
    o = np.argsort(key, kind='stable')
    k, tt = key[o], tl[o]
    same = (k[1:] == k[:-1]) & (tt[1:] != tt[:-1])
    be = E[o][1:][same]
    if len(be):
        V = V.copy()
        for _ in range(it):
            acc = np.zeros((len(V), 3)); cnt = np.zeros(len(V))
            for i, j in ((0, 1), (1, 0)):
                np.add.at(acc, be[:, i], V[be[:, j]]); np.add.at(cnt, be[:, i], 1)
            m = (cnt == 2) | (cnt == 4)
            V[m] = .5 * V[m] + .5 * A(acc[m] / cnt[m][:, None])
    pair = Fc.astype(np.int64) * 4096 + t[:, None]
    u, inv = np.unique(pair, return_inverse=True)
    src = u // 4096
    return V[src], inv.reshape(-1, 3).astype(np.uint32), u % 4096, src


def absorb(V, Fc, lab, area, keep=None, width=0.0, cap=3.5):
    """merge islands smaller than `area`, or narrower than `width`, into the label they touch most"""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    lab = np.asarray(lab).astype(np.int64).copy()
    va = np.bincount(Fc.ravel(), np.repeat(np.linalg.norm(np.cross(V[Fc[:, 1]] - V[Fc[:, 0]], V[Fc[:, 2]] - V[Fc[:, 0]]), axis=1) / 6, 3), len(V))
    e = np.concatenate([Fc[:, [0, 1]], Fc[:, [1, 2]], Fc[:, [2, 0]]]).astype(np.int64)
    for rnd in range(7):
        same = lab[e[:, 0]] == lab[e[:, 1]]
        nc, comp = connected_components(coo_matrix((np.ones(same.sum(), np.int8), (e[same, 0], e[same, 1])), shape=(len(V),) * 2), directed=False)
        ca = np.bincount(comp, va, nc); small = ca < area
        if width and rnd > 2:       # mean width of a strip = 2 * area / perimeter; only once the islands inside it are gone
            xe = e[~same]; ln = np.linalg.norm(V[xe[:, 0]] - V[xe[:, 1]], axis=1) * .35
            per = np.bincount(comp[xe[:, 0]], ln, nc) + np.bincount(comp[xe[:, 1]], ln, nc)
            small |= (2 * ca < width * per) & (ca < (cap * width) ** 2)
        if keep is not None:
            small &= np.bincount(comp, keep, nc) == 0
        x = np.concatenate([e[~same], e[~same][:, ::-1]])
        x = x[small[comp[x[:, 0]]] & ~small[comp[x[:, 1]]]]
        if not len(x):
            if width and rnd < 3:
                continue
            break
        k, cnt = np.unique(comp[x[:, 0]] * 4096 + lab[x[:, 1]], return_counts=True)
        o = np.lexsort((cnt, k // 4096)); repl = np.full(nc, -1, np.int64); repl[k[o] // 4096] = k[o] % 4096
        lab = np.where(repl[comp] >= 0, repl[comp], lab)
    return lab


def seam_locks(V, src, spacing):
    """lock a sparse subset of cut-line vertices so that small painted shapes survive simplification"""
    lock = np.zeros(len(V), np.uint8)
    cnt = np.bincount(src)
    m = np.nonzero((cnt[src] > 1) & (spacing > 0))[0]
    if len(m):
        q = np.floor(V[m] / spacing[m][:, None]).astype(np.int64)
        _, first = np.unique(q, axis=0, return_index=True)
        on = np.zeros(len(cnt), bool); on[src[m[first]]] = True
        lock[on[src]] = 1
    return lock


def vnormals(V, Fc, n=None, tri=None):
    """area weighted normals; tri: position indices when Fc indexes merged normals"""
    tri = Fc if tri is None else tri
    n = len(V) if n is None else n
    a, b, c = V[tri[:, 0]], V[tri[:, 1]], V[tri[:, 2]]
    fn = np.cross(b - a, c - a).astype(np.float64)
    out = np.zeros((n, 3))
    for i in range(3):
        for k in range(3):
            out[:, k] += np.bincount(Fc[:, i], fn[:, k], n)
    return A(out / (np.linalg.norm(out, axis=1, keepdims=True) + 1e-20))


def simplify(V, Fc, attrs, target, weights, err=0.5, flags=('Prune',), lock=None):
    d = tempfile.mkdtemp(prefix='cre_')
    A(V).tofile(d + '/v'); Fc.astype(np.uint32).tofile(d + '/i'); A(attrs).tofile(d + '/a')
    if lock is not None:
        lock.astype(np.uint8).tofile(d + '/l')
    json.dump(dict(lock=lock is not None, na=attrs.shape[1], weights=list(map(float, weights)), target=int(target * 3), err=err,
                   flags=list(flags)), open(d + '/j', 'w'))
    subprocess.run(['node', '--stack-size=4000', os.path.join(HERE, 'simplify.mjs'), d], check=True)
    V2 = np.fromfile(d + '/ov', F).reshape(-1, 3); I2 = np.fromfile(d + '/oi', np.uint32).reshape(-1, 3)
    A2 = np.fromfile(d + '/oa', F).reshape(-1, attrs.shape[1])
    for f in os.listdir(d):
        os.unlink(os.path.join(d, f))
    os.rmdir(d)
    used, inv = np.unique(I2, return_inverse=True)
    return V2[used], inv.reshape(-1, 3).astype(np.uint32), A2[used], used


def ambient(V, N, OV, OF, dist, rays=96, ground=True, bias=0.004, tri=None, ng_sign=1.0):
    """hemisphere AO by embree against mesh (OV, OF) + ground plane"""
    from embreex import rtcore_scene as rtcs
    from embreex.mesh_construction import TriangleMesh
    ov, of = OV, OF
    if ground:
        g = 60.0
        k = len(ov)
        ov = np.vstack([ov, A([[-g, -0.004, -g], [g, -0.004, -g], [g, -0.004, g], [-g, -0.004, g]])])
        of = np.vstack([of, [[k, k + 2, k + 1], [k, k + 3, k + 2]]])
    sc = rtcs.EmbreeScene()
    TriangleMesh(sc, A(ov), of.astype(np.int32))
    i = np.arange(rays) + 0.5
    r = np.sqrt(i / rays); th = np.pi * (1 + 5 ** 0.5) * i
    loc = np.stack([r * np.cos(th), r * np.sin(th), np.sqrt(1 - r * r)], 1)
    up = np.where(np.abs(N[:, 1:2]) > 0.9, A([[1, 0, 0]]), A([[0, 1, 0]]))
    t = np.cross(up, N); t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9
    b = np.cross(N, t)
    occ, wsum = np.zeros(len(V)), np.zeros(len(V))
    O = A(V + N * bias)
    for l in loc:
        D = A(t * l[0] + b * l[1] + N * l[2])
        r_ = sc.run(O, D, output=1)
        hit = np.where(r_['primID'] < 0, 1e6, np.minimum(r_['tfar'], 1e6))
        back = (r_['primID'] >= 0) & ((r_['Ng'] * D).sum(1) * ng_sign > 0)      # start point buried in another part
        wsum += ~back
        occ += np.where(back, 0, np.where(hit < dist, 1 - (hit / dist) ** 2 * 0.8, 0))
    ao = 1 - occ / np.maximum(wsum, 1)
    conf = np.clip(wsum / rays * 1.6 - .2, .02, 1)
    if tri is not None:           # smooth across the surface, trusting well exposed vertices
        _, pid = np.unique(np.round(V * 1e5).astype(np.int64), axis=0, return_inverse=True)
        pid = pid.reshape(-1); n = pid.max() + 1
        num = np.bincount(pid, ao * conf, n); den = np.bincount(pid, conf, n)
        E = np.unique(np.sort(pid[np.concatenate([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]])], 1), axis=0)
        for _ in range(2):
            num, den = (num * 1.5 + np.bincount(E[:, 0], num[E[:, 1]] * .35, n) + np.bincount(E[:, 1], num[E[:, 0]] * .35, n),
                        den * 1.5 + np.bincount(E[:, 0], den[E[:, 1]] * .35, n) + np.bincount(E[:, 1], den[E[:, 0]] * .35, n))
        ao = (num / den)[pid]
    return A(np.clip(ao, 0, 1))


def poly2(P):
    """signed distance to a closed polygon, fn(u, v)"""
    P = A(P)
    Q = np.roll(P, -1, 0)

    def fn(u, v):
        d = np.full(len(u), 1e9, F)
        s = np.zeros(len(u), bool)
        for a, b in zip(P, Q):
            ex, ey = b - a
            wx, wy = u - a[0], v - a[1]
            t = np.clip((wx * ex + wy * ey) / (ex * ex + ey * ey + F(1e-12)), 0, 1)
            d = np.minimum(d, (wx - ex * t) ** 2 + (wy - ey * t) ** 2)
            c1 = (a[1] <= v) != (b[1] <= v)
            s ^= c1 & (u < (b[0] - a[0]) * (v - a[1]) / (b[1] - a[1] + F(1e-12)) + a[0])
        d = np.sqrt(d)
        return np.where(s, -d, d)
    return fn


def plate(outline, th, R=None, t=(0, 0, 0), bend=None, bmax=0.0, smooth=4, taper=0.0, r=None):
    """leaf / ear / wing: smoothed outline in local (u=X, v=Y), thickness along Z.
    bend(u, v) shifts the sheet along Z; taper thins it toward the rim."""
    O = crom(outline, smooth, closed=True) if smooth else A(outline)
    f2 = poly2(O)
    r = th if r is None else r

    def fn(p):
        u, v, w = p[:, 0], p[:, 1], p[:, 2]
        if bend is not None:
            w = w - bend(u, v)
        d2 = f2(u, v)
        h = F(th)
        if taper:
            h = F(th) * (F(1 - taper) + F(taper) * step(0, 6 * th, -d2))
        qx, qy = d2 + F(r), np.abs(w) - (h - F(r) * h / F(th))
        return (np.sqrt(np.maximum(qx, 0) ** 2 + np.maximum(qy, 0) ** 2) + np.minimum(np.maximum(qx, qy), 0) - F(r) * h / F(th)) * F(.8)
    lo, hi = O.min(0), O.max(0)
    m = th + bmax
    return xf(Prim(fn, [lo[0] - th, lo[1] - th, -m], [hi[0] + th, hi[1] + th, m]), R, t)


def basis(x, y):
    """rotation whose columns are x, y (orthogonalised) and x cross y"""
    x = np.asarray(x, float); x = x / np.linalg.norm(x)
    y = np.asarray(y, float); y = y - (y @ x) * x; y /= np.linalg.norm(y)
    return A(np.stack([x, y, np.cross(x, y)], 1))
