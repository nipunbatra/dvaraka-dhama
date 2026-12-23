"""Vegetation family: trees, shrubs, flowers, grasses and lotuses for Dvaraka-dhama.

    Blender -b --factory-startup -P blender/nature.py -- [--only name,name] [--out assets_raw/nature.glb]

Trees: a trunk plus space-colonised limbs that compete for light inside species-specific crown lobes; branch radii
follow the pipe model; leaf sprays (cards from the painted atlas) are hung on the outer twigs with normals bent out of
the crown and with sky occlusion ray-marched through the real leaf density. Everything is original and procedural.

Blender space here is Z up with the front toward -Y, which the exporter turns into glTF Y up, front +Z.
COLOR_0: R occlusion, G wind weight, B cluster phase.
"""
import json
import math
import os
import sys

import bpy
import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(ROOT, "tools", "textures"))
from foliage_atlas import cell_table, cell_uv, swatch_uv  # noqa: E402

TAU = 2 * math.pi
UP = np.array([0.0, 0.0, 1.0])


def unit(v):
    v = np.asarray(v, float)
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def perp(a):
    r = np.where(np.abs(a[..., 2:3]) < .9, UP, np.array([1.0, 0, 0]))
    return unit(np.cross(a, r))


# ---------------------------------------------------------------------------------------------- mesh accumulation
class Mesh:
    """vertex soup with explicit normals, uv and colour, one triangle list per material"""

    def __init__(self):
        self.v, self.n, self.uv, self.c, self.f, self.m = [], [], [], [], [], []
        self.count = 0

    def add(self, v, n, uv, c, f, mat):
        v = np.asarray(v, float).reshape(-1, 3)
        self.v.append(v)
        self.n.append(np.broadcast_to(np.asarray(n, float), v.shape))
        self.uv.append(np.asarray(uv, float).reshape(-1, 2))
        self.c.append(np.broadcast_to(np.asarray(c, float), v.shape))
        f = np.asarray(f, int).reshape(-1, 3)
        self.f.append(f + self.count)
        self.m.append(np.full(len(f), 0 if mat == "foliage" else 1))
        self.count += len(v)

    def arrays(self):
        return [np.concatenate(x) for x in (self.v, self.n, self.uv, self.c, self.f, self.m)]

    def tris(self):
        return sum(len(f) for f in self.f)


def grid_faces(nu, nv):
    """(nv+1) rows of (nu+1) vertices, counter-clockwise for u right, v up"""
    a = (np.arange(nv)[:, None] * (nu + 1) + np.arange(nu)[None]).ravel()
    return np.concatenate([np.stack([a, a + 1, a + nu + 2], -1), np.stack([a, a + nu + 2, a + nu + 1], -1)])


def tube(mb, pts, rad, sides, mat="bark", uvrep=None, vscale=None, col=None, cell=None, cap=False, lobes=None, uv0=(0, 0)):
    """swept tube with parallel-transported frames. col(points) -> (n,3). cell=(u0,v0,u1,v1) maps into the atlas."""
    pts, rad = np.asarray(pts, float), np.asarray(rad, float)
    ok = np.concatenate([[True], np.linalg.norm(np.diff(pts, axis=0), axis=1) > 1e-4])
    if not ok.all() and not callable(col) and lobes is None:
        pts, rad = pts[ok], rad[ok]
    elif not ok.all():
        pts = pts + np.cumsum(~ok)[:, None] * UP * 2e-4
    k = len(pts)
    T = unit(np.gradient(pts, axis=0))
    U = np.zeros_like(pts)
    U[0] = perp(T[0:1])[0]
    for i in range(1, k):
        U[i] = unit(U[i - 1] - T[i] * (U[i - 1] @ T[i]))
    W = np.cross(T, U)
    th = np.linspace(0, TAU, sides + 1)
    ct, st = np.cos(th), np.sin(th)
    R = rad[:, None] * np.ones(sides + 1)
    if lobes is not None:                                   # buttressed root flare
        R = R * (1 + lobes[:, None] * (np.cos(th * 4 + .6) * .4 + np.cos(th * 3 + 2) * .6))
    D = U[:, None] * ct[None, :, None] + W[:, None] * st[None, :, None]
    V = pts[:, None] + D * R[..., None]
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
    dr = np.gradient(rad, np.maximum(s, np.arange(k) * 1e-6)) if k > 1 else np.zeros(k)
    N = unit(D - T[:, None] * np.clip(dr, -1.2, 1.2)[:, None, None])
    if cell is None:
        r0 = max(rad[0], .012)
        rep = uvrep or max(1, int(round(TAU * r0 / .75)))
        vs = vscale or rep / (TAU * r0) * .85
        uv = np.stack(np.broadcast_arrays(np.linspace(0, rep, sides + 1)[None], (s * vs)[:, None]), -1) + np.asarray(uv0)
    else:
        u0, v0, u1, v1 = cell
        tri = 1 - np.abs(np.linspace(-1, 1, sides + 1))     # mirrored, so no seam
        uv = np.stack(np.broadcast_arrays((u0 + (u1 - u0) * (.03 + .94 * tri))[None], (v0 + (v1 - v0) * (.02 + .96 * s / max(s[-1], 1e-6)))[:, None]), -1)
    c = np.array([1.0, 0, 0]) if col is None else (col(pts) if callable(col) else col)
    c = np.broadcast_to(np.asarray(c, float), (k, 3))
    mb.add(V, N.reshape(-1, 3), uv, np.repeat(c, sides + 1, 0), grid_faces(sides, k - 1), mat)
    if cap:
        i = (k - 1) * (sides + 1)
        a = np.arange(sides)
        v = np.vstack([V[-1], pts[-1] + T[-1] * rad[-1] * .5])
        mb.add(v, np.broadcast_to(T[-1], v.shape), np.vstack([uv[-1], uv[-1].mean(0)]), c[-1], np.stack([a, a + 1, np.full(sides, sides + 1)], -1), mat)


def ball(mb, c, r, uvr, nu=8, nv=5, stretch=1.0, axis=UP, col=(1, .3, 0), bulge=None):
    """small ellipsoid (fruit, buds) coloured from an atlas rectangle"""
    a = unit(axis); x = perp(a[None])[0]; y = np.cross(a, x)
    ph = np.linspace(0, math.pi, nv + 1); th = np.linspace(0, TAU, nu + 1)
    sp, cp = np.sin(ph), -np.cos(ph)
    prof = sp if bulge is None else sp * bulge(np.linspace(0, 1, nv + 1))
    d = np.cos(th)[None, :, None] * x + np.sin(th)[None, :, None] * y
    V = c + r * (d * prof[:, None, None] + a * (cp * stretch)[:, None, None])
    N = unit(d * sp[:, None, None] + a * (cp / stretch)[:, None, None])
    u0, v0, u1, v1 = uvr
    tri = 1 - np.abs(np.linspace(-1, 1, nu + 1))
    uv = np.stack(np.broadcast_arrays((u0 + (u1 - u0) * tri)[None], np.linspace(v0, v1, nv + 1)[:, None]), -1)
    f = grid_faces(nu, nv)
    f = f[~(((f[:, 0] < nu + 1) & (f[:, 1] < nu + 1)) | ((f[:, 1] >= nv * (nu + 1)) & (f[:, 2] >= nv * (nu + 1))))]
    mb.add(V, N.reshape(-1, 3), uv, np.asarray(col, float), f, "foliage")


# ---------------------------------------------------------------------------------------------- branch skeletons
def scaffold(rng, trunk, step, limbs):
    """trunk plus the first great limbs. limbs: (height fraction, azimuth, elevation deg, length, upward curl)"""
    P = [np.asarray(trunk, float)]; par = [np.arange(-1, len(trunk) - 1)]
    n = len(trunk)
    for h, az, el, L, curl in limbs or []:
        a = int(round(h * (len(trunk) - 1)))
        k = max(int(L / step), 2)
        e = math.radians(el) + curl * np.linspace(0, 1, k) + .10 * np.sin(np.linspace(0, 5, k) + rng.uniform(0, 6))
        z = az + .16 * np.sin(np.linspace(0, 4, k) + rng.uniform(0, 6))
        d = np.stack([np.cos(e) * np.cos(z), np.cos(e) * np.sin(z), np.sin(e)], -1)
        P.append(trunk[a] + np.cumsum(d, 0) * step)
        par.append(np.concatenate([[a], np.arange(n, n + k - 1)]))
        n += k
    return np.concatenate(P), np.concatenate(par)


def colonize(rng, trunk, par0, att, step, dk, di=1e9, up=.0, jitter=.12, inertia=.35, clear=0, maxn=5200, iters=160):
    """space colonisation from an already grown scaffold; nodes with index < clear never branch."""
    P = np.zeros((maxn, 3)); D = np.zeros((maxn, 3)); par = np.full(maxn, -1)
    k = len(trunk)
    P[:k] = trunk; par[:k] = par0
    D[0] = UP; D[1:k] = unit(trunk[1:] - trunk[par0[1:]])
    att = att.copy()
    best = np.full(len(att), np.inf); idx = np.zeros(len(att), int)

    def update(a, b):
        for i in range(a, b, 256):
            j = min(i + 256, b)
            d = np.linalg.norm(att[:, None] - P[None, i:j], axis=2)
            m = d.argmin(1); dm = d[np.arange(len(att)), m]
            w = dm < best
            best[w] = dm[w]; idx[w] = m[w] + i
    update(clear, k)
    kids = [[] for _ in range(maxn)]
    for i in range(1, k):
        kids[par0[i]].append(i)
    n = k
    for _ in range(iters):
        keep = best > dk
        att, best, idx = att[keep], best[keep], idx[keep]
        act = best < di
        if not act.any() or n >= maxn - 400:
            break
        vec = unit(att[act] - P[idx[act]])
        acc = np.zeros((n, 3)); np.add.at(acc, idx[act], vec)
        g = np.unique(idx[act])
        d = unit(unit(acc[g]) + inertia * D[g] + UP * up + rng.normal(0, jitter, (len(g), 3)))
        q = P[g] + d * step
        m = n
        dead = []
        for i, a in enumerate(g):
            if any(np.linalg.norm(P[c] - q[i]) < .45 * step for c in kids[a]) or len(kids[a]) >= 4:
                dead.append(a)
                continue
            P[m] = q[i]; D[m] = d[i]; par[m] = a; kids[a].append(m); m += 1
            if m >= maxn:
                break
        if dead:
            best[np.isin(idx, dead)] = 0
        if m == n:
            continue
        update(n, m)
        n = m
    return P[:n], par[:n]


class Skeleton:
    def __init__(self, P, par, r_trunk, r_tip=.011, soften=3, sag=0.0):
        n = len(P)
        self.par = par
        tips = np.ones(n)
        has = np.zeros(n, bool); has[par[1:]] = True
        tips[has] = 0
        depth = np.zeros(n, int)
        for i in range(n - 1, 0, -1):
            tips[par[i]] += tips[i]
            depth[par[i]] = max(depth[par[i]], depth[i] + 1)
        self.tips, self.depth, self.terminal = tips, depth, ~has
        lo, hi = 1.2, 5.0
        ex = max(math.log(max(tips[0], 2)) / math.log(max(r_trunk / r_tip, 1.5)), 1.4)
        self.r = r_tip * tips ** (1 / ex)
        # main child = thickest
        main = np.full(n, -1)
        for i in range(n - 1, 0, -1):
            p = par[i]
            if main[p] < 0 or tips[i] > tips[main[p]]:
                main[p] = i
        self.main = main
        P = P.copy()
        for _ in range(soften):
            Q = P.copy()
            m = (main >= 0) & (par >= 0)
            Q[m] = .5 * P[m] + .25 * (P[par[m]] + P[main[m]])
            Q[~has] = P[~has]
            P = Q
        if sag:
            # limbs sink with horizontal reach, twigs more than wood
            h = np.zeros(n)
            for i in range(1, n):
                seg = P[i] - P[par[i]]
                h[i] = h[par[i]] + np.hypot(seg[0], seg[1]) * min(.03 / self.r[i], 1.0)
            P[:, 2] -= sag * h ** 1.5
        self.P = P
        self.dir = np.zeros_like(P)
        self.dir[1:] = unit(P[1:] - P[par[1:]]); self.dir[0] = UP

    def chains(self):
        """continuous limbs, thickest first: list of index arrays that start at the parent joint"""
        out = []
        starts = [0] + [i for i in range(1, len(self.P)) if self.main[self.par[i]] != i]
        for s in starts:
            c = [] if s == 0 else [self.par[s]]
            i = s
            while i >= 0:
                c.append(i); i = self.main[i]
            out.append(np.array(c))
        out.sort(key=lambda c: -self.r[c[min(1, len(c) - 1)]])
        return out


def lobes_dome(rng, C, R, n, lr, zmin=-.25, inner=.62, jit=.12):
    """crown made of overlapping foliage masses spread over an ellipsoid"""
    L = [(np.asarray(C, float), np.asarray(R, float).min() * .62)]
    k = 0; i = 0
    m = int(n / (1 - (zmin + 1) / 2) + .5)
    ga = math.pi * (3 - math.sqrt(5))
    o = rng.uniform(0, TAU)
    for i in range(m):
        z = 1 - 2 * (i + .5) / m
        if z < zmin:
            break
        q = math.sqrt(1 - z * z)
        d = np.array([q * math.cos(i * ga + o), q * math.sin(i * ga + o), z])
        k = .90 if z > .82 else 1.0                          # no topknot
        L.append((C + d * R * inner * k * rng.uniform(1 - jit, 1 + jit * k), lr * k * rng.uniform(.80, 1.22)))
    return [(np.asarray(c, float), float(r)) for c, r in L]


def attractors(rng, lobes, n, shell=.45, flat=.85):
    w = np.array([r ** 2.4 for _, r in lobes]); w /= w.sum()
    out = []
    for (c, r), k in zip(lobes, np.maximum((w * n).astype(int), 4)):
        d = unit(rng.normal(0, 1, (k, 3)))
        q = (shell ** 3 + (1 - shell ** 3) * rng.random(k)) ** (1 / 3)
        out.append(c + d * (q * r)[:, None] * [1, 1, flat])
    return np.concatenate(out)


# ---------------------------------------------------------------------------------------------- light
class Shade:
    """sky occlusion through the real leaf density, on a coarse voxel grid"""

    def __init__(self, centres, area, cell=.45, k=.55):
        self.cell, self.k = cell, k
        self.lo = centres.min(0) - 3 * cell
        n = np.ceil((centres.max(0) - self.lo) / cell).astype(int) + 3
        g = np.zeros(n)
        i = ((centres - self.lo) / cell).astype(int)
        np.add.at(g, tuple(i.T), area)
        for ax in range(3):
            g = (np.roll(g, 1, ax) + 2 * g + np.roll(g, -1, ax)) / 4
        self.g = g / cell ** 3
        ga = math.pi * (3 - math.sqrt(5))
        self.dirs = []
        for a in range(26):
            z = 1 - 1.25 * (a + .5) / 26
            q = math.sqrt(max(1 - z * z, 0))
            self.dirs.append((np.array([q * math.cos(a * ga), q * math.sin(a * ga), z]), .45 + .55 * max(z, 0)))

    def __call__(self, p):
        p = np.asarray(p, float).reshape(-1, 3)
        acc = np.zeros(len(p)); wt = 0
        n = np.array(self.g.shape)
        for d, w in self.dirs:
            tau = np.zeros(len(p))
            for s in range(1, 15):
                q = ((p + d * (s * self.cell) - self.lo) / self.cell).astype(int)
                ok = ((q >= 0) & (q < n)).all(1)
                tau[ok] += self.g[tuple(q[ok].T)] * self.cell
            acc += w * np.exp(-self.k * tau); wt += w
        return acc / wt


class Crown:
    """turns lobes + card cloud into bent normals, occlusion and wind for one tree"""

    def __init__(self, lobes, H, R, centres, area, floor=.36, lobe_w=.62, crown_w=.38, up_w=.22):
        self.c = np.array([c for c, _ in lobes]); self.r = np.array([r for _, r in lobes])
        self.C = self.c.mean(0); self.H, self.R = H, R
        self.shade = Shade(centres, area)
        v = self.shade(centres)
        self.a, self.b = np.percentile(v, 4), np.percentile(v, 93)
        self.floor = floor
        self.w = (lobe_w, crown_w, up_w)

    def ao(self, p):
        t = np.clip((self.shade(p) - self.a) / (self.b - self.a), 0, 1)
        return self.floor + (1 - self.floor) * t ** .85

    def normal(self, p):
        p = np.asarray(p, float).reshape(-1, 3)
        d = p[:, None] - self.c[None]
        q = np.linalg.norm(d, axis=2) / self.r[None]
        w = np.exp(-5 * (q - q.min(1, keepdims=True)))
        lob = unit((d / self.r[None, :, None] * w[..., None]).sum(1))
        cr = unit((p - self.C) / np.array([self.R, self.R, self.H * .5]))
        a, b, u = self.w
        return unit(lob * a + cr * b + UP * u)

    def lobe_centre(self, p):
        q = np.linalg.norm(p[:, None] - self.c[None], axis=2) / self.r[None]
        return self.c[q.argmin(1)]

    def wind(self, p):
        p = np.asarray(p, float).reshape(-1, 3)
        h = np.clip(p[:, 2] / self.H, 0, 1)
        rr = np.clip(np.hypot(p[:, 0], p[:, 1]) / self.R, 0, 1.2)
        return np.clip(.22 * h ** 2 + .26 * rr * h, 0, .5)

    def wood(self, p):
        """occlusion + sway colour for bark; trunk gets a little ground contact shade"""
        a = np.clip(self.ao(p) * 1.05, 0, 1)
        a = np.where(p[:, 2] < self.c[:, 2].min() - self.r.max(), np.maximum(a, .55), a)
        a = a * (.72 + .28 * smooth(0, .7, p[:, 2]))
        return np.stack([a, self.wind(p), np.zeros(len(p))], -1)


# ---------------------------------------------------------------------------------------------- leaf cards
def cards(mb, base, axis, face, size, cell, rng, *, shade=None, normals=None, wind=None, droop=.15, seg=2, aspect=1.0, phase=None,
          flip=True, centred=False, tipwind=.42, face_w=.28, inset=7 / 4096, hang=False, bow=0.0, fold=0.0):
    """batch of bent quads.  base (n,3) attachment, axis (n,3) stem direction, face (n,3) wanted card normal, size (n,)"""
    n = len(base)
    if n == 0:
        return
    axis = unit(axis)
    face = unit(face - axis * (face * axis).sum(1, keepdims=True) + 1e-6)
    side = np.cross(axis, face)
    size = np.broadcast_to(size, (n,)).astype(float)
    cells = cell if isinstance(cell, (list, np.ndarray)) else [cell] * n
    uvr = np.array([cell_uv(c) if isinstance(c, str) else c for c in cells], float)
    uvr = uvr + np.array([1, 1, -1, -1]) * inset             # keep mip levels away from the neighbouring cells
    t = np.linspace(0, 1, seg + 1)
    xs = np.array([-.5, 0, .5]) if fold else np.array([-.5, .5])
    nx = len(xs); nk = nx * (seg + 1)
    o = base - axis * (size * .5)[:, None] if centred else base
    # bend toward gravity along the length
    dr = np.broadcast_to(droop, (n,))
    c = o[:, None] + axis[:, None] * (size[:, None] * t[None])[..., None]
    c[..., 2] -= (dr[:, None] * size[:, None] * t[None] ** 2)
    c = c - face[:, None] * (bow * size[:, None] * (t[None] - .5) ** 2 * 4)[..., None]
    fa = fold * rng.uniform(.55, 1.35, n) if fold else np.zeros(n)       # half-dihedral: a folded spray is never edge-on
    w_ = size[:, None] * aspect * xs[None]
    V = c[:, :, None] + side[:, None, None] * (w_ * np.cos(fa)[:, None])[:, None, :, None] - face[:, None, None] * ((np.abs(w_) - size[:, None] * aspect * .22 * (fold > 0)) * np.sin(fa)[:, None])[:, None, :, None]
    mir = (rng.random(n) < .5) if flip else np.zeros(n, bool)
    u = np.where(mir[:, None], xs[None, ::-1], xs[None]) + .5
    U = uvr[:, 0:1] + (uvr[:, 2:3] - uvr[:, 0:1]) * u
    tv = (1 - t) if hang else t                               # hanging sprays keep their stem at the top of the cell
    W = uvr[:, 1:2] + (uvr[:, 3:4] - uvr[:, 1:2]) * tv[None]
    uv = np.stack(np.broadcast_arrays(U[:, None, :], W[:, :, None]), -1)
    flat = V.reshape(-1, 3)
    vn = np.repeat(face, nk, 0)
    N = unit(normals(flat) + face_w * vn) if normals else vn
    ph = rng.random(n) if phase is None else phase
    w0 = wind(np.repeat(o, nk, 0)) if wind else np.zeros(len(flat))
    w = np.clip(w0 + np.tile(np.repeat(t, nx), n) * tipwind * (.6 + .4 * np.repeat(rng.random(n), nk)), 0, 1)
    a = shade(flat) if shade else np.ones(len(flat))
    col = np.stack([np.clip(a, 0, 1), w, np.repeat(ph, nk)], -1)
    q = grid_faces(nx - 1, seg)
    f = (q[None] + (np.arange(n) * nk)[:, None, None]).reshape(-1, 3)
    e1 = flat[f[:, 1]] - flat[f[:, 0]]; e2 = flat[f[:, 2]] - flat[f[:, 0]]
    g = np.cross(e1, e2)
    g = np.repeat(g.reshape(n, len(q), 3).sum(1), len(q), 0)       # decide per card, not per triangle
    bad = (g * N[f].mean(1)).sum(1) < 0                       # the front of every card looks out of the crown
    f[bad] = f[bad][:, [0, 2, 1]]
    mb.add(flat, N, uv, col, f, "foliage")


def orient(rng, p, d, centre, point=.55, droop=0.0, up=.35, spread=.45):
    """mix of outward-pointing sprays and sprays that lie along the crown surface"""
    n = len(p)
    o = unit(p - centre + 1e-6)
    r1, r2 = rng.normal(0, 1, (n, 3)), rng.normal(0, 1, (n, 3))
    ptg = rng.random(n) < point
    ax_p = unit(.45 * d + .60 * o + spread * r1 + UP * (up * .4 - droop))
    r3 = rng.normal(0, 1, (n, 3))
    tang = unit(np.cross(o, r2)); tang = unit(tang + UP * (up * .45 - droop * 1.5) + .35 * o)
    axis = np.where(ptg[:, None], ax_p, tang)
    face = np.where(ptg[:, None], unit(UP * .35 + o * .45 + r3 * .75), unit(o + .50 * r3))
    return unit(axis), face, ptg


# ---------------------------------------------------------------------------------------------- generic tree
def tree(name, seed, *, H, lobes, trunk, r_trunk, cell, card, ncards, natt=1400, step=.34, dk=.62, up=.05, jitter=.12, inertia=.35, sag=.01,
         clear=None, clump=None, droop=.18, leaf_droop=.0, point=.55, alt=None, altfrac=0.0, leafdepth=4, lod1=(272, 2.15), lod2=(46, 1.6),
         limbs=None, seg0=1, wood_min=.016, extras=None, up_w=.22, flare=.55, twigs=None, tipbias=.0):
    rng = np.random.default_rng(seed)
    trunk = np.asarray(trunk, float)
    k = max(int(np.linalg.norm(np.diff(trunk, axis=0), axis=1).sum() / step), 3)
    ti = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(trunk, axis=0), axis=1))])
    # smooth (Catmull-like) resample of the trunk polyline
    tt = np.linspace(0, ti[-1], k + 1)
    tp = np.stack([np.interp(tt, ti, trunk[:, a]) for a in range(3)], -1)
    for _ in range(4):
        tp[1:-1] = .5 * tp[1:-1] + .25 * (tp[2:] + tp[:-2])
    zmin = min(c[2] - r for c, r in lobes)
    cl = int(np.searchsorted(tp[:, 2], zmin if clear is None else clear))
    att = attractors(rng, lobes, natt)
    P0, par0 = scaffold(rng, tp, step, limbs)
    P, par = colonize(rng, P0, par0, att, step, dk, up=up, jitter=jitter, inertia=inertia, clear=min(cl, k - 1))
    sk = Skeleton(P, par, r_trunk, sag=sag)
    for i in range(k + 1, len(P0)):                            # great limbs never shrink to sticks
        a = i
        g = 0
        while a > k:
            a = par[a]; g += 1
        sk.r[i] = max(sk.r[i], r_trunk * .46 * .93 ** g)
    for i in range(k + 1, len(P)):                             # and taper gradually into their leaders
        if sk.main[par[i]] == i:
            sk.r[i] = max(sk.r[i], sk.r[par[i]] * .80)
    R = max(np.hypot(*(c[:2])) + r for c, r in lobes)
    # --- leaf sites: every terminal, then twig nodes near the ends
    lc = np.array([c for c, _ in lobes]); lr = np.array([r for _, r in lobes])
    cand = np.flatnonzero((sk.depth <= leafdepth) & (np.arange(len(P)) >= len(P0)))
    q = np.min(np.linalg.norm(sk.P[cand][:, None] - lc[None], axis=2) / lr[None], axis=1)
    w = (1.0 + 1.2 * (sk.depth[cand] == 0)) * np.clip(q, .25, 1.1) ** (1.2 + tipbias)
    pick = rng.choice(cand, ncards, p=w / w.sum())
    p = sk.P[pick] - sk.dir[pick] * (rng.random(ncards) * step)[:, None] + rng.normal(0, .07, (ncards, 3))
    d = sk.dir[pick]
    size = card * rng.uniform(.80, 1.18, ncards)
    ctr = lc[np.argmin(np.linalg.norm(p[:, None] - lc[None], axis=2) / lr[None], axis=1)]
    axis, face, ptg = orient(rng, p, d, ctr, point, leaf_droop)
    mid = p + axis * (size * .5 * ptg)[:, None]
    cr = Crown(lobes, H, R, mid, size ** 2 * .5, up_w=up_w)
    out = {}
    cells = np.array([cell] * ncards, object)
    if alt:
        cells[rng.random(ncards) < altfrac] = alt
    phase = (pick * .61803) % 1.0

    def put(mb, sel, scale, seg, pull=0.0, cset=None, fold=0.0):
        s = size[sel] * scale
        pp = p[sel] + (ctr[sel] - p[sel]) * pull
        m = ptg[sel]
        for flag in (True, False):
            z = m == flag
            if z.any():
                cc = cells[sel][z] if cset is None else [cset] * int(z.sum())
                cards(mb, pp[z], axis[sel][z], face[sel][z], s[z], list(cc), rng, shade=cr.ao, normals=cr.normal, wind=cr.wind, droop=droop * rng.uniform(.4, 1.6, int(z.sum())),
                      seg=seg, phase=phase[sel][z], centred=not flag, bow=0 if flag else .10, fold=fold)

    def wood(mb, rmin, sides, sub, maxchains=9999):
        n = 0
        for ch in sk.chains():
            r = sk.r[ch].copy()
            if len(ch) > 1 and ch[0] != 0:
                r[0] = min(r[0] * .8, r[1] * 1.25)
            keep = r >= rmin
            if keep.sum() < 2 or not keep[min(1, len(ch) - 1)]:
                continue
            last = len(r) - np.argmax(keep[::-1]) if not keep.all() else len(r)
            ch, r = ch[:last], r[:last]
            sb = max(sub, 2 if r[0] < r_trunk * .10 else 1)          # thin wood needs fewer rings
            if sb > 1 and len(ch) > sb + 1:
                ii = np.unique(np.append(np.arange(0, len(ch), sb), len(ch) - 1)); ch, r = ch[ii], r[ii]
            pts = sk.P[ch].copy()
            lob = None
            if ch[0] == 0:
                z = pts[:, 2] - pts[0, 2]
                # a few extra rings where the root flare curves
                if sides > 6:
                    add = np.array([.0, .12, .28, .5, .8]) * max(r_trunk / .35, .6)
                    zz = np.unique(np.concatenate([z[z > add[-1]], add]))
                    s = np.arange(len(z))
                    pts = np.stack([np.interp(zz, z, pts[:, a]) for a in range(3)], -1)
                    r = np.interp(zz, z, r); z = zz
                fl = np.exp(-z / (r_trunk * .75 + .06))
                r = r * (1 + flare * fl)
                lob = .34 * fl + .05 * np.exp(-z / 1.5)
                pts[0, 2] = -.12
            sd = int(np.clip(round(sides * (r[0] / r_trunk) ** (.72 if sides > 6 else .4)), 3, sides))
            if ch[0] == 0 and sides > 6:
                sd = 24
            r[-1] = max(r[-1] * .6, .004)
            tube(mb, pts, r, sd, col=cr.wood, lobes=lob if sides > 6 else None, uv0=(rng.random(), rng.random()))
            n += 1
            if n >= maxchains:
                break
    m0 = Mesh()
    wood(m0, wood_min, 18, 1)
    put(m0, np.arange(ncards), 1.0, seg0, fold=.52)
    m1 = Mesh()
    wood(m1, max(r_trunk * .12, .035), 6, 3, 40)
    order = far_order(mid, rng, 1100)
    rim = order[np.argsort(-cr.ao(mid[order]) + rng.normal(0, .18, len(order)))]      # sprays that catch the light
    m2 = Mesh()
    wood(m2, r_trunk * .22, 4, 6, 6)
    # distant foliage: folded cards of many small sprays, set back so the silhouette keeps its size
    look = dict(shade=cr.ao, normals=cr.normal, wind=cr.wind, droop=0, seg=1, centred=True, tipwind=.18, face_w=.15, fold=.55)
    n_, s_ = lod1
    put(m1, rim[:680], 1.35, 1, .10)
    sel = order[:n_]
    s = card * s_ * rng.uniform(.86, 1.14, n_)
    o = cr.normal(mid[sel])
    fc = unit(o + .55 * rng.normal(0, 1, (n_, 3)))
    cards(m1, mid[sel] - o * (.36 * s - .26 * card)[:, None], unit(np.cross(fc, rng.normal(0, 1, (n_, 3))) + UP * .25), fc, s, clump, rng, phase=phase[sel], **look)
    # farthest level: each foliage mass becomes a pair of crossed, folded clumps, plus a few loose sprays on the rim
    put(m2, rim[:lod2[0]], lod2[1], 1, .22)
    big = np.array([l_ for l_ in range(len(lobes)) if not (l_ == 0 and len(lobes) > 14 and lr[0] > 2.4)])
    s = 2.35 * lr[big] + .62 * card
    o = unit((lc[big] - cr.C) * [1, 1, .7] + 1e-3)
    pc = lc[big] + o * .10 * s[:, None]
    f2 = unit(np.cross(o, UP) + UP * .30 + .2 * rng.normal(0, 1, o.shape))
    for fc in (unit(o + .15 * rng.normal(0, 1, o.shape)), f2):
        cards(m2, pc, unit(np.cross(fc, rng.normal(0, 1, o.shape)) + UP * .4), fc, s, clump, rng, phase=rng.random(len(big)), **look)
    zc = np.linspace(lc[:, 2].min(), lc[:, 2].max(), 7)          # and a dark core, so the sky never shows through
    wz = np.array([np.hypot(*(lc[np.argsort(abs(lc[:, 2] - z))[:5], :2].T)).mean() for z in zc])
    pc = np.column_stack([np.full(7, cr.C[0]), np.full(7, cr.C[1]), zc])
    fc = np.column_stack([np.cos(np.arange(7) * 2.4), np.sin(np.arange(7) * 2.4), np.full(7, .1)])
    cards(m2, pc, np.tile(UP, (7, 1)), fc, np.maximum(1.7 * wz, 2.2 * card), clump, rng, **{**look, "fold": 0})
    ctx = dict(rng=rng, sk=sk, cr=cr, size=size, p=p, mid=mid, lobes=lobes, R=R, H=H)
    if extras:
        extras(ctx, m0, m1, m2)
    return {f"{name}_LOD0": m0, f"{name}_LOD1": m1, f"{name}_LOD2": m2}


def far_order(p, rng, k):
    """farthest-point ordering: any prefix covers the crown evenly"""
    k = min(k, len(p))
    i = int(rng.integers(len(p)))
    d = np.linalg.norm(p - p[i], axis=1); out = [i]
    for _ in range(k - 1):
        i = int(d.argmax()); out.append(i)
        d = np.minimum(d, np.linalg.norm(p - p[i], axis=1))
    return np.array(out)


def surface_sites(ctx, n, zlo=-1.0, push=.0):
    """points on the outside of the crown, evenly spread"""
    rng, cr, mid = ctx["rng"], ctx["cr"], ctx["mid"]
    v = cr.ao(mid)
    good = np.flatnonzero((v > np.percentile(v, 45)) & (mid[:, 2] > zlo))
    pool = good[rng.permutation(len(good))[:max(n * 6, 200)]]
    o = pool[far_order(mid[pool], rng, n)]
    N = cr.normal(mid[o])
    return mid[o] + N * push, N


# ---------------------------------------------------------------------------------------------- the trees
def ring(n, h, el, L, curl=.35, a0=0.0, seed=0, dh=.10):
    r = np.random.default_rng(seed + 900)
    return [(float(np.clip(h + r.uniform(-dh, dh), .05, 1)), a0 + i * TAU / n + r.normal(0, .18), el + r.normal(0, 6), L * r.uniform(.8, 1.15), curl) for i in range(n)]


def tree_mango_a():
    rng = np.random.default_rng(11)
    L = lobes_dome(rng, np.array([.1, 0, 5.6]), np.array([5.0, 4.8, 4.0]), 18, 1.65, -.38, .66)

    def fruit(ctx, m0, m1, m2):
        r = ctx["rng"]
        p, N = surface_sites(ctx, 60, 0, .08)
        for q in p[p[:, 2] < 8.0][:32]:
            L_ = r.uniform(.18, .34)
            for k in range(int(r.integers(1, 4))):
                e = q + np.array([r.normal(0, .06), r.normal(0, .06), -L_ - r.uniform(0, .08)])
                w = ctx["cr"].wind(q[None])[0]
                tube(m0, np.array([q, e]), [.004, .003], 3, "foliage", cell=swatch_uv("stem_green"), col=np.array([.8, w + .1, .3]))
                ball(m0, e - UP * .05, .042, swatch_uv("mango_fruit" if r.random() < .55 else "coconut_green"), 6, 3, 1.35, UP + r.normal(0, .15, 3), (.85, w + .15, .3))
    return tree("tree_mango_a", 101, H=9.8, lobes=L, trunk=[(0, 0, 0), (.06, .03, .8), (-.04, .05, 1.6), (.05, 0, 2.3), (.12, .04, 3.4)], r_trunk=.38, cell="mango", card=.92, ncards=4300,
                limbs=ring(5, .72, 34, 2.6, .35, .4, 1), clump="clump_mango", natt=1700, clear=2.6, up=.05, sag=.010, leaf_droop=.10, droop=.16, wood_min=.024, extras=fruit)


def tree_mango_b():
    rng = np.random.default_rng(12)
    L = lobes_dome(rng, np.array([.5, .1, 4.6]), np.array([5.6, 4.7, 3.3]), 17, 1.55, -.32, .68, .16)
    return tree("tree_mango_b", 102, H=8.2, lobes=L, trunk=[(0, 0, 0), (.12, .02, .6), (.32, .05, 1.2), (.40, .1, 1.8), (.5, .1, 2.6)], r_trunk=.42, cell="mango", card=.92, ncards=4100,
                limbs=ring(5, .70, 26, 2.8, .40, 1.0, 2), clump="clump_mango", natt=1500, clear=2.0, up=.02, sag=.012, leaf_droop=.10, droop=.16, wood_min=.024)


def bloom_cards(ctx, m0, m1, m2, cell, n, size, scale1=1.4, scale2=2.1, frac1=.45, frac2=.16, push=.12, seg=1, bow=.12):
    """flower heads standing just proud of the crown surface, thinning and growing with distance"""
    r, cr = ctx["rng"], ctx["cr"]
    p, N = surface_sites(ctx, n, 0, push)
    n = len(p)
    sh = lambda q: np.maximum(cr.ao(q), .86)
    for m, k, s, sg, back in ((m0, n, 1.0, seg, 0), (m1, int(n * frac1), scale1, 1, .12), (m2, int(n * frac2), scale2, 1, .42)):
        if k:
            f = unit(N[:k] + .45 * r.normal(0, 1, (k, 3)))
            cards(m, p[:k] - N[:k] * back, unit(np.cross(f, r.normal(0, 1, (k, 3)))), f, size * scale(r, k) * s, cell, r, shade=sh, normals=cr.normal, wind=cr.wind, centred=True, seg=sg, droop=0, bow=bow if sg > 1 else 0, face_w=.7, tipwind=.1)


def scale(r, k):
    return r.uniform(.82, 1.18, k)


def tree_ashoka_a():
    """Sita-ashoka (Saraca asoca): tall oval evergreen crown, drooping leaves, orange-scarlet corymbs on the wood"""
    rng = np.random.default_rng(13)
    L = []
    for i, (z, r, lr) in enumerate([(3.4, 1.55, 1.05), (4.9, 2.1, 1.2), (6.5, 2.2, 1.25), (8.1, 1.9, 1.15), (9.6, 1.2, 1.0)]):
        for k in range(5):
            a = k * TAU / 5 + i * .63 + rng.normal(0, .15)
            q = r * rng.uniform(.85, 1.15)
            L.append((np.array([q * math.cos(a), q * math.sin(a), z + rng.normal(0, .3)]), lr * rng.uniform(.82, 1.18)))
    L.append((np.array([0, 0, 10.8]), 1.05)); L.append((np.array([0, 0, 7.0]), 1.8))
    return tree("tree_ashoka_a", 103, H=12, lobes=L, trunk=[(0, 0, 0), (.05, 0, 2), (-.05, .06, 4), (.04, 0, 6.5), (0, 0, 10.3)], r_trunk=.27, cell="ashoka", card=.95, ncards=3900,
                clump="clump_ashoka", natt=1500, step=.32, dk=.6, clear=2.0, up=.10, sag=.016, leaf_droop=.50, droop=.30, point=.6,
                extras=lambda *a: bloom_cards(*a, "ashoka_bloom", 420, .46, push=.24, seg=2), lod1=(260, 1.95), lod2=(46, 1.6))


def tree_banyan_a():
    rng = np.random.default_rng(14)
    L = lobes_dome(rng, np.array([0, 0, 6.9]), np.array([10.6, 10.0, 5.0]), 34, 2.15, -.16, .74)

    def roots(ctx, m0, m1, m2):
        r, sk, cr = ctx["rng"], ctx["sk"], ctx["cr"]
        rad = np.hypot(sk.P[:, 0], sk.P[:, 1])
        # columns fused around the bole
        for i in range(15):
            a = i * TAU / 15 + r.normal(0, .12)
            z = np.array([-.1, .4, 1.0, 1.9, 2.8, 3.7])
            q = np.array([1.30, 1.0, .82, .72, .66, .52]) * r.uniform(.85, 1.12)
            aa = a + np.linspace(0, r.normal(0, .55), 6)
            pts = np.stack([np.cos(aa) * q, np.sin(aa) * q, z], -1)
            rr = np.array([.32, .22, .18, .17, .16, .10]) * r.uniform(.55, 1.2)
            tube(m0, pts, rr, 8, col=cr.wood, uv0=(r.random(), r.random()))
            if i % 3 == 0:
                tube(m1, pts[[0, 1, 3, 5]], rr[[0, 1, 3, 5]] * 1.3, 5, col=cr.wood)
        # prop roots under the great limbs
        cand = np.flatnonzero((rad > 2.4) & (rad < 8.6) & (sk.P[:, 2] > 2.4) & (sk.P[:, 2] < 6.6) & (sk.r > .05))
        cand = cand[far_order(sk.P[cand] * [1, 1, .2], r, 19)]
        for j, i in enumerate(cand):
            top = sk.P[i]
            z = np.linspace(top[2], -.1, 9)
            wob = np.cumsum(r.normal(0, .06, (9, 2)), 0); wob -= wob[0]
            pts = np.column_stack([top[0] + wob[:, 0], top[1] + wob[:, 1], z])
            rr = r.uniform(.05, .17) * np.array([.85, .72, .75, .8, .86, .92, 1.0, 1.25, 2.0])
            tube(m0, pts, rr, 7, col=cr.wood, uv0=(r.random(), r.random()))
            tube(m1, pts[[0, 4, 7, 8]], rr[[0, 4, 7, 8]], 4, col=cr.wood)
            if j < 7:
                tube(m2, pts[[0, 8]], rr[[3, 6]] * 1.3, 3, col=cr.wood)
            for k in range(1):                            # thin companions twined beside the prop
                off = r.normal(0, .13, 2)
                tube(m0, pts[::2] + np.array([*off, 0]) * np.linspace(1.4, .5, 5)[:, None], np.full(5, r.uniform(.012, .03)), 4, col=cr.wood)
        # free-hanging aerial roots, in little curtains
        cand = np.flatnonzero((rad > 1.5) & (rad < 9.4) & (sk.P[:, 2] > 2.8) & (sk.P[:, 2] < 7.0) & (sk.r > .022))
        sites = cand[far_order(sk.P[cand] * [1, 1, .3], r, 40)]
        for n_, i in enumerate(sites):
            for k in range(int(r.integers(3, 8))):
                top = sk.P[i] + np.array([r.normal(0, .22), r.normal(0, .22), .05])
                ln = min(r.uniform(.8, 3.6), top[2] - .6)
                z = np.linspace(0, -ln, 4)
                pts = top + np.column_stack([np.cumsum(r.normal(0, .03, 4)), np.cumsum(r.normal(0, .03, 4)), z])
                w = cr.wind(top[None])[0]
                tube(m0, pts, np.array([.015, .012, .010, .004]) * r.uniform(.8, 1.6), 3, col=np.stack([np.full(4, .7), w + .35 * np.linspace(0, 1, 4) ** 2, np.full(4, .4)], -1))
                if k == 0 and n_ < 20:
                    tube(m1, pts[[0, 3]], [.028, .012], 3, col=np.array([[.7, w, .4], [.7, w + .3, .4]]))
    return tree("tree_banyan_a", 104, H=12.4, lobes=L, trunk=[(0, 0, 0), (.05, 0, 1.2), (0, .1, 2.4), (.1, .05, 3.6), (.1, 0, 5.2)], r_trunk=.74, cell="banyan", card=1.20, ncards=5000,
                limbs=ring(7, .60, 20, 5.2, .18, .2, 4, .12), clump="clump_banyan", natt=2300, step=.46, dk=.85, clear=4.0, up=.03, inertia=.45, sag=.004, droop=.10, extras=roots, lod1=(396, 2.35), lod2=(46, 1.6), wood_min=.038, flare=.6)


def tree_kadamba_a():
    """kadamba: straight bole, level tiers of limbs, broad head of golden globes"""
    rng = np.random.default_rng(15)
    L = []
    for i, (z, r, n, lr) in enumerate([(4.9, 3.9, 8, 1.3), (7.2, 4.1, 8, 1.4), (9.5, 3.1, 7, 1.35), (11.4, 1.6, 5, 1.2)]):
        for k in range(n):
            a = k * TAU / n + i * .5 + rng.normal(0, .14)
            q = r * rng.uniform(.82, 1.12)
            L.append((np.array([q * math.cos(a), q * math.sin(a), z + rng.normal(0, .3)]), lr * rng.uniform(.82, 1.18)))
    L += [(np.array([0, 0, 12.6]), 1.2), (np.array([0, 0, 8.4]), 2.3)]

    def globes(ctx, m0, m1, m2):
        r, cr = ctx["rng"], ctx["cr"]
        p, N = surface_sites(ctx, 330, 0, .16)
        for m, k, s in ((m0, 330, .125), (m1, 150, .19), (m2, 40, .34)):
            q = np.repeat(p[:k], 2, 0)
            f = unit(r.normal(0, 1, (k, 3)) * [1, 1, .2]); f2 = unit(np.cross(f, UP))
            fc = np.stack([f, f2], 1).reshape(-1, 3)
            if m is m2:
                q, fc = p[:k] - N[:k] * .4, N[:k]
            cards(m, q, np.tile(UP, (len(q), 1)), fc, s, "kadamba_ball", r, shade=lambda z: np.maximum(cr.ao(z), .9), normals=cr.normal, wind=cr.wind, centred=True, seg=1, droop=0, tipwind=.1, phase=np.repeat(r.random(k), len(q) // k))
    return tree("tree_kadamba_a", 105, H=14, lobes=L, trunk=[(0, 0, 0), (.03, 0, 3), (-.03, .03, 6), (0, 0, 9), (0, 0, 12.2)], r_trunk=.35, cell="kadamba", card=1.0, ncards=4400,
                limbs=ring(5, .30, 14, 2.4, .25, .1, 5, .02) + ring(5, .46, 14, 2.6, .25, .7, 6, .02) + ring(5, .64, 16, 2.2, .25, .3, 7, .02) + ring(4, .80, 24, 1.4, .3, .9, 8, .02),
                clump="clump_kadamba", natt=1800, step=.36, dk=.66, clear=3.4, up=.0, inertia=.55, sag=.008, droop=.12, wood_min=.026, extras=globes, lod1=(297, 2.1), lod2=(46, 1.6))


def tree_parijata_a():
    """the celebrated parijata, brought from heaven for Satyabhama: low, many-stemmed, snowed under with blossom"""
    rng = np.random.default_rng(16)
    L = lobes_dome(rng, np.array([0, 0, 3.9]), np.array([3.8, 3.6, 2.8]), 21, 1.05, -.46, .72, .14)

    def stars(ctx, m0, m1, m2):
        r, cr = ctx["rng"], ctx["cr"]
        p, N = surface_sites(ctx, 1600, 0, .07)
        p = p + r.normal(0, .06, p.shape)
        n = len(p)
        fc = unit(N + .55 * r.normal(0, 1, (n, 3)))
        cards(m0, p, unit(np.cross(fc, r.normal(0, 1, (n, 3)))), fc, r.uniform(.080, .115, n), "parijata_flower", r, shade=lambda q: np.maximum(cr.ao(q), .9), normals=cr.normal, wind=cr.wind, centred=True, seg=1, droop=0, tipwind=.12, face_w=.8)
    return tree("tree_parijata_a", 106, H=6.7, lobes=L, trunk=[(0, 0, 0), (.06, .02, .25), (.02, .05, .5), (.04, 0, .8)], r_trunk=.21, cell="parijata_blossom", alt="parijata", altfrac=.27, card=.70, ncards=4400,
                limbs=ring(6, .62, 56, 2.0, .10, .2, 9, .3), clump="clump_parijata", natt=1700, step=.24, dk=.44, clear=.7, up=.04, sag=.026, droop=.22, leaf_droop=.22, extras=stars, lod1=(297, 2.1), lod2=(46, 1.6), wood_min=.021, flare=.8)


def tree_palasha_a():
    """flame of the forest: crooked grey wood, nearly leafless, every twig alight"""
    rng = np.random.default_rng(17)
    L = lobes_dome(rng, np.array([.2, 0, 5.4]), np.array([4.1, 3.8, 3.5]), 17, .98, -.40, .82, .16)[1:]
    return tree("tree_palasha_a", 107, H=9.0, lobes=L, trunk=[(0, 0, 0), (.24, .05, .7), (.08, .20, 1.4), (.36, .08, 2.2), (.15, -.05, 3.2)], r_trunk=.26, cell="palasha", card=.74, ncards=3000,
                limbs=ring(5, .72, 40, 2.4, .25, .6, 10, .25), clump="clump_palasha", natt=950, step=.30, dk=.58, clear=2.3, jitter=.36, inertia=.15, up=.08, sag=.0, droop=.04, point=.72, leafdepth=3, tipbias=1.0,
                lod1=(266, 1.75), lod2=(46, 1.6), wood_min=.010)


def tree_champak_a():
    """champak: tall leader, tapering cone of bright leaves, golden blossom at the shoot ends"""
    rng = np.random.default_rng(18)
    L = []
    for i, (z, r, n, lr) in enumerate([(4.2, 2.2, 6, 1.05), (6.0, 2.5, 7, 1.1), (7.9, 2.1, 6, 1.05), (9.6, 1.55, 5, .95), (11.1, .85, 4, .8)]):
        for k in range(n):
            a = k * TAU / n + i * .55 + rng.normal(0, .16)
            q = r * rng.uniform(.82, 1.15)
            L.append((np.array([q * math.cos(a), q * math.sin(a), z + rng.normal(0, .28)]), lr * rng.uniform(.82, 1.2)))
    L += [(np.array([0, 0, 12.2]), .85), (np.array([0, 0, 7.4]), 1.7)]

    def gold(ctx, m0, m1, m2):
        r, cr = ctx["rng"], ctx["cr"]
        p, N = surface_sites(ctx, 420, 0, .08)
        n = len(p)
        ax = unit(N * .6 + UP * .7 + .3 * r.normal(0, 1, (n, 3)))
        sh = lambda q: np.maximum(cr.ao(q), .9)
        for f in (unit(N + .6 * r.normal(0, 1, (n, 3))), unit(np.cross(ax, N + .1) + .3 * r.normal(0, 1, (n, 3)))):
            cards(m0, p, ax, f, r.uniform(.15, .20, n), "champak_flower", r, shade=sh, normals=cr.normal, wind=cr.wind, seg=1, droop=0, tipwind=.1)
        cards(m1, p[:210], ax[:210], N[:210], .27, "champak_flower", r, shade=sh, normals=cr.normal, wind=cr.wind, seg=1, droop=0, tipwind=.1)
    return tree("tree_champak_a", 108, H=13.2, lobes=L, trunk=[(0, 0, 0), (.03, .02, 3), (-.04, 0, 6), (.03, 0, 9), (0, 0, 12.2)], r_trunk=.27, cell="champak", card=.90, ncards=4000,
                clump="clump_champak", natt=1500, step=.33, dk=.6, clear=2.7, up=.10, inertia=.4, sag=.010, droop=.14, extras=gold, lod1=(266, 1.95), lod2=(46, 1.6))


# ---------------------------------------------------------------------------------------------- palms and banana
def palm(name, seed, H, lean, nf=25):
    rng = np.random.default_rng(seed)
    t = np.linspace(0, 1, int(H / .5) + 1)
    x = lean[0] * (t ** 1.6 * 1.35 - .35 * t ** 4); y = lean[1] * np.sin(t * math.pi * .9) * (1 - t * .3)
    axis = np.column_stack([x, y, t * H])
    axis += np.column_stack([np.sin(t * 9 + seed) * .03, np.cos(t * 7 + seed) * .03, 0 * t]) * t[:, None]
    top = axis[-1]
    rad = .125 + .055 * np.exp(-t * 14) + .035 * (1 - t) + .16 * np.exp(-t * H / .28)
    wind = lambda p: np.clip(.30 * (np.asarray(p)[:, 2] / H) ** 2, 0, .3)
    out = {}
    pc = cell_uv("palm_trunk")
    for lod, (sides, sub) in enumerate([(12, 1), (7, 3), (4, 7)]):
        mb = Mesh()
        # trunk: each ring-scar panel is mapped to the whole cell
        idx = np.unique(np.append(np.arange(0, len(t), sub), len(t) - 1))
        for a, b in zip(idx[:-1], idx[1:]):
            m = b - a
            pts = axis[a:b + 1:max(m, 1)] if m > 1 else axis[a:b + 1]
            rr = rad[[a, b]]
            half = (a // max(sub, 1)) % 2
            v0, v1 = (pc[1], (pc[1] + pc[3]) / 2) if half == 0 else ((pc[1] + pc[3]) / 2, pc[3])
            if sub > 1:
                v0, v1 = pc[1], pc[3]
            pp = pts.copy()
            if a == 0:
                pp[0, 2] = -.15
            Tn = unit(np.array([axis[min(a + 1, len(axis) - 1)] - axis[max(a - 1, 0)], axis[min(b + 1, len(axis) - 1)] - axis[max(b - 1, 0)]]))
            th = np.linspace(0, TAU, sides + 1)
            V, N = [], []
            for q, T, r in zip(pp, Tn, rr):
                u = unit(np.array([1.0, 0, 0]) - T * T[0]); w = np.cross(T, u)
                d = np.cos(th)[:, None] * u + np.sin(th)[:, None] * w
                V.append(q + d * r); N.append(d)
            tri = np.abs((np.linspace(0, 4, sides + 1) % 2) - 1)
            uv = np.stack([np.tile(pc[0] + (pc[2] - pc[0]) * (.02 + .96 * tri), 2), np.repeat([v0 + 1e-4, v1 - 1e-4], sides + 1)], -1)
            z = np.repeat(pp, sides + 1, 0)
            ao = np.where(z[:, 2] > H - .8, .6, 1.0) * (.75 + .25 * smooth(0, .6, z[:, 2]))
            mb.add(np.concatenate(V), np.concatenate(N), uv, np.stack([ao, wind(z), 0 * ao], -1), grid_faces(sides, 1), "foliage")
        if lod < 2:
            # fibrous boss where the fronds sheath
            ball(mb, top + UP * .1, .20, swatch_uv("coconut_brown"), 8 if lod == 0 else 5, 5 if lod == 0 else 3, 1.8, UP, (.55, .3, 0))
        fr = np.random.default_rng(seed + 5)
        n = nf if lod < 2 else 13
        for i in range(n):
            f = (i + .5) / n                                    # 0 = young spear at the top, 1 = old frond hanging low
            az = i * 2.39996 + fr.normal(0, .12)
            el = math.radians(80 - 112 * f ** 1.15 + fr.normal(0, 5))
            Lf = (3.4 + 1.5 * math.sin(math.pi * min(f * .8 + .18, 1))) * fr.uniform(.93, 1.06)
            k = 12 if lod == 0 else (7 if lod == 1 else 4)
            hd = np.array([math.cos(az), math.sin(az), 0])
            s = np.linspace(0, 1, 41)
            e = el - (1.05 + .35 * f) * s ** 1.35 * (1.15 - .35 * f)      # gravity curls the rachis over
            e = np.maximum(e, -1.45)
            d = np.cos(e)[:, None] * hd + np.sin(e)[:, None] * UP
            tw = np.cross(hd, UP) * fr.normal(0, .06)
            d = unit(d + tw * s[:, None])
            c = top + UP * (.18 - .25 * f) + np.cumsum(np.vstack([[0, 0, 0], d[:-1]]), 0) * Lf / 40
            side0 = unit(np.cross(d, UP) + 1e-6)
            nup = unit(np.cross(side0, d))
            ph = fr.random()
            w0 = .30
            aof = (.55 + .45 * (1 - f)) if f > .5 else 1.0
            c1 = lambda q, sv: np.stack([np.clip((.42 + .58 * smooth(0, .35, sv)) * (aof * .6 + .4), 0, 1), w0 + .7 * sv ** 1.6 * .8, np.full(len(sv), ph)], -1)
            if lod == 0:
                ii = np.linspace(0, 40, k + 1).astype(int)
                tube(mb, c[ii], .034 * (1 - s[ii]) ** .8 + .004, 4, "foliage", cell=swatch_uv("stem_green"), col=lambda q, ii=ii: c1(q, s[ii]))
                m = 46
                sv = np.repeat(np.linspace(.11, .995, m), 2)
                sg = np.tile([1.0, -1.0], m)
                jj = np.minimum((sv * 40).astype(int), 39); fx = (sv * 40 - jj)[:, None]
                b = c[jj] * (1 - fx) + c[jj + 1] * fx
                dv, sd, up_ = d[jj], side0[jj] * sg[:, None], nup[jj]
                prof = (.50 + .50 * smooth(0, .22, sv)) * (1 - .62 * smooth(.45, 1.0, sv))
                ll = 1.02 * prof * fr.uniform(.90, 1.06, 2 * m)
                fwd = .42 + 1.25 * sv ** 2
                dir0 = unit(sd + dv * fwd[:, None] + up_ * .22 + fr.normal(0, .06, (2 * m, 3)))
                sag = (.26 + .34 * f) * ll
                p1 = b + dir0 * (ll * .5)[:, None] - UP * (sag * .22)[:, None]
                p2 = b + dir0 * (ll * .97)[:, None] - UP * (sag * 1.05)[:, None]
                wv = unit(np.cross(dir0, up_ + .001)) * sg[:, None]
                wd = (.032 * (1 - .35 * sv))[:, None]
                V = np.stack([b - wv * wd * .55, b + wv * wd * .55, p1 - wv * wd, p1 + wv * wd, p2], 1).reshape(-1, 3)
                u0, v0, u1, v1 = cell_uv("coconut_leaflet")
                uv = np.tile(np.array([[u0 + .12 * (u1 - u0), v0 + .004], [u1 - .12 * (u1 - u0), v0 + .004], [u0 + .02 * (u1 - u0), (v0 + v1) / 2], [u1 - .02 * (u1 - u0), (v0 + v1) / 2], [(u0 + u1) / 2, v1 - .004]]), (2 * m, 1))
                fc = np.array([[0, 1, 3], [0, 3, 2], [2, 3, 4]])
                F = (fc[None] + (np.arange(2 * m) * 5)[:, None, None]).reshape(-1, 3)
                N = unit(np.repeat(up_ * .75 + UP * .35 + sd * .30, 5, 0) + np.repeat(fr.normal(0, .12, (2 * m, 3)), 5, 0))
                g = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
                bad = (g * N[F].mean(1)).sum(1) < 0
                F[bad] = F[bad][:, [0, 2, 1]]
                col = np.repeat(c1(b, sv), 5, 0)
                col[:, 1] = np.clip(col[:, 1] + np.tile([0, 0, .06, .06, .16], 2 * m), 0, 1)
                col[:, 0] *= np.tile([.70, .70, .95, .95, 1], 2 * m)
                mb.add(V, N, uv, col, F, "foliage")
            else:
                u0, v0, u1, v1 = cell_uv("coconut_frond")
                ii = np.linspace(0, 40, k + 1).astype(int)
                wid = 1.0 if lod == 1 else 1.1
                for sg in (1.0, -1.0):
                    A = c[ii]
                    out_ = unit(side0[ii] * sg - UP * (.28 + .45 * f) + nup[ii] * .25)
                    B = A + out_ * wid * .92
                    V = np.stack([A, B], 1).reshape(-1, 3)
                    uv = np.stack([np.repeat(u0 + (u1 - u0) * (.01 + .98 * s[ii]), 2), np.tile([v0 + .0008, v1 - .001], k + 1)], -1)
                    N = np.repeat(unit(nup[ii] * .8 + UP * .35 + side0[ii] * sg * .4), 2, 0)
                    F = grid_faces(1, k)
                    g = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
                    bad = (g * N[F].mean(1)).sum(1) < 0
                    F[bad] = F[bad][:, [0, 2, 1]]
                    col = np.repeat(c1(A, s[ii]), 2, 0); col[1::2, 1] = np.clip(col[1::2, 1] + .12, 0, 1)
                    mb.add(V, N, uv, col, F, "foliage")
        cr = np.random.default_rng(seed + 9)
        if lod < 2:
            for i in range(11 if lod == 0 else 6):
                a = i * 2.4 + cr.normal(0, .3)
                q = top + np.array([math.cos(a) * .33, math.sin(a) * .33, -.16 - .26 * cr.random()])
                ball(mb, q, .125 * cr.uniform(.85, 1.1), swatch_uv("coconut_green" if cr.random() < .7 else "banana_yellow"), 8 if lod == 0 else 5, 6 if lod == 0 else 3, 1.18, UP + cr.normal(0, .3, 3), (.62, .3, 0))
        out[f"{name}_LOD{lod}"] = mb
    return out


def banana():
    """kadali: one fruiting stem, as set at festival gates"""
    out = {}
    sc, lc = cell_uv("banana_stem"), cell_uv("banana_leaf")
    for lod in range(3):
        rng = np.random.default_rng(21)
        mb = Mesh()
        n = [9, 5, 3][lod]
        z = np.linspace(0, 2.05, n)
        ax = np.column_stack([.05 * np.sin(z * 1.4), .03 * np.sin(z * 1.1), z]); ax[0, 2] = -.1
        r = .125 - .030 * z + .05 * np.exp(-z / .15)
        wf = lambda q: np.stack([.72 + .28 * smooth(0, .5, q[:, 2]), .10 * (q[:, 2] / 2.1) ** 2, 0 * q[:, 2]], -1)
        tube(mb, ax, r, [12, 7, 4][lod], "foliage", cell=sc, col=wf)
        top = ax[-1]
        nl = [9, 8, 6][lod]
        for i in range(nl):
            f = (i + .5) / nl
            az = i * 2.39996 + .5 + rng.normal(0, .15)
            # keep the front, where the bunch hangs, a little more open
            el = math.radians(82 - 62 * f + rng.normal(0, 4))
            L = 2.15 * rng.uniform(.88, 1.06) * (.80 + .25 * math.sin(math.pi * min(f + .15, 1)))
            hd = np.array([math.cos(az), math.sin(az), 0])
            s = np.linspace(0, 1, 41)
            pet = .15
            e = el - 1.55 * (.55 + .55 * f) * np.clip((s - pet * .5), 0, 1) ** 1.35
            d = np.cos(e)[:, None] * hd + np.sin(e)[:, None] * UP
            c = top + np.array([0, 0, -.18 * f]) + np.cumsum(np.vstack([[0, 0, 0], d[:-1]]), 0) * L / 40
            sd = unit(np.cross(d, UP) + 1e-6); nu = unit(np.cross(sd, d))
            ph = rng.random(); w0 = .10
            if lod < 2:
                ii = np.array([0, 3, 7])
                tube(mb, c[ii], [.040, .026, .018], 5 if lod == 0 else 3, "foliage", cell=swatch_uv("banana_green"), col=lambda q: np.array([[.6, w0, ph], [.8, w0 + .02, ph], [.9, w0 + .05, ph]]))
            ns, nw = [(12, 4), (6, 2), (3, 2)][lod]
            ii = np.linspace(5, 40, ns + 1).astype(int)
            t = np.linspace(0, 1, ns + 1)
            wd = np.linspace(-1, 1, nw + 1)
            hw = .33 * rng.uniform(.9, 1.08)
            fold = .42 - .75 * t                                   # trough near the base, drooping sides at the tip
            V = c[ii][:, None] + sd[ii][:, None] * (wd * hw)[None, :, None] * np.cos(fold)[:, None, None] + nu[ii][:, None] * (np.abs(wd)[None] ** 1.3 * hw * np.sin(fold)[:, None])[..., None]
            V = V - UP * (np.abs(wd)[None] ** 2 * (.05 + .10 * t[:, None]) * rng.uniform(.6, 1.4))[..., None]
            N = unit(nu[ii][:, None] + sd[ii][:, None] * (-np.sign(wd) * np.abs(wd))[None, :, None] * np.sin(fold)[:, None, None] * .8 + UP * .25)
            u0, v0, u1, v1 = lc
            uv = np.stack(np.broadcast_arrays((u0 + (u1 - u0) * (.004 + .992 * t))[:, None], (v0 + (v1 - v0) * (.5 + .5 * wd * .99))[None]), -1)
            F = grid_faces(nw, ns)
            VV, NN = V.reshape(-1, 3), N.reshape(-1, 3)
            g = np.cross(VV[F[:, 1]] - VV[F[:, 0]], VV[F[:, 2]] - VV[F[:, 0]])
            bad = (g * NN[F].mean(1)).sum(1) < 0
            F[bad] = F[bad][:, [0, 2, 1]]
            ao = np.repeat(.55 + .45 * smooth(0, .4, t), nw + 1) * (1 - .12 * f)
            w = w0 + .75 * np.repeat(t ** 1.5, nw + 1) + .12 * np.tile(np.abs(wd), ns + 1) * np.repeat(t, nw + 1)
            mb.add(VV, NN, uv, np.stack([ao, np.clip(w, 0, 1), np.full(len(w), ph)], -1), F, "foliage")
        # the bunch arches out to the front (-Y) and hangs
        s = np.linspace(0, 1, 15)
        e = 1.25 - 2.75 * smooth(0, .55, s)
        d = np.stack([0 * e + .06, -np.cos(e), np.sin(e)], -1)
        c = top + UP * -.02 + np.cumsum(np.vstack([[0, 0, 0], d[:-1]]), 0) * 1.35 / 14
        ii = [np.arange(15), np.array([0, 3, 6, 9, 14]), np.array([0, 6, 14])][lod]
        tube(mb, c[ii], np.linspace(.034, .018, len(ii)), [6, 4, 3][lod], "foliage", cell=swatch_uv("banana_green"), col=(.75, .12, .2))
        a = c[14]
        ball(mb, a - UP * .12, .062, swatch_uv("banana_bract"), [10, 6, 4][lod], [7, 4, 3][lod], 2.1, -UP, (.95, .16, .2), lambda x: 1 - .35 * x)
        if lod == 0:
            for h in range(7):                                      # hands of green-gold fruit curving upward
                q = c[6 + h] if 6 + h < 14 else c[13]
                nf = 13 - h
                for k in range(nf):
                    az = k * TAU / nf + h * .4
                    o = np.array([math.cos(az), math.sin(az), 0])
                    L = .175 - .008 * h
                    t = np.linspace(0, 1, 5)
                    ang = -.15 + 1.35 * t
                    dd = np.cos(ang)[:, None] * o + np.sin(ang)[:, None] * UP
                    pts = q + o * .02 + np.cumsum(np.vstack([[0, 0, 0], dd[:-1]]), 0) * L / 4
                    tube(mb, pts, np.array([.009, .019, .021, .018, .006]), 5, "foliage", cell=swatch_uv("banana_yellow" if rng.random() < .30 - .03 * h else "banana_green"), col=np.stack([.62 + .38 * t, np.full(5, .13), np.full(5, .2)], -1))
        elif lod == 1:
            for h in range(4):
                q = c[6 + 2 * h] if 6 + 2 * h < 14 else c[13]
                nf = 7
                for k in range(nf):
                    az = k * TAU / nf + h * .4
                    o = np.array([math.cos(az), math.sin(az), 0])
                    tube(mb, np.array([q + o * .02, q + o * .12 + UP * .02, q + o * .16 + UP * .13]), [.018, .036, .010], 3, "foliage", cell=swatch_uv("banana_green"), col=(.85, .13, .2))
        else:
            ball(mb, c[10], .15, swatch_uv("banana_green"), 5, 3, 1.7, UP, (.8, .13, .2))
        out[f"plant_banana_a_LOD{lod}"] = mb
    return out


# ---------------------------------------------------------------------------------------------- small plants
class Dome:
    """light and wind for a low plant of height H and radius R"""

    def __init__(self, H, R, floor=.38, upw=.5, windk=.5):
        self.H, self.R, self.floor, self.upw, self.k = H, R, floor, upw, windk

    def ao(self, p):
        q = np.sqrt((np.hypot(p[:, 0], p[:, 1]) / self.R) ** 2 + (p[:, 2] / self.H) ** 2)
        return self.floor + (1 - self.floor) * smooth(.25, .95, q) * (.45 + .55 * smooth(0, .55 * self.H, p[:, 2]))

    def normal(self, p):
        return unit(p / np.array([self.R, self.R, self.H]) * [1, 1, .8] + UP * self.upw)

    def wind(self, p):
        return np.clip(self.k * (np.clip(p[:, 2], 0, None) / self.H) ** 1.4, 0, 1)


def shrub(name, seed, H, R, cell, spec, flower=None, floor=.38):
    """spec per LOD: (n cards, size, segments); sprays rise from the crown of the root and fill a dome"""
    out = {}
    D = Dome(H, R, floor)
    for lod, (n, sz, seg) in enumerate(spec):
        rng = np.random.default_rng(seed)
        mb = Mesh()
        i = np.arange(n)
        f = (i + .5) / n
        az = i * 2.39996 + rng.normal(0, .2, n)
        lean = np.sqrt(f) * 1.12 + rng.normal(0, .08, n)
        hd = np.column_stack([np.cos(az), np.sin(az), 0 * az])
        axis = unit(hd * np.sin(lean)[:, None] + UP * np.cos(lean)[:, None])
        size = sz * rng.uniform(.82, 1.12, n)
        reach = np.maximum(np.where(rng.random(n) < .55, 1.0, .0) * (1 / np.sqrt((np.sin(lean) / R) ** 2 + (np.cos(lean) / H) ** 2) - size * .92), 0)
        base = axis * reach[:, None] * rng.uniform(.75, 1.0, n)[:, None] + hd * .05 * R
        base[:, 2] = np.maximum(base[:, 2] - .02, -.02)
        face = unit(hd * .75 + UP * .55 + rng.normal(0, .42, (n, 3)))
        cards(mb, base, axis, face, size, cell, rng, shade=D.ao, normals=D.normal, wind=D.wind, droop=.10, seg=seg, tipwind=.25, fold=.55 if lod == 0 else 0)
        if flower and lod < len(flower) and flower[lod]:
            fc, k, fs = flower[lod]
            i = np.arange(k); az = i * 2.39996; el = np.arccos(1 - (i + .5) / k * .92)
            o = np.column_stack([np.cos(az) * np.sin(el), np.sin(az) * np.sin(el), np.cos(el)])
            p = o * [R, R, H] * rng.uniform(.74, .88, k)[:, None]
            fa = unit(o + .3 * rng.normal(0, 1, (k, 3)))
            cards(mb, p, unit(np.cross(fa, rng.normal(0, 1, (k, 3)))), fa, fs * rng.uniform(.85, 1.1, k), fc, rng, shade=lambda q: np.maximum(D.ao(q), .85), normals=D.normal, wind=D.wind, centred=True, seg=1, droop=0, tipwind=.08, face_w=.8)
        out[f"{name}_LOD{lod}"] = mb
    return out


def flowerbed(name, seed, cell):
    out = {}
    for lod, (n, w, seg) in enumerate([(74, .50, 2), (17, .86, 1)]):
        rng = np.random.default_rng(seed)
        mb = Mesh()
        i = np.arange(n); q = np.sqrt((i + .5) / n) * .70; az = i * 2.39996 + rng.normal(0, .2, n)
        base = np.column_stack([q * np.cos(az), q * np.sin(az), np.full(n, -.02)])
        axis = unit(UP + np.column_stack([np.cos(az), np.sin(az), 0 * az]) * (q * .45)[:, None] + rng.normal(0, .10, (n, 3)))
        yaw = rng.uniform(0, math.pi, n)
        face = np.column_stack([np.cos(yaw), np.sin(yaw), np.full(n, .55)])
        size = w * rng.uniform(.84, 1.14, n) * (1 - .18 * (q / .7) ** 2)
        H = .52
        ao = lambda p: (.36 + .64 * smooth(.02, H * .8, p[:, 2])) * (.86 + .14 * smooth(.3, .75, np.hypot(p[:, 0], p[:, 1])))
        nm = lambda p: unit(np.column_stack([p[:, 0], p[:, 1], np.full(len(p), .85)]))
        cards(mb, base, axis, face, size, cell, rng, shade=ao, normals=nm, wind=lambda p: np.clip(.5 * np.clip(p[:, 2], 0, 9) / H, 0, .5), droop=.05, seg=seg, tipwind=.35, face_w=.35)
        out[f"{name}_LOD{lod}"] = mb
    return out


def tuft(name, seed, cell, H, R, spec, aspect=1.0, sink=.02):
    out = {}
    for lod, (n, seg) in enumerate(spec):
        rng = np.random.default_rng(seed)
        mb = Mesh()
        i = np.arange(n); q = np.sqrt((i + .5) / n) * R; az = i * 2.39996 + rng.normal(0, .3, n)
        base = np.column_stack([q * np.cos(az), q * np.sin(az), np.full(n, -sink)])
        axis = unit(UP + np.column_stack([np.cos(az), np.sin(az), 0 * az]) * (.26 * q / R)[:, None] + rng.normal(0, .04, (n, 3)))
        yaw = i * math.pi / max(n, 1) * (1 if n < 5 else 1.9) + rng.normal(0, .2, n)
        face = np.column_stack([np.cos(yaw), np.sin(yaw), np.full(n, .25)])
        ao = lambda p: .40 + .60 * smooth(0, H * .7, p[:, 2])
        nm = lambda p: unit(np.column_stack([p[:, 0] / R * .5, p[:, 1] / R * .5, np.full(len(p), 1.0)]))
        cards(mb, base, axis, face, H * rng.uniform(.82, 1.06, n), cell, rng, shade=ao, normals=nm, wind=lambda p: 0 * p[:, 2], droop=.04, seg=seg, tipwind=1.0, face_w=.25, aspect=aspect)
        out[f"{name}_LOD{lod}"] = mb
    return out


def creeper():
    """madhavi: flowering curtain, back plane at glTF Z=0, falling toward +Z; hangs from Y=3 to about Y=0.2"""
    out = {}
    for lod, (cols_, dz, sz, seg) in enumerate([(13, .235, .62, 2), (6, .50, .98, 1), (3, .95, 1.45, 1)]):
        rng = np.random.default_rng(31)
        mb = Mesh()
        B, A, Fc, S = [], [], [], []
        for i in range(cols_):
            x = (i + .5) / cols_ * 2.3 - 1.15
            xn = x / 1.2
            ln = 1.55 + .75 * (.5 + .5 * math.sin(x * 5.2 + 1)) + .55 * rng.random() + .30 * abs(xn) ** 2
            k = max(int(ln / dz), 2)
            for j in range(k):
                z = 3.0 - j * dz * rng.uniform(.96, 1.04) - rng.uniform(0, .10)
                if z - sz < .10:
                    continue
                dep = .10 + .10 * (.5 + .5 * math.sin(x * 9 + z * 2.2)) + .18 * math.sin(math.pi * min((3.0 - z) / 2.6 + .1, 1)) + rng.uniform(-.06, .12)
                B.append([x + rng.normal(0, .07), -max(dep, .05), z])
                A.append([rng.normal(0, .20) + .18 * xn, rng.normal(-.05, .10), -1.0])
                Fc.append([xn * .55 + rng.normal(0, .38), -1.0, rng.normal(.25, .25)])
                S.append(sz * rng.uniform(.82, 1.15) * (1.08 - .16 * j / k))
        # the gathered head along the beam
        m = [16, 5, 0][lod]
        for i in range(m):
            x = (i + .5) / m * 2.3 - 1.15
            B.append([x, -.16 + rng.normal(0, .03), 2.92 + rng.normal(0, .03)]); A.append([rng.choice([-1, 1]) * 1.0, -.35, .05 + rng.normal(0, .2)]); Fc.append([0, -.8, .7]); S.append(sz * .62)
        B, A, Fc, S = (np.array(z, float) for z in (B, A, Fc, S))
        ao = lambda p: np.clip(.42 + .58 * smooth(-.02, .34, -p[:, 1]), 0, 1) * (.88 + .12 * smooth(.2, 2.4, p[:, 2]))
        nm = lambda p: unit(np.column_stack([p[:, 0] / 1.25 * .55 + .25 * np.sin(p[:, 0] * 8), np.full(len(p), -1.0), .45 + 0 * p[:, 0]]))
        cards(mb, B, A, Fc, S, "creeper", rng, shade=ao, normals=nm, wind=lambda p: np.clip(.28 * (3 - p[:, 2]) / 2.8, 0, .3), droop=0, seg=seg, tipwind=.30, hang=True, bow=.08)
        if lod == 0:
            for i in range(7):                                   # woody stems against the wall
                x = i * .37 - 1.1
                z = np.linspace(3.0, .55 + rng.uniform(0, .5), 9)
                pts = np.column_stack([x + .09 * np.sin(z * 2.6 + i), np.full(9, -.05), z])
                tube(mb, pts, np.linspace(.018, .007, 9), 4, col=(.5, .05, 0))
        out[f"creeper_madhavi_LOD{lod}"] = mb
    return out


# ---------------------------------------------------------------------------------------------- lotuses
def lotus_petal(mb, uvc, L, W, az, el, z0, r0, curl, cup, rng, nu, nv, pointed, ao0, wind, tone=1.0):
    """one petal: spoon-shaped surface, base on the receptacle, heading az, opening angle el from vertical"""
    t = 1 - (1 - np.linspace(0, 1, nv + 1)) ** 1.45           # rings crowd toward the tip, where the outline turns
    u = np.linspace(-1, 1, nu + 1)
    # outline: narrow claw, full belly, small point
    kx = [0, .08, .20, .36, .52, .66, .78, .88, .95, .985, 1]
    broad = [.20, .30, .52, .82, .98, 1.0, .90, .68, .40, .16, .012]
    slim = [.26, .40, .66, .92, 1.0, .92, .74, .49, .26, .10, .012]
    w = W * ((1 - pointed) * np.interp(t, kx, broad) + pointed * np.interp(t, kx, slim))
    if curl[1] is None:                                        # bud: swell quickly, then a long taper to the point
        e = el - curl[0] * (1 - np.exp(-4.6 * t))
    else:
        e = el - curl[0] * t + curl[1] * t ** 2.4             # first cup inward, then the tip flicks
    ds = (L * np.diff(t))[:, None]
    hd = np.array([math.cos(az), math.sin(az), 0]); sd = np.array([-math.sin(az), math.cos(az), 0])
    dirs = np.sin(e)[:, None] * hd + np.cos(e)[:, None] * UP
    mid = (dirs[:-1] + dirs[1:]) / 2
    c = hd * r0 + UP * z0 + np.cumsum(np.vstack([[0, 0, 0], mid * ds]), 0)
    nin = np.cos(e)[:, None] * -hd + np.sin(e)[:, None] * UP     # upper face: toward the flower axis when closed, up when open
    cp = cup * w * (1.15 - .35 * t)
    V = c[:, None] + sd * (w[:, None] * u[None])[..., None] + nin[:, None] * ((np.abs(u) ** 2)[None] * cp[:, None])[..., None]
    V = V + nin[:, None] * (rng.normal(0, .014) * L * np.sin(u * 3 + rng.uniform(0, 6))[None] * t[:, None])[..., None]
    du = np.gradient(V, axis=1); dv = np.gradient(V, axis=0)
    N = unit(np.cross(du, dv)); s = np.sign((N * nin[:, None]).sum(-1, keepdims=True)); N = N * np.where(s == 0, 1, s)
    u0, v0, u1, v1 = uvc
    pad = .02
    uv = np.stack(np.broadcast_arrays((u0 + (u1 - u0) * (.5 + (.5 - pad) * u * .96))[None], (v0 + (v1 - v0) * (pad + (1 - 2 * pad) * t))[:, None]), -1)
    F = grid_faces(nu, nv)
    VV, NN = V.reshape(-1, 3), N.reshape(-1, 3)
    g = np.cross(VV[F[:, 1]] - VV[F[:, 0]], VV[F[:, 2]] - VV[F[:, 0]])
    bad = (g * NN[F].mean(1)).sum(1) < 0
    F[bad] = F[bad][:, [0, 2, 1]]
    ao = ao0 + (1 - ao0) * smooth(0, .62, t)
    col = np.stack([np.repeat(ao * tone, nu + 1), np.full(len(VV), wind), np.full(len(VV), rng.random() * .1 + .4)], -1)
    mb.add(VV, NN, uv, np.clip(col, 0, 1), F, "foliage")


def lotus_flower(name, seed, kind, stem=.30):
    """open bloom on a short stem above the water, about 0.30 m across"""
    out = {}
    uvc = cell_uv("lotus_petal_" + kind)
    star = kind == "blue"                                    # nilotpala: slimmer, starry petals
    for lod in range(2):
        rng = np.random.default_rng(seed)
        mb = Mesh()
        nu, nv = [(6, 11), (2, 5)][lod]
        W0 = .036 if star else .053
        # (count, length, half width, opening angle from vertical, occlusion at the claw, (cupping, tip recurve))
        whorls = ([(8, .150, W0, 1.42, .30, (.34, .22)), (8, .146, W0, 1.18, .30, (.42, .22)), (8, .130, W0 * .92, .92, .32, (.44, .20)), (6, .104, W0 * .80, .66, .34, (.40, .14))] if star else
                  [(8, .158, W0, 1.50, .30, (.52, .34)), (8, .164, W0 * 1.06, 1.24, .30, (.66, .30)), (8, .148, W0 * 1.02, .96, .32, (.70, .26)), (6, .116, W0 * .86, .70, .34, (.66, .22))])
        if lod == 1:
            whorls = [(n, L, W * 1.08, e, a, c) for n, L, W, e, a, c in whorls[:3]]
        zc = stem
        for wi, (n, L, W, el, ao0, curl) in enumerate(whorls):
            for i in range(n):
                az = (i + (wi % 2) * .5) * TAU / n + rng.normal(0, .05) + wi * .13
                lotus_petal(mb, uvc, L * rng.uniform(.93, 1.06), W * rng.uniform(.93, 1.07), az, el + rng.normal(0, .08), zc + .004 * wi, .021 - .002 * wi, curl, .42 if not star else .30, rng, nu, nv,
                            .95 if star else .12, .46 + .02 * wi, .42, 1.0)
        # receptacle
        g, y = swatch_uv("pod_green"), swatch_uv("stamen_gold")
        r1 = .026 if not star else .014
        s8 = [14, 7][lod]
        th = np.linspace(0, TAU, s8 + 1)
        prof = [(.010, -.006), (.017, .012), (r1, .034), (r1 * .97, .038)]
        V = np.array([[r * math.cos(a), r * math.sin(a), zc + z] for r, z in prof for a in th])
        N = unit(np.array([[math.cos(a), math.sin(a), -.3 if k < 2 else (.2 if k == 2 else 1.5)] for k in range(4) for a in th]))
        tri = 1 - np.abs(np.linspace(-1, 1, s8 + 1))
        uv = np.array([[g[0] + (g[2] - g[0]) * tr, g[1] + (g[3] - g[1]) * k / 4] for k in range(4) for tr in tri])
        mb.add(V, N, uv, (.75, .42, .4), grid_faces(s8, 3), "foliage")
        top = np.vstack([V[-(s8 + 1):], [[0, 0, zc + .040]]])
        a = np.arange(s8)
        mb.add(top, UP, np.vstack([uv[-(s8 + 1):], [[(g[0] + g[2]) / 2, g[3]]]]), (.95, .42, .4), np.stack([a, a + 1, np.full(s8, s8 + 1)], -1), "foliage")
        if lod == 0 and not star:                              # carpels: little domes on the flat top of the pod
            for r, n in ((.0, 1), (.0115, 6), (.0195, 10)):
                for i in range(n):
                    a = i * TAU / n + r * 50
                    ball(mb, np.array([r * math.cos(a), r * math.sin(a), zc + .039]), .0030, y, 5, 3, 1.1, UP, (.9, .42, .4))
        # golden stamens
        ns = [(110, 3), (26, 1)][lod]
        for i in range(ns[0]):
            az = i * 2.39996
            q = (i % 5) / 4
            el = .30 + .62 * q + rng.normal(0, .07)
            L = (.044 + .010 * q) * rng.uniform(.88, 1.1)
            wd = .00135 if lod == 0 else .0036
            hd = np.array([math.cos(az), math.sin(az), 0]); sd = np.array([-math.sin(az), math.cos(az), 0])
            t = np.array([0, .55, 1.0]); e = el - .55 * t
            d = np.sin(e)[:, None] * hd + np.cos(e)[:, None] * UP
            c = hd * r1 * .82 + UP * (zc + .010) + d * (t * L)[:, None]
            wv = np.array([.6, .8, 1.9])[:, None] * wd
            V = np.stack([c - sd * wv, c + sd * wv], 1).reshape(-1, 3)
            uv = np.array([[y[0], y[1]], [y[2], y[1]], [y[0], (y[1] + y[3]) / 2], [y[2], (y[1] + y[3]) / 2], [y[0], y[3]], [y[2], y[3]]])
            mb.add(V, unit(-hd * .4 + UP), uv, np.stack([np.repeat([.55, .85, 1.0], 2), np.full(6, .44), np.full(6, .45)], -1), grid_faces(1, 2), "foliage")
        # stem
        k = [8, 3][lod]
        z = np.linspace(-.35, zc, k)
        g = np.clip((zc - z) / zc, 0, 2)
        pts = np.column_stack([.030 * g ** 1.6, .012 * np.sin(g * 2.2), z])
        tube(mb, pts, np.full(k, .0062), [7, 4][lod], "foliage", cell=swatch_uv("stem_green"), col=lambda q: np.stack([.6 + .35 * smooth(0, .2, q[:, 2]), np.clip(q[:, 2] / zc, 0, 1) * .42, np.full(len(q), .4)], -1))
        out[f"{name}_LOD{lod}"] = mb
    return out


def lotus_bud():
    out = {}
    uvc = cell_uv("lotus_petal_pink")
    zc = .36
    for lod in range(2):
        rng = np.random.default_rng(45)
        mb = Mesh()
        nu, nv = [(6, 9), (3, 4)][lod]
        tt = np.linspace(0, 1, 60)
        for wi, (n, L, W, el, r0) in enumerate([(4, .126, .044, .98, .010), (4, .130, .040, .90, .008), (3, .124, .036, .80, .005)] if lod == 0 else [(5, .128, .046, .95, .009)]):
            lo, hi = .5, 2.0                                     # bend until the tips just meet on the axis
            for _ in range(30):
                m = (lo + hi) / 2
                if r0 + L * np.sin(el - m * (1 - np.exp(-4.6 * tt))).mean() > .0025 + .001 * (3 - wi):
                    lo = m
                else:
                    hi = m
            for i in range(n):
                lotus_petal(mb, uvc, L, W, (i + wi * .5) * TAU / n + rng.normal(0, .04), el, zc, r0, (m, None), .58, rng, nu, nv, .8, .72, .45, 1.0)
        for i in range(4 if lod == 0 else 0):                    # sepals at the base
            lotus_petal(mb, swatch_uv("pod_green"), .036, .013, i * TAU / 4 + .4, 1.25, zc - .003, .008, (.75, .1), .4, rng, 3, 4, .5, .6, .45)
        k = [8, 3][lod]
        z = np.linspace(-.35, zc, k)
        g = np.clip((zc - z) / zc, 0, 2)
        pts = np.column_stack([-.034 * g ** 1.6, .012 * np.sin(g * 2.2), z])
        tube(mb, pts, np.full(k, .0058), [7, 4][lod], "foliage", cell=swatch_uv("stem_green"), col=lambda q: np.stack([.6 + .35 * smooth(0, .2, q[:, 2]), np.clip(q[:, 2] / zc, 0, 1) * .45, np.full(len(q), .4)], -1))
        out[f"lotus_bud_pink_LOD{lod}"] = mb
    return out


def lotus_pads(name, seed, spec):
    """spec: (x, y, radius, lift) - floating leaves; lift > 0 stands above the water on its stalk"""
    out = {}
    u0, v0, u1, v1 = cell_uv("lotus_pad")
    uc, vc, ur = (u0 + u1) / 2, (v0 + v1) / 2, (u1 - u0) / 2
    for lod in range(2):
        rng = np.random.default_rng(seed)
        mb = Mesh()
        sg, rings = [(30, [0, .10, .42, .78, 1.0]), (12, [0, .60, 1.0])][lod]
        for i, (x, y, r, lift) in enumerate(spec):
            rot = rng.uniform(0, TAU)
            th = np.linspace(0, TAU, sg + 1)
            V, N, U = [], [], []
            tilt = unit(np.array([rng.normal(0, .02 + .25 * lift), rng.normal(0, .02 + .25 * lift), 1]))
            a1, a2 = rng.uniform(0, 6, 2)
            z0 = .012 + .004 * (i % 4) + lift
            for q in rings:
                rad = q * r
                rim = smooth(.72, 1.0, q)
                h = rim * r * (.045 + .035 * np.sin(3 * th + a1) + .022 * np.sin(7 * th + a2)) - .02 * r * math.exp(-(q / .12) ** 2) + (.22 * lift) * q ** 2 * r / .3
                px, py = rad * np.cos(th), rad * np.sin(th)
                V.append(np.stack([x + px, y + py, z0 + h - (px * tilt[0] + py * tilt[1])], -1))
                U.append(np.stack([uc + ur * q * .985 * np.cos(th + rot), vc + ur * q * .985 * np.sin(th + rot)], -1))
                sl = .28 * rim
                N.append(unit(np.stack([-np.cos(th) * sl + tilt[0], -np.sin(th) * sl + tilt[1], np.ones(sg + 1)], -1)))
            V, N, U = (np.concatenate(z) for z in (V, N, U))
            F = grid_faces(sg, len(rings) - 1)
            # rings grow outward, so the grid is wound for the top face already except for its degenerate centre
            g = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
            F = F[np.linalg.norm(g, axis=1) > 1e-10]; g = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
            F[g[:, 2] < 0] = F[g[:, 2] < 0][:, [0, 2, 1]]
            c = np.stack([np.full(len(V), .96), np.full(len(V), .02 + .5 * lift), np.full(len(V), rng.random())], -1)
            mb.add(V, N, U, c, F, "foliage")
            if lift > .05:
                tube(mb, np.array([[x, y, -.3], [x, y, z0 - .01]]), [.006, .006], 5 if lod == 0 else 3, "foliage", cell=swatch_uv("stem_green"), col=(.7, .02 + .3 * lift, .5))
        out[f"{name}_LOD{lod}"] = mb
    return out


def fallen_parijata():
    """a dawn carpet of fallen parijata stars, to lay under the tree on flat ground (extra, optional)"""
    out = {}
    for lod, (n, s) in enumerate([(420, .085), (110, .15)]):
        rng = np.random.default_rng(61)
        mb = Mesh()
        q = 3.1 * np.sqrt(rng.random(n)) ** 1.15; a = rng.uniform(0, TAU, n)
        p = np.column_stack([q * np.cos(a), q * np.sin(a), .012 + .006 * rng.random(n)])
        f = unit(UP + rng.normal(0, .14, (n, 3)))
        cards(mb, p + UP * .006, unit(np.cross(f, rng.normal(0, 1, (n, 3)))), f, s * rng.uniform(.85, 1.1, n), "parijata_flower", rng, normals=lambda z: np.tile(UP, (len(z), 1)), centred=True, seg=1, droop=0, tipwind=0)
        out[f"parijata_fallen_LOD{lod}"] = mb
    return out


BUILD = {
    "tree_mango_a": tree_mango_a, "tree_mango_b": tree_mango_b, "tree_ashoka_a": tree_ashoka_a, "tree_banyan_a": tree_banyan_a, "tree_kadamba_a": tree_kadamba_a,
    "tree_parijata_a": tree_parijata_a, "tree_palasha_a": tree_palasha_a, "tree_champak_a": tree_champak_a,
    "palm_coconut_a": lambda: palm("palm_coconut_a", 201, 11.0, (1.9, .35), 26), "palm_coconut_b": lambda: palm("palm_coconut_b", 202, 8.4, (-2.7, .5), 24),
    "plant_banana_a": banana,
    "shrub_jasmine": lambda: shrub("shrub_jasmine", 301, 1.15, .95, "jasmine", [(96, .58, 1), (22, .92, 1)]),
    "shrub_hibiscus": lambda: shrub("shrub_hibiscus", 302, 1.75, 1.15, "hibiscus", [(104, .74, 1), (24, 1.20, 1)], [("hibiscus_flower", 15, .155), ("hibiscus_flower", 8, .21)]),
    "shrub_tulsi": lambda: shrub("shrub_tulsi", 303, .82, .46, "tulsi", [(64, .42, 1), (14, .68, 1)]),
    "shrub_fern": lambda: shrub("shrub_fern", 304, .62, .68, "fern", [(40, .60, 2), (12, .72, 1)], floor=.45),
    "creeper_madhavi": creeper,
    "flowerbed_white": lambda: flowerbed("flowerbed_white", 401, "bed_white"), "flowerbed_red": lambda: flowerbed("flowerbed_red", 402, "bed_red"), "flowerbed_yellow": lambda: flowerbed("flowerbed_yellow", 403, "bed_yellow"),
    "grass_tuft": lambda: tuft("grass_tuft", 501, "grass", .42, .16, [(9, 2), (3, 1)]),
    "reeds": lambda: tuft("reeds", 502, "reeds", 1.9, .55, [(20, 3), (6, 1)], .8, .06),
    "lotus_pads_a": lambda: lotus_pads("lotus_pads_a", 601, [(-.55, .30, .34, 0), (.18, .48, .29, 0), (.72, .05, .33, 0), (.05, -.22, .30, 0), (-.72, -.42, .27, 0), (.52, -.66, .28, .16), (-.18, -.80, .24, 0), (-1.02, .10, .20, 0)]),
    "lotus_pads_b": lambda: lotus_pads("lotus_pads_b", 602, [(-.10, .10, .38, 0), (.66, .32, .28, .20), (-.70, .48, .27, 0), (.50, -.46, .32, 0), (-.52, -.58, .30, .10), (1.04, -.22, .20, 0)]),
    "lotus_flower_pink": lambda: lotus_flower("lotus_flower_pink", 701, "pink"), "lotus_flower_white": lambda: lotus_flower("lotus_flower_white", 702, "white", .34),
    "lotus_flower_blue": lambda: lotus_flower("lotus_flower_blue", 703, "blue", .22), "lotus_flower_red": lambda: lotus_flower("lotus_flower_red", 704, "red", .28),
    "lotus_bud_pink": lotus_bud,
    "parijata_fallen": fallen_parijata,
}


# ---------------------------------------------------------------------------------------------- Blender output
def to_object(name, mb, mats):
    v, n, uv, c, f, m = mb.arrays()
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(v)); me.vertices.foreach_set("co", v.astype(np.float32).ravel())
    me.loops.add(len(f) * 3); me.loops.foreach_set("vertex_index", f.astype(np.int32).ravel())
    me.polygons.add(len(f)); me.polygons.foreach_set("loop_start", np.arange(0, len(f) * 3, 3, dtype=np.int32))
    used = sorted(set(m.tolist()))
    for k in used:
        me.materials.append(mats[k])
    me.polygons.foreach_set("material_index", np.array([used.index(k) for k in m], np.int32))
    me.update(calc_edges=True)
    l = me.uv_layers.new(name="UVMap")
    l.data.foreach_set("uv", uv[f.ravel()].astype(np.float32).ravel())
    a = me.color_attributes.new("Color", "FLOAT_COLOR", "POINT")
    a.data.foreach_set("color", np.column_stack([np.clip(c, 0, 1), np.ones(len(c))]).astype(np.float32).ravel())
    me.color_attributes.active_color = a
    me.polygons.foreach_set("use_smooth", np.ones(len(f), bool))
    me.normals_split_custom_set_from_vertices(unit(n).astype(np.float32).tolist())
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return dict(tris=len(f), verts=len(v), min=v.min(0), max=v.max(0))


NOTES = {
    "tree_mango_a": "Mangifera indica, broad dome, hanging fruit in LOD0", "tree_mango_b": "lower, spreading, off-centre crown", "tree_ashoka_a": "Saraca asoca (Sita-ashoka), tall oval, orange-scarlet corymbs",
    "tree_banyan_a": "Ficus benghalensis, prop roots and hanging aerial roots", "tree_kadamba_a": "Neolamarckia cadamba, tiered limbs, golden globe flowers", "tree_parijata_a": "Nyctanthes arbor-tristis, celebrated tree, dense white blossom",
    "tree_palasha_a": "Butea monosperma, in flame-orange bloom, nearly leafless", "tree_champak_a": "Magnolia champaca, tall cone, golden flowers", "palm_coconut_a": "leans toward +X", "palm_coconut_b": "shorter, leans toward -X",
    "plant_banana_a": "fruit bunch hangs on the +Z side; also for gate decoration", "shrub_jasmine": "", "shrub_hibiscus": "", "shrub_tulsi": "Ocimum tenuiflorum, no pot, purple spikes", "shrub_fern": "",
    "creeper_madhavi": "Hiptage benghalensis curtain: back plane Z=0, falls toward +Z, hangs from Y=3", "flowerbed_white": "tagara (crape jasmine)", "flowerbed_red": "rangana (Ixora coccinea)", "flowerbed_yellow": "sevanti (chrysanthemum)",
    "grass_tuft": "", "reeds": "kasha grass (Saccharum spontaneum), silver plumes", "lotus_pads_a": "8 pads, one raised on its stalk", "lotus_pads_b": "6 pads, two raised", "lotus_flower_pink": "stem runs 0.35 m below the water line",
    "lotus_flower_white": "", "lotus_flower_blue": "nilotpala: slimmer, starry petals", "lotus_flower_red": "", "lotus_bud_pink": "", "parijata_fallen": "extra: carpet of fallen blossom, 3 m radius, lay on flat ground under the parijata",
}


def write_docs(info, size):
    fams = {}
    for k, v in info.items():
        n, l = k.rsplit("_LOD", 1)
        fams.setdefault(n, {})[int(l)] = v
    L = ["# Nature family", "",
         f"`assets_raw/nature.glb` ({size / 1e6:.1f} MB raw), written by `blender/nature.py`. Textures by `tools/textures/foliage.py`. This file is generated by the build; edit the script, not the table.", "",
         "```", "uv run --with numpy,scipy,pillow python tools/textures/foliage.py", "/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P blender/nature.py",
         "/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P blender/nature_preview.py -- --out DIR --shot name:NODE:distance:lookheight:azimuth", "```", "",
         "Everything is original and procedural: no photographs, scans, downloaded models or generated images.", "",
         "## Nodes", "", "Each node is suffixed `_LOD0`, `_LOD1` and, where listed, `_LOD2`. Height and radius are metres, from LOD0 (radius = largest horizontal extent from the origin).", "",
         "| node | height | radius | tris LOD0 | LOD1 | LOD2 | notes |", "|---|---|---|---|---|---|---|"]
    for n, d in fams.items():
        L.append(f"| `{n}` | {d[0]['height']} | {d[0]['radius']} | {d[0]['tris']} | {d[1]['tris']} | {d[2]['tris'] if 2 in d else '-'} | {NOTES.get(n, '')} |")
    L += ["", "Suggested switch distances at a 50 degree field of view: trees LOD0 to 28 m, LOD1 to 80 m, LOD2 beyond; shrubs, beds, creeper LOD0 to 14 m; lotus and tufts LOD0 to 8 m.", "",
          "## Materials and vertex colour", "",
          "* `foliage`: `foliage_color.webp` (sRGB, alpha cut-out) + `foliage_normal.webp`, double sided, alphaTest about 0.42, roughness about 0.7.",
          "* `bark`: `bark_color.webp` + `bark_normal.webp`, both RepeatWrapping, single sided, roughness about 0.95.",
          "* `COLOR_0`: R occlusion, G wind weight, B cluster phase (A is always 1). It is data, not a tint: multiply albedo by R only.", "",
          "## Binding in three.js (tested against three r187)", "",
          "* `texture.flipY = false` for all four maps. There are no tangents in the file, so use a negative Y: `normalScale.set(0.5, -0.5)` for foliage, `(1, -1)` for bark.",
          "* **Do not let DoubleSide flip the foliage normals.** Canopy normals are bent out of the crown; the default flip makes every back-facing card dark. In `onBeforeCompile`, expand `#include <normal_fragment_begin>` and replace",
          "  `float faceDirection = gl_FrontFacing ? 1.0 : - 1.0;` with `float faceDirection = 1.0;`. Front faces already look outward, so an unpatched material still works, only less lush.",
          "* Fade sky reflection on sprays whose normals point away from the eye, or the far side of a crown turns grey. After `#include <lights_physical_fragment>`:",
          "  `float k = .35 * smoothstep(0., .35, dot(normal, normalize(vViewPosition))); material.specularColor *= k; material.specularF90 *= k;`",
          "* Shadows need the same map and alphaTest in a custom depth material when the main material is patched for wind.",
          "* Optional: a little transmitted sun (a warm yellow-green term when looking toward the light) suits these trees.",
          "* Anisotropy 8 keeps lotus pads and beds crisp. The atlas may be halved to 2048; spray cards keep 7 px (at 4096) clear of their cell edge, which covers about mip 3 at 4096 and mip 2 at 2048; petals, pads and trunks fill their cells edge to edge.", "",
          "## Atlas cells", "", "`px` = [x, y, width, height] in the 4096 image, origin top-left. `uv_gltf` = [u0, v0, u1, v1], v down as in glTF.",
          "Sprays have their stem at the bottom centre, except `creeper` (stem at the top) and `coconut_frond` / `banana_leaf` (base at the left).", "", "```json", "{"]
    ct = cell_table()
    L += [f'  "{k}": {json.dumps(v)}' + ("," if i < len(ct) - 1 else "") for i, (k, v) in enumerate(ct.items())]
    L += ["}", "```", "", "`swatches` is a 4 x 4 grid of plain tints for stems, stamens and fruit, listed in `tools/textures/foliage_atlas.py`.", "",
          "## Artistic choices", "", "Plants are species native to or long established in India. The Bhagavata names flowering parks, orchards and lotus ponds in Dvaraka; the exact planting, sizes and flowering all at once are artistic interpretation. Blossoms are shown slightly larger than life.", ""]
    open(os.path.join(ROOT, "docs", "NATURE.md"), "w").write("\n".join(L))


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    only = argv[argv.index("--only") + 1].split(",") if "--only" in argv else list(BUILD)
    out = argv[argv.index("--out") + 1] if "--out" in argv else os.path.join(ROOT, "assets_raw", "nature.glb")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mats = []
    for k, rough in (("foliage", .72), ("bark", .92)):
        mt = bpy.data.materials.new(k)
        mt.use_backface_culling = k != "foliage"
        b = next((x for x in (mt.node_tree.nodes if mt.node_tree else []) if x.type == "BSDF_PRINCIPLED"), None)
        if b:
            b.inputs["Roughness"].default_value = rough
            b.inputs["Base Color"].default_value = (1, 1, 1, 1)   # so an app that reuses this material does not darken the map
        mats.append(mt)
    info = {}
    for k in only:
        for name, mb in BUILD[k]().items():
            i = to_object(name, mb, mats)
            info[name] = dict(tris=i["tris"], verts=i["verts"], height=round(float(i["max"][2]), 2), radius=round(float(np.abs(np.concatenate([i["min"][:2], i["max"][:2]])).max()), 2))
            print("BUILT", name, info[name], flush=True)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", export_yup=True, export_normals=True, export_texcoords=True, export_image_format="NONE", export_materials="EXPORT",
                              export_vertex_color="ACTIVE", export_all_vertex_colors=False, export_attributes=False, export_animations=False, export_apply=False)
    print("WROTE", out, round(os.path.getsize(out) / 1e6, 2), "MB")
    if not only or set(only) == set(BUILD):
        write_docs(info, os.path.getsize(out))
    if "--info" in argv:
        json.dump(dict(nodes=info, cells=cell_table()), open(argv[argv.index("--info") + 1], "w"))


if __name__ == "__main__":
    main()
