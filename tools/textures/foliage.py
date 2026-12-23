"""Original procedural foliage atlas for Dvaraka-dhama.

    uv run --with numpy,scipy,pillow python tools/textures/foliage.py [--only cell,cell] [--preview DIR] [--jobs N]

Everything is painted from mathematics: each leaf, petal, stem and stamen is a curved ribbon with its own
outline, veins, colour variation, surface normal and cast shadow. No photographs, scans or generated images.

Outputs (public/textures):
    foliage_color.webp   4096 RGBA cut-out, colour bled outside the alpha so mip levels do not fringe
    foliage_normal.webp  4096 tangent-space normals (+X right, +Y up in the image, OpenGL style)
    bark_color.webp / bark_normal.webp  1024, tileable

The cell table lives in foliage_atlas.py and is shared with blender/nature.py.
Coordinates inside a cell: x to the right in units of the cell HEIGHT, y up, origin bottom-left.
"""
import argparse
import math
import os
import sys
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from foliage_atlas import ATLAS, CELLS, SWATCHES  # noqa: E402

import numpy as np
from PIL import Image
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import affine_transform, distance_transform_edt, gaussian_filter
from scipy.spatial import cKDTree

SS = 2
F = np.float32
LIGHT = np.array([-0.30, 0.62, 0.72], F)
LIGHT /= np.linalg.norm(LIGHT)

def C(*v):
    return np.array(v, F) / 255.0

def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)

def lerp(a, b, t):
    return a + (b - a) * t

def fbm(n, beta, seed, stretch=(1, 1), lo=1):
    """tileable gaussian noise with a power-law spectrum, normalised to roughly -1..1"""
    g = np.random.default_rng(seed)
    fy = np.fft.fftfreq(n)[:, None] * n * stretch[1]
    fx = np.fft.rfftfreq(n)[None, :] * n * stretch[0]
    f = np.sqrt(fx * fx + fy * fy)
    amp = np.where(f < lo, 0, 1 / np.maximum(f, 1e-6) ** beta)
    ph = g.uniform(0, 2 * np.pi, amp.shape)
    z = np.fft.irfft2(amp * np.exp(1j * ph), s=(n, n))
    return (z / (z.std() * 2.2)).astype(F)

NOISE = None

def noise():
    global NOISE
    if NOISE is None:
        NOISE = (fbm(1024, 1.4, 5, lo=6), fbm(1024, 0.8, 6, lo=30))
    return NOISE

class Canvas:
    def __init__(self, w, h):
        self.W, self.H = int(w * SS), int(h * SS)
        self.asp = self.W / self.H
        self.rgb = np.zeros((self.H, self.W, 3), F)
        self.a = np.zeros((self.H, self.W), F)
        self.n = np.zeros((self.H, self.W, 3), F)
        self.n[..., 2] = 1

    def put(self, y0, x0, rgb, a, n, shadow=0.0, off=(0.0, -0.008), blur=0.008):
        """alpha-over a patch, first dropping a soft contact shadow on what is already painted"""
        h, w = a.shape
        H = self.H
        if shadow > 0:
            sg = max(blur * H, 1.0)
            pad = int(3 * sg + max(abs(off[0]), abs(off[1])) * H) + 1
            ya, yb = max(y0 - pad, 0), min(y0 + h + pad, H)
            xa, xb = max(x0 - pad, 0), min(x0 + w + pad, self.W)
            m = np.zeros((yb - ya, xb - xa), F)
            dy, dx = int(off[1] * H), int(off[0] * H)
            sy, sx = y0 - ya + dy, x0 - xa + dx
            ty0, tx0 = max(sy, 0), max(sx, 0)
            ty1, tx1 = min(sy + h, m.shape[0]), min(sx + w, m.shape[1])
            if ty1 > ty0 and tx1 > tx0:
                m[ty0:ty1, tx0:tx1] = a[ty0 - sy:ty1 - sy, tx0 - sx:tx1 - sx]
                m = gaussian_filter(m, sg)
                f = 1 - shadow * m
                # shadows in foliage are green-tinted, never black
                self.rgb[ya:yb, xa:xb] *= np.stack([f, f ** 0.88, f ** 1.05], -1)
        R = self.rgb[y0:y0 + h, x0:x0 + w]
        A = self.a[y0:y0 + h, x0:x0 + w]
        N = self.n[y0:y0 + h, x0:x0 + w]
        ao = a + A * (1 - a)
        k = np.where(ao > 1e-5, a / np.maximum(ao, 1e-5), 0)[..., None]
        R += (rgb - R) * k
        N += (n - N) * k
        A[...] = ao

def path(x, y, ang, L, bend=0.0, n=40, wob=0.0, rng=None):
    t = np.linspace(0, 1, n)
    th = ang + bend * t ** 1.25
    if wob and rng is not None:
        th = th + wob * np.sin(t * rng.uniform(4, 9) + rng.uniform(0, 6)) * t
    d = np.stack([np.cos(th), np.sin(th)], -1) * (L / (n - 1))
    p = np.cumsum(np.vstack([[0, 0], d[:-1]]), 0)
    return p + [x, y]

def ribbon(cv, pts, hl, hr, shader, shadow=0.45, off=(0.0, -0.007), blur=0.007, soft=1.0):
    """Rasterise a curved ribbon. hl/hr(t): half widths (cell units) left/right of travel.
    shader(t, s, v, gx, gy) -> rgb, slope_t, slope_s, alpha_mul (s = -1..1 across, + = left)"""
    H = cv.H
    n = 160
    ti = np.linspace(0, 1, len(pts))
    tt = np.linspace(0, 1, n)
    P = np.stack([np.interp(tt, ti, pts[:, 0]), np.interp(tt, ti, pts[:, 1])], -1) * H
    T = np.gradient(P, axis=0)
    step = np.linalg.norm(T, axis=1, keepdims=True)
    L = float(step.sum())
    T = T / np.maximum(step, 1e-6)
    wl, wr = np.maximum(hl(tt) * H, 0), np.maximum(hr(tt) * H, 0)
    m = float(max(wl.max(), wr.max())) + 3
    x0 = int(max(P[:, 0].min() - m, 0)); x1 = int(min(P[:, 0].max() + m + 1, cv.W))
    y0 = int(max(P[:, 1].min() - m, 0)); y1 = int(min(P[:, 1].max() + m + 1, H))
    if x1 - x0 < 2 or y1 - y0 < 2:
        return None
    gy, gx = np.mgrid[y0:y1, x0:x1]
    Q = np.stack([gx.ravel() + 0.5, gy.ravel() + 0.5], -1).astype(np.float64)
    d, i = cKDTree(P).query(Q, distance_upper_bound=m)
    ok = np.isfinite(d)
    if not ok.any():
        return None
    i = i[ok]; q = Q[ok] - P[i]
    dt = (q * T[i]).sum(1)
    v = q[:, 0] * -T[i, 1] + q[:, 1] * T[i, 0]
    t = tt[i] + dt / max(L, 1e-6)
    hw = np.where(v > 0, np.interp(t, tt, wl), np.interp(t, tt, wr))
    a = np.clip((hw - np.abs(v)) / soft + 0.5, 0, 1) * np.clip((t * L + 0.5), 0, 1) * np.clip((1 - t) * L + 0.5, 0, 1)
    keep = a > 0
    if not keep.any():
        return None
    t, v, hw, a, i = (z[keep].astype(F) if z.dtype.kind == "f" else z[keep] for z in (t, v, hw, a, i))
    t = np.clip(t, 0, 1)
    s = np.clip(v / np.maximum(hw, 0.7), -1, 1)
    idx = np.flatnonzero(ok)[keep]
    px, py = Q[idx, 0], Q[idx, 1]
    rgb, st, ss, am = shader(t, s, v, px, py, L)
    a = a * am
    Tx, Ty = T[i, 0].astype(F), T[i, 1].astype(F)
    nx = -(st * Tx + ss * -Ty)
    ny = -(st * Ty + ss * Tx)
    nz = np.ones_like(nx)
    il = 1 / np.sqrt(nx * nx + ny * ny + 1)
    N = np.stack([nx * il, ny * il, nz * il], -1)
    shape = (y1 - y0, x1 - x0)
    ar = np.zeros(shape[0] * shape[1], F); ar[idx] = a
    cr = np.zeros((shape[0] * shape[1], 3), F); cr[idx] = rgb
    nr = np.zeros((shape[0] * shape[1], 3), F); nr[:, 2] = 1; nr[idx] = N
    cv.put(y0, x0, cr.reshape(*shape, 3), ar.reshape(shape), nr.reshape(*shape, 3), shadow, off, blur)

def lambert(st, ss, ang):
    """soft baked key light for a surface with ribbon-space slopes, ribbon heading ang"""
    Tx, Ty = math.cos(ang), math.sin(ang)
    nx = -(st * Tx - ss * Ty); ny = -(st * Ty + ss * Tx)
    il = 1 / np.sqrt(nx * nx + ny * ny + 1)
    return np.clip((nx * LIGHT[0] + ny * LIGHT[1] + LIGHT[2]) * il, 0, 1)

# ------------------------------------------------------------------ outlines (t -> half width 0..1)
def outline(*pts):
    x, y = zip(*pts)
    return PchipInterpolator(x, y)

SH = {
    "mango": outline((0, .06), (.06, .28), (.2, .78), (.42, 1), (.65, .88), (.85, .45), (.95, .16), (1, 0)),
    "lance": outline((0, .05), (.08, .45), (.28, .95), (.45, 1), (.7, .75), (.88, .33), (.96, .11), (1, 0)),
    "ovate": outline((0, .10), (.05, .52), (.2, .95), (.33, 1), (.55, .84), (.78, .44), (.9, .17), (.97, .05), (1, 0)),
    "ellip": outline((0, .08), (.06, .48), (.22, .9), (.45, 1), (.7, .87), (.87, .52), (.95, .22), (1, 0)),
    "banyan": outline((0, .14), (.05, .6), (.2, .95), (.42, 1), (.68, .9), (.86, .6), (.94, .3), (1, 0)),
    "round": outline((0, .12), (.06, .5), (.25, .9), (.5, 1), (.75, .88), (.92, .52), (.98, .22), (1, 0)),
    "obov": outline((0, .06), (.12, .3), (.35, .72), (.65, 1), (.85, .85), (.95, .5), (1, 0)),
    "petal": outline((0, .16), (.15, .42), (.4, .85), (.62, 1), (.82, .85), (.94, .5), (1, 0)),
    "narrow": outline((0, .3), (.2, .75), (.5, 1), (.75, .8), (.92, .4), (1, 0)),
    "blade": outline((0, .8), (.2, 1), (.6, .75), (.9, .28), (1, 0)),
    "stem": outline((0, 1), (.5, .78), (1, .5)),
    "even": outline((0, 1), (.5, 1), (1, .9)),
    "club": outline((0, .3), (.3, .4), (.7, .8), (.9, 1), (1, .6)),
}

def fit(cv, x, y, ang, L, bend, pad=0.012):
    for _ in range(14):
        p = path(x, y, ang, L, bend, 12)
        if (p[:, 0] > pad).all() and (p[:, 0] < cv.asp - pad).all() and (p[1:, 1] > pad * .5).all() and (p[:, 1] < 1 - pad).all():
            return L
        L *= 0.92
    return 0.0

def leaf(cv, rng, x, y, ang, L, W, pal, shape="ellip", bend=0.0, fold=0.35, roll=0.0, tone=1.0, nv=9, slant=1.1,
         vein=0.5, gloss=0.25, wav=0.02, serr=0.0, nserr=20, back=0.0, young=0.0, midw=0.035, shadow=0.42,
         edge=0.3, hue=0.06, parallel=False):
    """a broad leaf: outline + fold about the midrib + pinnate veins with quilting + mottling"""
    L = fit(cv, x, y, ang, L, bend)
    if L <= 0.01:
        return
    f = SH[shape]
    cl, cr = max(math.cos(roll + fold), 0.12), max(math.cos(roll - fold), 0.12)
    ph = rng.uniform(0, 6.28, 4)
    fr = rng.uniform(2.0, 3.6)

    def mk(c, p):
        def g(t):
            w = f(np.clip(t, 0, 1)) * W * c
            w = w * (1 + wav * np.sin(t * fr * 6.28 + p) + wav * .5 * np.sin(t * fr * 15 + p * 2))
            if serr:
                w = w * (1 - serr * ((t * nserr) % 1.0))
            return w
        return g
    g0, g1 = noise()
    ox, oy = rng.integers(0, 1024, 2)
    dh = rng.normal(0, hue, 3) * np.array([1.0, .35, .5]) + rng.normal(0, hue * .8)
    mid = np.clip(pal["mid"] * (1 + dh), 0, 1).astype(F)
    dark = np.clip(pal["dark"] * (1 + dh), 0, 1).astype(F)
    light = np.clip(pal["light"] * (1 + dh), 0, 1).astype(F)
    vc = pal["vein"]
    if young > 0:
        mid = lerp(mid, pal["young"], young); light = lerp(light, pal["young"] * 1.18, young); dark = lerp(dark, pal["young"] * .55, young)
    nvv = nv * rng.uniform(.9, 1.1)
    # underside / foreshortened side look
    sl, sr = math.tan(np.clip(roll + fold, -1.25, 1.25)), math.tan(np.clip(roll - fold, -1.25, 1.25))
    curl = rng.uniform(.1, .5)

    def shader(t, s, v, px, py, Lp):
        ix, iy = (px.astype(int) + ox) % 1024, (py.astype(int) + oy) % 1024
        m1 = g0[iy, ix]; m2 = g1[iy, ix]
        as_ = np.abs(s)
        if parallel:
            q = np.sin(s * nvv * 3.0)
            vl = smooth(.72, 1, q) * .7
            quilt = q * .3
            dq = np.cos(s * nvv * 3.0) * .25
            stq = 0
        else:
            phv = t * nvv - slant * (as_ ** 1.25) * nvv * W / max(L, 1e-4) + np.where(s > 0, .0, .42)
            fr_ = phv - np.floor(phv)
            dd = np.minimum(fr_, 1 - fr_)            # 0 on a vein, .5 between
            pxv = nvv / Lp                            # phase per pixel
            w_ = max(.055, .9 * pxv)
            vl = (1 - smooth(w_ * .5, w_ * 1.5, dd)) * (1 - .55 * as_) * smooth(0, .06, t)
            quilt = np.sin(np.pi * fr_)
            stq = np.cos(np.pi * fr_) * .34 * vein
            dq = 0
        mw = np.maximum(midw * W * cv.H * (1.25 - t), .8 * SS * .6)
        mr = 1 - smooth(mw * .6, mw * 1.5, np.abs(v))
        sideslope = np.where(s > 0, -sl, sr) * -1.0
        # + slope on s>0 when that half rises away from the midrib
        ss = np.where(s > 0, sl, -sr) * -.55 + dq - s * .35 * curl
        st = stq + (t - .45) * .9 * curl
        lam = lambert(st, ss, ang + bend * .5)
        k = np.clip(.45 + .13 * m1 + .05 * m2 + .24 * (t - .4) + .10 * quilt * vein, 0, 1)[:, None]
        c = lerp(mid, light, k)
        c = lerp(c, dark, np.clip(.34 - .20 * m1 - .22 * quilt * vein - .38 * t, 0, .75)[:, None])
        c = c * (.74 + .42 * lam)[:, None]
        c = lerp(c, vc * (.8 + .3 * lam)[:, None], (vl * vein * .62)[:, None])
        c = lerp(c, vc * (.85 + .3 * lam)[:, None], (mr * .85)[:, None])
        if gloss:
            hs = np.exp(-(((s if roll >= 0 else -s) - .42) / .26) ** 2) * smooth(.04, .3, t) * smooth(1, .7, t)
            hs = hs * (.65 + .35 * quilt) * np.clip(.8 + .25 * m1, 0, 1.3)
            c = c + (np.array([.80, .92, .86], F) - c) * (gloss * .42 * hs)[:, None]
        if back > 0:  # transmitted sun: warm yellow-green with dark veins
            tr = pal["trans"] * (1.0 + .12 * m1 - .30 * vl - .35 * mr)[:, None]
            c = lerp(c, tr, back)
        if edge:
            e = smooth(.86, 1.0, as_)
            c = lerp(c, light * 1.12, (e * edge)[:, None])
        tipb = smooth(.94, 1, t) * .5
        c = lerp(c, C(120, 88, 44), (tipb * edge)[:, None])
        return np.clip(c * tone, 0, 1), st, ss, 1.0
    ribbon(cv, path(x, y, ang, L, bend, 40, .05, rng), mk(cl, ph[0]), mk(cr, ph[1]), shader, shadow)

def twig(cv, pts, w0, w1=None, col=C(96, 78, 52), col2=None, shadow=.35, rough=.12):
    w1 = w0 * .5 if w1 is None else w1
    g0, g1 = noise()
    a0 = math.atan2(*(pts[-1] - pts[0])[::-1])

    def h(t):
        return w0 + (w1 - w0) * np.clip(t, 0, 1)

    def shader(t, s, v, px, py, L):
        ss = -s / np.sqrt(np.maximum(1 - s * s * .9, .1)) * .9
        lam = lambert(0 * s, ss, a0)
        c = col if col2 is None else lerp(col, col2, t[:, None])
        m = g1[py.astype(int) % 1024, px.astype(int) % 1024]
        return np.clip(c * (.55 + .6 * lam + rough * m)[:, None], 0, 1), 0 * s, ss, 1.0
    ribbon(cv, pts, h, h, shader, shadow)

def petal(cv, rng, x, y, ang, L, W, c0, c1, shape="petal", bend=0.0, roll=0.0, tone=1.0, streak=.12, cup=.5,
          mid=.0, midc=None, k=1.4, shadow=.3, edgec=None, notch=0.0, wav=.03, squash=1.0, shoff=(0, -.004), shblur=.004):
    f = SH[shape]
    c = max(math.cos(roll), .15) * squash
    ph = rng.uniform(0, 6.28, 2)
    g0, g1 = noise()
    ox, oy = rng.integers(0, 1024, 2)
    jit = 1 + rng.normal(0, .025)

    def mk(p):
        return lambda t: f(np.clip(t, 0, 1)) * W * c * (1 + wav * np.sin(t * 11 + p))

    def shader(t, s, v, px, py, Lp):
        m1 = g0[(py.astype(int) + oy) % 1024, (px.astype(int) + ox) % 1024]
        st = (t - .5) * cup
        ss = s * cup * 1.1 + math.sin(roll) * .6
        lam = lambert(st, ss, ang + bend * .5)
        col = lerp(c0, c1, np.clip(t ** k + .10 * m1, 0, 1)[:, None])
        sv = np.sin(s * 9 + 2 * np.sin(t * 3)) * .5 + np.sin(s * 21) * .5
        col = col * (1 - streak * smooth(.2, 1, sv) * smooth(1, .4, t))[:, None]
        if midc is not None:
            col = lerp(col, midc, (mid * (1 - smooth(.05, .30, np.abs(s))) * smooth(1, .25, t))[:, None])
        if edgec is not None:
            col = lerp(col, edgec, (smooth(.55, 1, np.abs(s)) * .6 + smooth(.7, 1, t) * .4)[:, None])
        col = col * (.80 + .27 * lam)[:, None]
        am = 1.0
        if notch:
            am = 1 - smooth(1 - notch, 1 - notch + .02, t) * (1 - smooth(.0, .55, np.abs(s)))
        return np.clip(col * tone * jit, 0, 1), st, ss, am
    ribbon(cv, path(x, y, ang, L, bend, 24), mk(ph[0]), mk(ph[1]), shader, shadow, shoff, shblur)

def disc(cv, rng, x, y, r, col, tone=1.0, rough=.1, shadow=.35, sq=1.0, rot=0.0, spec=.15):
    """shaded sphere / ellipsoid"""
    H = cv.H
    R = r * H
    x0, x1 = int(max(x * H - R - 2, 0)), int(min(x * H + R + 3, cv.W))
    y0, y1 = int(max(y * H - R - 2, 0)), int(min(y * H + R + 3, H))
    if x1 - x0 < 2 or y1 - y0 < 2:
        return
    gy, gx = np.mgrid[y0:y1, x0:x1].astype(F)
    dx, dy = (gx + .5 - x * H) / R, (gy + .5 - y * H) / R
    c, s = math.cos(rot), math.sin(rot)
    u, v = dx * c + dy * s, (-dx * s + dy * c) / sq
    d = np.sqrt(u * u + v * v)
    a = np.clip((1 - d) * R * min(sq, 1) + .5, 0, 1)
    z = np.sqrt(np.clip(1 - d * d, .02, 1))
    vv = v * sq
    N = np.stack([u * c - vv * s, u * s + vv * c, z], -1)
    N /= np.linalg.norm(N, axis=-1, keepdims=True)
    lam = np.clip((N * LIGHT).sum(-1), 0, 1)
    m = noise()[1][y0:y1, x0:x1] if y1 <= 1024 and x1 <= 1024 else noise()[1][np.ix_(np.arange(y0, y1) % 1024, np.arange(x0, x1) % 1024)]
    rgb = col * (.42 + .72 * lam + rough * m)[..., None] * tone + (spec * lam ** 14)[..., None]
    cv.put(y0, x0, np.clip(rgb, 0, 1).astype(F), a.astype(F), N.astype(F), shadow, (0, -.004), .005)

# ------------------------------------------------------------------ palettes
def pal(dark, mid, light, vein, trans=(150, 176, 52), young=(168, 178, 74)):
    return dict(dark=C(*dark), mid=C(*mid), light=C(*light), vein=C(*vein), trans=C(*trans), young=C(*young))

P_MANGO = pal((26, 50, 20), (56, 92, 34), (104, 138, 54), (164, 178, 96), (152, 172, 48), (190, 108, 60))
P_ASHOKA = pal((28, 58, 22), (64, 104, 38), (116, 152, 60), (176, 190, 104), (160, 184, 58), (184, 186, 92))
P_BANYAN = pal((30, 56, 26), (66, 100, 44), (112, 144, 66), (190, 202, 130), (158, 178, 60), (164, 170, 76))
P_KADAMBA = pal((32, 64, 22), (74, 116, 38), (128, 164, 60), (184, 200, 108), (166, 190, 56), (176, 190, 84))
P_PARIJATA = pal((30, 58, 30), (68, 106, 50), (116, 148, 76), (170, 186, 118), (156, 180, 72), (150, 176, 84))
P_PALASHA = pal((38, 58, 26), (84, 106, 46), (130, 146, 70), (184, 190, 112), (164, 176, 62), (170, 160, 84))
P_CHAMPAK = pal((34, 68, 22), (82, 126, 40), (142, 178, 66), (196, 210, 116), (178, 200, 60), (180, 200, 86))
P_CREEPER = pal((28, 58, 24), (62, 104, 40), (112, 148, 60), (166, 186, 100), (152, 180, 60), (184, 140, 92))
P_JASMINE = pal((26, 56, 24), (56, 100, 40), (102, 144, 64), (156, 182, 100), (144, 178, 60), (140, 172, 74))
P_HIBISCUS = pal((22, 52, 20), (52, 96, 34), (100, 142, 54), (150, 176, 88), (140, 176, 50), (132, 164, 60))
P_TULSI = pal((36, 62, 30), (76, 118, 50), (124, 160, 78), (170, 180, 120), (160, 178, 80), (130, 104, 104))
P_FERN = pal((30, 62, 20), (74, 120, 36), (130, 170, 58), (170, 190, 90), (166, 194, 52), (170, 190, 80))

# ------------------------------------------------------------------ flowers
def tiltdir(th, tilt, axis):
    """project a petal at angle th in a flower tilted by `tilt` about direction `axis`"""
    c, s = math.cos(th - axis), math.sin(th - axis)
    s2 = s * math.cos(tilt)
    L = math.hypot(c, s2)
    wd = math.hypot(s, c * math.cos(tilt))
    return axis + math.atan2(s2, c), L, wd

def fl_parijata(cv, rng, x, y, r, tone=1.0, n=None):
    """white pinwheel with an orange-red eye and tube"""
    n = n or int(rng.choice([6, 6, 7, 5]))
    rot, ax, ti = rng.uniform(0, 6.28), rng.uniform(0, 6.28), rng.uniform(0, .85)
    ex, ey = x + math.cos(ax + 1.57) * r * .1 * math.sin(ti), y + math.sin(ax + 1.57) * r * .1 * math.sin(ti)
    hand = .8
    if ti > .55:  # orange tube visible behind
        twig(cv, path(x, y, ax - 1.57, r * .75, .2), r * .075, r * .06, C(238, 122, 40), shadow=.2, rough=.03)
    for i in range(n):
        th, l, w = tiltdir(rot + i * 6.283 / n + rng.normal(0, .05), ti, ax)
        petal(cv, rng, ex, ey, th - hand * .35, r * l * rng.uniform(.92, 1.06), r * .265 * w, C(250, 240, 214), C(252, 251, 246),
              "obov", bend=hand, streak=.06, cup=.45, k=.6, tone=tone, shadow=.26, notch=.07 if rng.random() < .6 else 0, wav=.05)
    disc(cv, rng, ex, ey, r * .19, C(244, 132, 40), tone, .05, .12, max(math.cos(ti), .5), ax, .0)
    disc(cv, rng, ex, ey, r * .085, C(206, 74, 24), tone, .05, .15, max(math.cos(ti), .5), ax, .0)

def fl_star(cv, rng, x, y, r, c0, c1, n=5, w=.3, shape="narrow", tone=1.0, eye=None, tilt=None, bend=.0, tubec=None, edgec=None, streak=.08):
    rot, ax = rng.uniform(0, 6.28), rng.uniform(0, 6.28)
    ti = rng.uniform(0, .9) if tilt is None else tilt
    if tubec is not None and ti > .4:
        twig(cv, path(x, y, ax - 1.57, r * .7, .3), r * .07, r * .05, tubec, shadow=.2, rough=.02)
    for i in range(n):
        th, l, ww = tiltdir(rot + i * 6.283 / n + rng.normal(0, .06), ti, ax)
        petal(cv, rng, x, y, th, r * l * rng.uniform(.93, 1.05), r * w * ww, c0, c1, shape, bend=bend + rng.normal(0, .08), streak=streak,
              cup=.4, k=.7, tone=tone, shadow=.26, edgec=edgec)
    if eye is not None:
        disc(cv, rng, x, y, r * .13, eye, tone, .05, .15, max(math.cos(ti), .5), ax, 0)

def fl_kadamba(cv, rng, x, y, r, tone=1.0):
    """the golden ball: hundreds of tubular florets with a halo of pale styles"""
    g = rng.integers(0, 1000)
    n = int(150 + 9000 * r)
    for i in range(int(n * .55)):  # halo of styles
        th = rng.uniform(0, 6.283)
        l = r * rng.uniform(1.10, 1.26)
        twig(cv, path(x + math.cos(th) * r * .8, y + math.sin(th) * r * .8, th + rng.normal(0, .06), l - r * .8, 0, 4),
             max(r * .014, .0008), max(r * .02, .0010), C(244, 214, 120), C(252, 244, 206), 0.0, .02)
    disc(cv, rng, x, y, r * .97, C(224, 128, 16), tone, .06, .4, 1, 0, 0)
    gold = math.pi * (3 - math.sqrt(5))
    m = int(260 * min(1.0, r / .1 + .35))
    pts = []
    for i in range(m):
        z = 1 - (i + .5) / m
        q = math.sqrt(1 - z * z)
        pts.append((q * math.cos(i * gold + g), q * math.sin(i * gold + g), z))
    for a, b, z in sorted(pts, key=lambda p: p[2]):
        l = a * LIGHT[0] + b * LIGHT[1] + z * LIGHT[2]
        tn = tone * (.62 + .50 * max(l, 0))
        sz = r * 1.9 / math.sqrt(m)
        disc(cv, rng, x + a * r * .97, y + b * r * .97, sz * .62, C(250, 172, 26), tn, .04, .22, max(z, .45), math.atan2(b, a) + 1.57, .05)
        disc(cv, rng, x + a * r * 1.02, y + b * r * 1.02, sz * .27, C(255, 232, 150), tn * 1.05, .02, .0, 1, 0, .0)

def fl_champak(cv, rng, x, y, r, ang=None, tone=1.0, openness=None):
    """champak: 12-15 slender golden-orange tepals in loose whorls"""
    ang = rng.uniform(.4, 2.7) if ang is None else ang
    op = rng.uniform(.5, 1.1) if openness is None else openness
    for layer, (n, l, sp, tn) in enumerate([(6, 1.0, 1.25, .84), (5, .92, .8, .94), (4, .78, .42, 1.04)]):
        offs = np.linspace(-1, 1, n) * sp * op + rng.normal(0, .08, n)
        for o in sorted(offs, key=lambda q: -abs(q)):
            petal(cv, rng, x, y, ang + o, r * l * rng.uniform(.9, 1.08), r * .125, C(236, 140, 30), C(250, 190, 62), "narrow",
                  bend=o * .35 + rng.normal(0, .1), roll=rng.uniform(-.5, .5), tone=tone * tn, cup=.7, streak=.12, k=.8, shadow=.34)
    twig(cv, path(x, y, ang + 3.14, r * .28, .1, 6), r * .05, r * .045, C(120, 140, 60), shadow=.2)

def fl_palasha(cv, rng, x, y, r, ang, tone=1.0):
    """flame of the forest: dark velvet calyx, broad standard, curved parrot-beak keel"""
    sgn = 1 if rng.random() < .5 else -1
    o0, o1, o2 = C(214, 58, 18), C(244, 102, 28), C(252, 150, 60)
    petal(cv, rng, x, y, ang + sgn * .55, r * .9, r * .24, o0, o2, "obov", bend=sgn * 1.0, tone=tone * .95, cup=.6, k=.7, shadow=.35)
    petal(cv, rng, x, y, ang + sgn * .15, r * .85, r * .15, o0, o1, "narrow", bend=-sgn * .5, tone=tone * .9, cup=.6, shadow=.3)
    petal(cv, rng, x, y, ang - sgn * .05, r * 1.12, r * .19, o1, C(238, 88, 22), "narrow", bend=-sgn * 1.45, tone=tone, cup=.9, k=.9, shadow=.4, edgec=o2)
    petal(cv, rng, x, y, ang - sgn * .35, r * .7, r * .13, o0, o1, "narrow", bend=-sgn * 1.0, tone=tone * .92, cup=.7, shadow=.3)
    disc(cv, rng, x + math.cos(ang) * r * .03, y + math.sin(ang) * r * .03, r * .12, C(64, 44, 28), tone, .15, .3, .8, ang, 0.03)

def fl_hibiscus(cv, rng, x, y, r, tone=1.0, tilt=None):
    rot, ax = rng.uniform(0, 6.28), rng.uniform(0, 6.28)
    ti = rng.uniform(.1, .7) if tilt is None else tilt
    for i in range(5):
        th, l, w = tiltdir(rot + i * 6.283 / 5 + rng.normal(0, .06), ti, ax)
        petal(cv, rng, x, y, th - .15, r * l * rng.uniform(.95, 1.05), r * .52 * w, C(120, 8, 20), C(214, 26, 30), "obov", bend=.35,
              streak=.22, cup=.55, k=.55, tone=tone, shadow=.42, wav=.06, edgec=C(232, 60, 48))
    a = ax + 1.57 + rng.normal(0, .3)
    p = path(x, y, a, r * .85, rng.uniform(-.5, .5), 20)
    twig(cv, p, r * .045, r * .025, C(196, 40, 44), C(236, 120, 96), .4, .03)
    for i in range(26):
        q = p[int(rng.uniform(9, 19.9))]
        aa = rng.uniform(0, 6.28)
        disc(cv, rng, q[0] + math.cos(aa) * r * .075, q[1] + math.sin(aa) * r * .075, r * .026, C(250, 206, 84), tone, .03, .2, 1, 0, .1)
    for i in range(5):
        disc(cv, rng, p[-1][0] + (i - 2) * r * .035, p[-1][1] + r * .05, r * .024, C(206, 30, 40), tone, .03, .1)

def fl_ashoka(cv, rng, x, y, r, tone=1.0, n=46):
    """dense rounded corymb of four-lobed tubular flowers, yellow-orange ageing to scarlet, long stamens"""
    cols = [(C(236, 120, 28), C(252, 178, 66)), (C(224, 84, 26), C(246, 132, 44)), (C(196, 44, 26), C(234, 84, 42))]
    P = []
    for i in range(n):
        q = math.sqrt((i + .5) / n)
        P.append((q, i * 2.39996 + rng.normal(0, .15)))
    for q, th in sorted(P, key=lambda p: -p[0]):
        fx, fy = x + math.cos(th) * r * q * .78, y + math.sin(th) * r * q * .74
        tn = tone * (.60 + .42 * (1 - q) + .20 * math.sin(th) * q)
        c0, c1 = cols[int(np.clip(rng.normal(1 - .6 * math.sin(th) * q, .7), 0, 2.4))]
        rr = r * .20
        for k in range(3):
            a = th + rng.normal(0, .7)
            p = path(fx, fy, a, rr * rng.uniform(1.3, 1.9), rng.normal(0, .4), 8)
            twig(cv, p, r * .008, r * .006, C(206, 60, 40), C(240, 170, 110), .12, .02)
            disc(cv, rng, *p[-1], r * .017, C(120, 40, 40), tn, .02, .1)
        fl_star(cv, rng, fx, fy, rr, c0, c1, 4, .40, "petal", tn, C(180, 40, 24), None)

def fl_madhavi(cv, rng, x, y, r, tone=1.0):
    """madhavi (Hiptage): fringed white-pink petals, one with a yellow blotch"""
    rot, ax, ti = rng.uniform(0, 6.28), rng.uniform(0, 6.28), rng.uniform(0, .7)
    for i in range(5):
        th, l, w = tiltdir(rot + i * 1.2566 + rng.normal(0, .07), ti, ax)
        for j in range(9):  # fringe
            a = th + (j - 4) * .085
            twig(cv, path(x + math.cos(a) * r * l * .7, y + math.sin(a) * r * l * .7, a + rng.normal(0, .12), r * .34, 0, 4), r * .013, r * .006, C(246, 214, 220), shadow=0, rough=.02)
        petal(cv, rng, x, y, th, r * l, r * .36 * w, C(236, 160, 176), C(254, 238, 238), "obov", streak=.10, cup=.5, k=.6, tone=tone, shadow=.3, wav=.07,
              midc=C(250, 206, 60) if i == 0 else C(228, 120, 150), mid=.85 if i == 0 else .4)
    for i in range(7):
        a = rng.uniform(0, 6.28)
        p = path(x, y, a, r * .32, .3, 6)
        twig(cv, p, r * .012, r * .01, C(236, 226, 180), shadow=.15, rough=.02)
        disc(cv, rng, *p[-1], r * .032, C(226, 180, 70), tone, .02, .15)

def fl_mum(cv, rng, x, y, r, tone=1.0, c0=C(226, 150, 18), c1=C(252, 212, 60)):
    """sevanti (chrysanthemum): many strap rays in whorls"""
    ax, ti = rng.uniform(0, 6.28), rng.uniform(0, .7)
    for ly, (n, l, tn) in enumerate([(19, 1, .78), (17, .84, .88), (14, .66, .97), (11, .46, 1.03), (7, .27, 1.05)]):
        for i in range(n):
            th, ll, w = tiltdir(i * 6.283 / n + ly * .7 + rng.normal(0, .06), ti, ax)
            petal(cv, rng, x, y, th, r * l * ll * rng.uniform(.92, 1.06), r * .10 * max(w, .5), c0, c1, "narrow", bend=rng.normal(0, .15), tone=tone * tn, cup=.8, streak=.08, k=.7, shadow=.32, shblur=.003)

# ------------------------------------------------------------------ spray builders
def whorl(cv, rng, x, y, d, n, L, W, pal, spread=2.3, tone=1.0, droop=.5, **kw):
    offs = np.linspace(-1, 1, n) * spread + rng.normal(0, .12, n)
    for o in sorted(offs, key=lambda q: -abs(q) + rng.normal(0, .25)):
        a = d + o
        g = -math.cos(a) * droop * (1 if math.sin(a) > -.8 else .2)  # gravity: bend toward -y
        tn = tone * (1.04 - .20 * abs(o) / max(spread, .1)) * rng.uniform(.88, 1.10)
        leaf(cv, rng, x, y, a, L * rng.uniform(.72, 1.06) * (1 - .10 * abs(o) / 2), W * rng.uniform(.88, 1.1), pal,
             bend=g * rng.uniform(.6, 1.4), roll=rng.normal(0, .42), tone=tn, back=.55 if rng.random() < .16 else 0.0, **kw)

def pairs(cv, rng, pts, n, L, W, pal, ang=.95, t0=.12, t1=.97, tone=1.0, opposite=True, droop=.35, terminal=True, grow=(1.0, .72), **kw):
    """leaves in opposite pairs (or alternate) along a twig, base first so tips lie on top"""
    m = len(pts)
    for i in range(n):
        t = t0 + (t1 - t0) * i / max(n - 1, 1)
        j = min(int(t * (m - 1)), m - 2)
        p = pts[j] + (pts[j + 1] - pts[j]) * (t * (m - 1) - j)
        d = math.atan2(*(pts[j + 1] - pts[j])[::-1])
        sides = (1, -1) if opposite else ((1,) if i % 2 else (-1,))
        sc = grow[0] + (grow[1] - grow[0]) * t
        for s in sides if rng.random() < .5 else sides[::-1]:
            a = d + s * ang * rng.uniform(.75, 1.2) * (1.1 - .35 * t)
            g = -math.cos(a) * droop * rng.uniform(.5, 1.5)
            leaf(cv, rng, p[0], p[1], a, L * sc * rng.uniform(.82, 1.1), W * sc * rng.uniform(.9, 1.1), pal, bend=g, roll=rng.normal(0, .38),
                 tone=tone * rng.uniform(.88, 1.1), back=.55 if rng.random() < .15 else 0.0, **kw)
    if terminal:
        d = math.atan2(*(pts[-1] - pts[-2])[::-1])
        leaf(cv, rng, *pts[-1], d + rng.normal(0, .15), L * grow[1], W * grow[1], pal, bend=-math.cos(d) * droop, roll=rng.normal(0, .2), tone=tone * 1.05, **kw)

def backfill(cv, rng, n, L, W, pal, tone=.5, cx=.5, cy=.46, rx=.30, ry=.36, down=False, **kw):
    """dark leaves on faint twigs behind the spray, to give it depth"""
    P = []
    for i in range(n):
        q, th = math.sqrt((i + .5) / n), i * 2.39996 + rng.uniform(0, .7)
        P.append((q, cx + rx * q * math.cos(th), cy + ry * q * math.sin(th)))
    P.sort(key=lambda p: -p[0])
    for q, x, y in P:
        by = min(y + .22, .98) if down else max(y - .22, 0)
        m = np.array([[cx, by], [lerp(cx, x, .6), lerp(by, y, .45)], [x, y]])
        twig(cv, np.stack([np.interp(np.linspace(0, 2, 9), [0, 1, 2], m[:, k]) for k in (0, 1)], -1), .0035, .0025, C(60, 58, 36) * .8, shadow=0)
    for q, x, y in P:
        a = math.atan2(y - by, x - cx) + rng.normal(0, .5)
        for k in range(2):
            aa = a + (k - .5) * rng.uniform(.6, 1.3)
            leaf(cv, rng, x, y, aa, L * rng.uniform(.7, 1), W * rng.uniform(.8, 1.05), pal, bend=-math.cos(aa) * .4, roll=rng.normal(0, .45),
                 tone=tone * (1.15 - .3 * q) * rng.uniform(.8, 1.2), gloss=0, **kw)


def on_leaf(cv, x, y):
    i, j = int(y * cv.H), int(x * cv.H)
    return 0 <= i < cv.H and 0 <= j < cv.W and cv.a[i, j] > .5


# ------------------------------------------------------------------ cells
def c_mango(cv, rng):
    kw = dict(shape="mango", nv=15, slant=.9, vein=.34, gloss=.42, wav=.045, fold=.42, midw=.075)
    backfill(cv, rng, 22, .25, .030, P_MANGO, .50, **{k: v for k, v in kw.items() if k != "gloss"})
    main = path(.5, -.10, 1.57, .82, .06, 40, .1, rng)
    subs = [(main[9], 2.75, .24, .2, .74), (main[11], .36, .25, -.2, .78), (main[18], 2.40, .24, .15, .84), (main[21], .72, .24, -.1, .88), (main[28], 2.15, .17, .1, .95)]
    twig(cv, main, .0085, .005, C(104, 92, 58), C(110, 126, 62))
    tips = []
    for p, a, l, b, tn in subs:
        q = path(*p, a, l, b, 14)
        twig(cv, q, .006, .004, C(100, 100, 58), C(118, 136, 66))
        tips.append((q[-1], a + b, tn))
    tips.append((main[-1], 1.6, 1.0))
    for i, (p, a, tn) in enumerate(tips):
        yg = .52 if i == 3 else 0.0
        whorl(cv, rng, *p, a, 9, .29, .034, P_MANGO, 2.6, tn, .75, young=yg * .7, **kw)
        whorl(cv, rng, *p, a, 5, .22, .029, P_MANGO, 1.2, tn * 1.1, .6, young=yg, **kw)


def c_ashoka(cv, rng):
    kw = dict(shape="lance", nv=13, slant=1.0, vein=.32, gloss=.34, wav=.055, fold=.35, midw=.06)
    backfill(cv, rng, 17, .23, .035, P_ASHOKA, .50, wav=.05, shape="lance", nv=11, vein=.3)
    main = path(.5, -.08, 1.57, .74, -.06, 40, .1, rng)
    twig(cv, main, .0085, .005, C(110, 88, 60), C(120, 120, 66))
    # drooping pinnate leaves, each with several pairs of long wavy leaflets
    for (i, a, l, b, tn, yg) in [(7, 2.95, .38, .35, .70, 0), (9, .20, .38, -.35, .72, 0), (15, 2.60, .39, .5, .80, 0), (18, .54, .39, -.5, .83, 0), (25, 2.35, .36, .55, .9, 0),
                                 (28, .82, .34, -.5, .93, .72), (39, 1.85, .28, .3, 1.0, 0), (37, 1.25, .28, -.35, 1.03, 0)]:
        q = path(*main[i], a, l, b, 24)
        twig(cv, q, .0045, .0028, C(120, 128, 66), shadow=.25)
        pairs(cv, rng, q, 4, .205, .032, P_ASHOKA, .82, .22, .92, tn, True, .85, True, (1, .92), young=yg, **kw)


def c_banyan(cv, rng):
    kw = dict(shape="banyan", nv=8, slant=.75, vein=.62, gloss=.30, wav=.02, fold=.26, midw=.050, hue=.05)
    backfill(cv, rng, 15, .22, .062, P_BANYAN, .50, shape="banyan", nv=8, vein=.5, midw=.05)
    main = path(.5, -.08, 1.57, .78, .05, 40, .1, rng)
    twig(cv, main, .013, .008, C(124, 112, 88), C(118, 126, 76))
    L = [(path(*main[8], 2.85, .27, -.35, 14), .72), (path(*main[10], .26, .28, .35, 14), .76), (path(*main[17], 2.55, .27, -.3, 14), .84), (path(*main[20], .60, .27, .3, 14), .88),
         (path(*main[27], 2.3, .20, -.3, 14), .94), (path(*main[29], .85, .20, .3, 14), .97), (main[26:], 1.03)]
    for q, tn in L:
        twig(cv, q, .009, .006, C(120, 112, 84), C(120, 132, 76))
        pairs(cv, rng, q, 5, .205, .061, P_BANYAN, 1.05, .05, .92, tn, False, .35, True, (1, .82), **kw)
        for k in range(2):   # red figs in the leaf axils
            p = q[int(rng.uniform(.45, .8) * len(q))]
            for z in (-1, 1):
                disc(cv, rng, p[0] + z * .012, p[1] + rng.normal(0, .006), .0130, C(196, 62, 30), 1, .06, .5, 1, 0, .2)


def c_kadamba(cv, rng):
    kw = dict(shape="ovate", nv=10, slant=.95, vein=.55, gloss=.36, wav=.02, fold=.30, midw=.045)
    backfill(cv, rng, 13, .24, .068, P_KADAMBA, .50, shape="ovate", nv=10, vein=.5)
    main = path(.5, -.08, 1.57, .80, .04, 40, .1, rng)
    twig(cv, main, .0105, .007, C(116, 104, 70), C(122, 142, 70))
    L = [(path(*main[8], 2.85, .30, -.35, 16), .72), (path(*main[9], .28, .31, .35, 16), .76), (path(*main[17], 2.5, .29, -.4, 16), .84), (path(*main[19], .62, .29, .4, 16), .88), (main[21:], 1.0)]
    balls = []
    for q, tn in L:
        twig(cv, q, .008, .006, C(118, 118, 70), C(126, 146, 72))
        pairs(cv, rng, q, 3, .225, .064, P_KADAMBA, 1.05, .10, .82, tn, True, .4, True, (1, .85), **kw)
        balls.append(q[-1])
    for (x, y), r in zip([balls[2], balls[3], balls[4], balls[1]], (.056, .053, .057, .046)):
        twig(cv, np.array([[x, y - .05], [x, y]]), .005, .005, C(126, 146, 72))
        fl_kadamba(cv, rng, x, y + .02, r)


def parijata_leaves(cv, rng, n):
    kw = dict(shape="ovate", nv=7, slant=.85, vein=.5, gloss=.10, wav=.03, fold=.30, midw=.045)
    backfill(cv, rng, 24, .155, .043, P_PARIJATA, .52, shape="ovate", nv=7, vein=.4)
    main = path(.5, -.08, 1.57, .94, .05, 50, .12, rng)
    twig(cv, main, .009, .004, C(126, 116, 92), C(126, 140, 88))
    ends = []
    for i, a, l, tn in [(7, 2.85, .40, .72), (9, .30, .41, .74), (16, 2.6, .40, .80), (19, .55, .40, .83), (27, 2.35, .34, .9), (30, .80, .33, .92)]:
        q = path(*main[i], a, l, (.35 if a < 1.57 else -.35), 24, .1, rng)
        twig(cv, q, .0055, .003, C(124, 122, 88), C(126, 142, 88))
        pairs(cv, rng, q, n, .155, .044, P_PARIJATA, 1.0, .12, .92, tn, True, .4, True, (1, .7), **kw)
        ends += [q[-1], q[12]]
    pairs(cv, rng, main[26:], 5, .165, .046, P_PARIJATA, 1.0, .1, .92, 1.0, True, .4, True, (1, .7), **kw)
    return ends + [main[-1], main[38], main[24]]


def c_parijata(cv, rng):
    ends = parijata_leaves(cv, rng, 5)
    for p in ends[::2]:
        p = p + rng.normal(0, .03, 2)
        if .06 < p[0] < .94 and .06 < p[1] < .94:
            fl_parijata(cv, rng, *p, rng.uniform(.036, .044))


def c_parijata_blossom(cv, rng):
    ends = parijata_leaves(cv, rng, 4)
    pos = []
    for _ in range(6000):
        e = ends[rng.integers(len(ends))]
        p = e + rng.normal(0, .075, 2)
        if .06 < p[0] < .94 and .06 < p[1] < .94 and on_leaf(cv, *p) and all(np.hypot(*(p - o)) > .064 for o in pos):
            pos.append(p)
        if len(pos) >= 40:
            break
    for p in pos[::2]:  # unopened buds: white tip on an orange tube
        for k in range(2):
            a = rng.uniform(0, 6.28)
            q = p + np.array([math.cos(a), math.sin(a)]) * .042
            if .03 < q[0] < .97 and .03 < q[1] < .97 and on_leaf(cv, *q):
                twig(cv, path(*q, a, .022, 0, 5), .0032, .0034, C(238, 126, 44), shadow=.25, rough=.02)
                disc(cv, rng, q[0] + math.cos(a) * .026, q[1] + math.sin(a) * .026, .0095, C(250, 246, 232), 1, .02, .25, .7, a, 0)
    for p in sorted(pos, key=lambda p: -np.hypot(p[0] - .5, p[1] - .5)):
        fl_parijata(cv, rng, *p, rng.uniform(.046, .056))


def c_palasha(cv, rng):
    kw = dict(shape="round", nv=8, slant=.8, vein=.5, gloss=.15, wav=.03, fold=.2, midw=.04)
    main = path(.5, -.08, 1.57, .96, .10, 50, .25, rng)
    for x, y, a in [(.38, .14, 2.7), (.64, .16, .5), (.42, .40, 2.3)]:  # young trifoliate leaves
        for o, s in ((-1.1, .85), (1.1, .85), (0, 1)):
            leaf(cv, rng, x, y, a + o, .16 * s, .062 * s, P_PALASHA, tone=.62, young=.35, bend=-math.cos(a) * .3, **kw)
    twig(cv, main, .013, .006, C(92, 76, 58), C(84, 64, 44))
    racs = [(main[30:], 1.0)]
    for i, a, l, b, tn in [(7, 2.95, .42, -.6, .72), (9, .20, .42, .6, .75), (16, 2.65, .42, -.5, .80), (18, .50, .42, .5, .83), (26, 2.40, .36, -.45, .9), (28, .75, .36, .45, .92), (36, 2.15, .26, -.3, .98), (38, 1.0, .26, .3, 1.0)]:
        q = path(*main[i], a, l, b, 30, .2, rng)
        twig(cv, q, .0075, .0045, C(84, 68, 50), C(72, 54, 38))
        racs.append((q, tn))
    for q, tn in racs[1:] + racs[:1]:
        n = 11
        m = len(q)
        for i in range(n):
            t = .16 + .84 * i / (n - 1)
            j = min(int(t * (m - 1)), m - 2)
            d = math.atan2(*(q[j + 1] - q[j])[::-1])
            for s in ((1, -1, 0) if i % 2 else (-1, 1)):
                r = (.080 if s else .070) * (1.10 - .40 * t) * rng.uniform(.9, 1.12)
                a = d + s * rng.uniform(.45, 1.35) + (rng.normal(0, .5) if s == 0 else 0)
                p = q[j] + rng.normal(0, .010, 2)
                e = p + np.array([math.cos(a), math.sin(a)]) * r * 1.25
                if not (.02 < e[0] < .98 and .02 < e[1] < .98):
                    r *= .6
                fl_palasha(cv, rng, *p, r, a, tn * rng.uniform(.88, 1.08))
        for k in range(4):  # dark velvety buds at the tip
            p = q[-1] + rng.normal(0, .010, 2)
            disc(cv, rng, *p, .0085, C(64, 44, 28), 1, .1, .3, .7, rng.uniform(0, 3))


def c_champak(cv, rng):
    kw = dict(shape="lance", nv=13, slant=.8, vein=.42, gloss=.38, wav=.03, fold=.34, midw=.055)
    backfill(cv, rng, 17, .24, .044, P_CHAMPAK, .50, shape="lance", nv=12, vein=.4)
    main = path(.5, -.08, 1.57, .80, .04, 40, .1, rng)
    twig(cv, main, .0095, .006, C(120, 110, 80), C(136, 152, 78))
    L = [(path(*main[8], 2.85, .28, -.35, 16), .72), (path(*main[10], .28, .29, .35, 16), .76), (path(*main[17], 2.55, .28, -.35, 16), .83), (path(*main[20], .58, .28, .35, 16), .87),
         (path(*main[27], 2.3, .20, -.3, 16), .94), (path(*main[29], .85, .20, .3, 16), .97), (main[26:], 1.02)]
    for q, tn in L:
        twig(cv, q, .007, .005, C(122, 126, 78), C(140, 158, 80))
        pairs(cv, rng, q, 6, .235, .042, P_CHAMPAK, 1.0, .05, .95, tn, False, .55, True, (1, .85), **kw)
    for (q, _), r, a in zip([L[2], L[3], L[6], L[1], L[4]], (.085, .082, .09, .07, .07), (2.2, .95, 1.6, .7, 2.0)):
        p = q[-4]
        fl_champak(cv, rng, *p, r, a)


def c_creeper(cv, rng):
    """madhavi: the spray hangs, so the stem enters at the TOP of the card and grows downward"""
    kw = dict(shape="ellip", nv=8, slant=.9, vein=.4, gloss=.30, wav=.025, fold=.30, midw=.045)
    backfill(cv, rng, 20, .18, .042, P_CREEPER, .52, cy=.54, down=True, shape="ellip", nv=8, vein=.35)
    main = path(.5, 1.05, -1.57, .92, .06, 40, .2, rng)
    twig(cv, main, .0085, .004, C(110, 88, 62), C(116, 128, 70))
    racemes = []
    for i, a, l, tn in [(5, -2.75, .38, .76), (7, -.40, .40, .78), (14, -2.55, .36, .86), (17, -.62, .36, .9), (25, -2.35, .28, .96), (27, -.8, .28, .96)]:
        q = path(*main[i], a, l, (.55 if a < -1.57 else -.55), 24, .1, rng)
        twig(cv, q, .0055, .003, C(112, 100, 64), C(120, 134, 72))
        pairs(cv, rng, q, 4, .18, .042, P_CREEPER, 1.0, .12, .9, tn, True, .5, True, (1, .75), young=.35 if rng.random() < .3 else 0, **kw)
        racemes.append(q)
    pairs(cv, rng, main[10:], 6, .185, .043, P_CREEPER, 1.0, .1, .95, 1.0, True, .5, True, (1, .7), **kw)
    racemes.append(main[24:])
    pos = []
    for q in racemes:
        for k in range(60):
            p = q[int(rng.uniform(.35, .999) * len(q))] + rng.normal(0, .042, 2)
            if .06 < p[0] < .94 and .06 < p[1] < .94 and on_leaf(cv, *p) and all(np.hypot(*(p - o)) > .066 for o in pos):
                pos.append(p)
            if len(pos) and k > 24:
                break
    for p in sorted(pos, key=lambda p: p[1] + rng.normal(0, .15))[:21]:
        fl_madhavi(cv, rng, *p, rng.uniform(.042, .052))

def c_clump(name):
    def f(cv, rng, src):
        """many copies of the finished spray at canopy scale, for distant cards"""
        h, w = src[0][1].shape
        H = cv.H
        lobes = [(.5 + .15 * math.cos(q), .5 + .15 * math.sin(q), rng.uniform(.20, .27)) for q in np.arange(5) * 1.2566 + rng.uniform(0, 6)] + [(.5, .52, .24)]
        cache = {}
        for cnt, tn, rad, sc in [(30, .76, 1.0, .30), (32, .90, .95, .28), (28, 1.03, .80, .27), (20, 1.12, .55, .25)]:
            for i in range(cnt):
                lx, ly, lr = lobes[i % len(lobes)]
                q, th = math.sqrt(rng.random()) * rad * lr, rng.uniform(0, 6.283)
                x, y = lx + q * math.cos(th), ly + q * math.sin(th)
                s = sc * rng.uniform(.88, 1.15)
                rr_ = math.hypot(x - .5, y - .5)
                lim = .475 - s * .47
                if rr_ > lim:
                    x, y = .5 + (x - .5) * lim / rr_, .5 + (y - .5) * lim / rr_
                d = math.atan2(y - .40, x - .5) + rng.normal(0, .35)
                if name == "ashoka":
                    d = lerp(d, 1.57, .3)
                rot = d - 1.5708
                k = h / (s * H)
                c_, s_ = math.cos(rot), math.sin(rot)
                R = int(s * H * .72)
                cx, cy = int(x * H), int(y * H)
                x0, x1, y0, y1 = max(cx - R, 0), min(cx + R, cv.W), max(cy - R, 0), min(cy + R, H)
                # output (row, col) -> source (row, col); row = y up
                M = np.array([[c_, -s_], [s_, c_]]) * k
                off = np.array([h / 2, w / 2]) - M @ np.array([cy - y0, cx - x0])
                flip = rng.random() < .5
                which = 1 if len(src) > 1 and rng.random() < .27 else 0
                key = (which, flip, round(k))
                if key not in cache:
                    rgb, a, n = src[which]
                    A = a[:, ::-1] if flip else a
                    Rg = rgb[:, ::-1] if flip else rgb
                    N = n[:, ::-1] * np.array([-1, 1, 1], F) if flip else n
                    sg = k * .45
                    cache[key] = (gaussian_filter(A, sg), np.stack([gaussian_filter(Rg[..., q_] * A, sg) for q_ in range(3)], -1),
                                  np.stack([gaussian_filter(N[..., q_], sg) for q_ in range(3)], -1))
                Ab, Rb, Nb = cache[key]
                shp = (y1 - y0, x1 - x0)
                aa = affine_transform(Ab, M, off, shp, order=1)
                rr = np.stack([affine_transform(Rb[..., q_], M, off, shp, order=1) for q_ in range(3)], -1) / np.maximum(aa, 1e-3)[..., None]
                nn = np.stack([affine_transform(Nb[..., q_], M, off, shp, order=1) for q_ in range(3)], -1)
                nn = np.stack([nn[..., 0] * c_ - nn[..., 1] * s_, nn[..., 0] * s_ + nn[..., 1] * c_, np.maximum(nn[..., 2], .2)], -1)
                cv.put(y0, x0, np.clip(rr * tn * (1 + (y - .5) * .4) * rng.uniform(.92, 1.1), 0, 1).astype(F), np.clip(aa, 0, 1).astype(F), nn.astype(F), .26, (0, -.012), .012)
    return f


def c_jasmine(cv, rng):
    kw = dict(shape="ovate", nv=5, slant=.9, vein=.35, gloss=.34, wav=.02, fold=.3, midw=.05)
    backfill(cv, rng, 34, .13, .035, P_JASMINE, .50, cy=.42, shape="ovate", nv=5, vein=.3)
    pos = []
    for a0, l, x, tn in [(2.45, .62, .47, .72), (.72, .62, .53, .74), (2.05, .82, .48, .84), (1.10, .82, .52, .88), (1.57, .92, .5, 1.0)]:
        q = path(x, 0, a0, l, (1.57 - a0) * .35, 30, .15, rng)
        twig(cv, q, .009, .004, C(104, 104, 64), C(112, 140, 72))
        pairs(cv, rng, q, 7, .15, .040, P_JASMINE, 1.0, .16, .94, tn, True, .35, True, (1, .72), **kw)
        for k in range(5):
            p = q[int(rng.uniform(.4, .99) * 30)] + rng.normal(0, .05, 2)
            if .07 < p[0] < .93 and .1 < p[1] < .93 and all(np.hypot(*(p - o)) > .08 for o in pos):
                pos.append(p)
    for p in pos:
        for k in range(3):
            a = rng.uniform(0, 6.28)
            z = p + rng.normal(0, .03, 2)
            if on_leaf(cv, *(z + np.array([math.cos(a), math.sin(a)]) * .025)):
                petal(cv, rng, *z, a, .05, .011, C(232, 196, 196), C(252, 246, 240), "club", cup=.8, shadow=.3)
        fl_star(cv, rng, *p, rng.uniform(.052, .064), C(246, 244, 226), C(254, 253, 248), 6, .27, "narrow", 1, C(226, 220, 150), None, .15, C(224, 214, 160))

def c_hibiscus(cv, rng):
    kw = dict(shape="ovate", nv=6, slant=.9, vein=.42, gloss=.42, wav=.02, fold=.3, midw=.045, serr=.14, nserr=14)
    backfill(cv, rng, 24, .16, .050, P_HIBISCUS, .50, cy=.42, shape="ovate", nv=6, vein=.3)
    for a0, l, x, tn in [(2.4, .62, .47, .72), (.76, .62, .53, .74), (2.0, .82, .48, .86), (1.14, .82, .52, .9), (1.57, .90, .5, 1.0)]:
        q = path(x, 0, a0, l, (1.57 - a0) * .35, 30, .12, rng)
        twig(cv, q, .011, .005, C(116, 104, 78), C(110, 130, 66))
        pairs(cv, rng, q, 7, .185, .056, P_HIBISCUS, 1.0, .14, .95, tn, False, .4, True, (1, .72), **kw)
    for x, y, r in [(.30, .64, .105), (.71, .55, .10), (.53, .85, .10)]:
        fl_hibiscus(cv, rng, x, y, r)
    for x, y in [(.62, .78), (.17, .5)]:
        petal(cv, rng, x, y, 1.9, .09, .02, C(120, 150, 60), C(206, 26, 30), "club", cup=.8)

def c_tulsi(cv, rng):
    kw = dict(shape="ellip", nv=5, slant=.8, vein=.5, gloss=.08, wav=.03, fold=.35, midw=.05, serr=.12, nserr=9)
    backfill(cv, rng, 30, .11, .033, P_TULSI, .54, cy=.36, ry=.30, shape="ellip", nv=5, vein=.3)
    for a0, l, x, tn in [(2.35, .62, .47, .74), (.80, .62, .53, .76), (2.0, .76, .48, .86), (1.14, .76, .52, .9), (1.8, .84, .49, .95), (1.35, .84, .51, .97), (1.57, .92, .5, 1.02)]:
        q = path(x, 0, a0, l, (1.57 - a0) * .5, 40, .1, rng)
        twig(cv, q, .008, .003, C(110, 84, 74), C(120, 82, 96))
        m = int(40 * .74)
        pairs(cv, rng, q[:m], 6, .125, .037, P_TULSI, 1.0, .18, .98, tn, True, .3, False, (1, .62), young=.18, **kw)
        for i in range(m - 2, 40):  # manjari: purple flower spike
            d = math.atan2(*(q[min(i + 1, 39)] - q[i - 1])[::-1])
            for s in (-1, 1):
                a = d + s * 1.2
                petal(cv, rng, *q[i], a, .018 * (1.25 - .5 * (i - m) / 12), .0062, C(96, 70, 84), C(176, 128, 168) if rng.random() < .55 else C(128, 122, 88), "obov", cup=.8, shadow=.25)

def c_fern(cv, rng):
    for a0, l, b, tn in sorted([(2.75, .52, -.5, .62), (.40, .52, .5, .62), (2.35, .70, -.45, .74), (.80, .70, .45, .76), (1.98, .84, -.30, .88), (1.16, .84, .30, .9), (1.62, .93, .1, 1.0)], key=lambda z: z[3]):
        q = path(.5, .0, a0, l, b, 60)
        twig(cv, q, .006, .002, C(108, 110, 54), C(126, 150, 60))
        n = 25
        for i in range(n):
            t = .10 + .88 * i / (n - 1)
            j = min(int(t * 59), 58)
            d = math.atan2(*(q[j + 1] - q[j])[::-1])
            pl = .20 * (l / .9) * math.sin(math.pi * min(t * .80 + .22, 1)) + .012
            for s in (1, -1):
                a = d + s * 1.12
                rp = path(*q[j], a, pl, -s * .35, 24)
                if rp.min() < .012 or rp.max() > .988:
                    continue
                leaf(cv, rng, *q[j], a + rng.normal(0, .05), pl, .0215 * (l / .9) ** .5 * (1.1 - .5 * t), P_FERN, "lance", bend=-s * .35, fold=.25, tone=tn * (.85 + .2 * t) * rng.uniform(.92, 1.08),
                     nv=11, slant=.5, vein=.6, gloss=.05, wav=0, serr=.62, nserr=11, midw=.06, hue=.03, shadow=.35)


def blade(cv, rng, x, a, L, W, bend, c0, c1, tn, shadow=.3, y=0.0):
    g0 = noise()[0]

    def h(t):
        return SH["blade"](np.clip(t, 0, 1)) * W

    def shader(t, s, v, px, py, Lp):
        m = g0[py.astype(int) % 1024, px.astype(int) % 1024]
        ss = np.where(s > 0, .5, -.5)
        lam = lambert(0 * s, ss, a + bend * .4)
        c = lerp(c0, c1, np.clip(t * .9 + .15 * m + .06 * np.sin(s * 14), 0, 1)[:, None]) * (.62 + .5 * lam)[:, None]
        c = lerp(c, c1 * 1.1, ((1 - smooth(.05, .2, np.abs(s))) * .35)[:, None])
        return np.clip(c * tn * smooth(-.25, .25, t)[:, None], 0, 1), 0 * s, ss, 1.0
    L = fit(cv, x, y, a, L, bend)
    ribbon(cv, path(x, y, a, L, bend, 40), h, h, shader, shadow)

def c_grass(cv, rng):
    n = 120
    for i in range(n):
        f = i / n
        x = np.clip(rng.normal(.5, .105), .2, .8)
        a = 1.57 - (x - .5) * 2.3 + rng.normal(0, .20)
        L = rng.uniform(.5, .97) * (1 - .3 * f)
        gold = rng.random() < .10
        c0, c1 = (C(96, 104, 44), C(182, 172, 92)) if gold else (C(38, 74, 24), lerp(C(98, 146, 46), C(144, 176, 66), rng.random()))
        blade(cv, rng, x, a, L, rng.uniform(.0085, .014), (x - .5) * -2.4 + rng.normal(0, .5), c0, c1, .55 + .5 * f)
    for i in range(5):  # seed heads
        x = rng.uniform(.35, .65)
        q = path(x, 0, 1.57 - (x - .5) * 1.2, rng.uniform(.8, .94), (x - .5) * -1.0, 40)
        twig(cv, q, .003, .0018, C(120, 140, 64), C(176, 164, 96))
        for k in range(28, 40):
            for s in (-1, 1):
                petal(cv, rng, *q[k], math.atan2(*(q[39] - q[36])[::-1]) + s * .5, .024, .0045, C(140, 130, 70), C(206, 190, 126), "narrow", shadow=.2)

def c_reeds(cv, rng):
    """kasha grass: tall blades with silver plumes, the river and lake grass of Bharata"""
    for i in range(46):
        f = i / 46
        x = np.clip(rng.normal(.5, .075), .28, .72)
        a = 1.57 - (x - .5) * 2.2 + rng.normal(0, .10)
        blade(cv, rng, x, a, rng.uniform(.55, .92), rng.uniform(.009, .014), (x - .5) * -2.0 + rng.normal(0, .35), C(44, 78, 34), lerp(C(108, 146, 66), C(168, 176, 90), rng.random()), .55 + .45 * f)
    for x, l, b in [(.45, .95, .22), (.56, .90, -.26), (.50, .80, -.10)]:
        q = path(x, 0, 1.57 - (x - .5) * 2.6, l, b, 60)
        twig(cv, q, .0042, .002, C(128, 140, 74), C(196, 186, 140))
        d = math.atan2(*(q[-1] - q[-8])[::-1])
        for k in range(420):
            u = rng.random()
            p = q[36 + int(u * 23)]
            s = 1 if rng.random() < .5 else -1
            L = .062 * (math.sin(math.pi * min(u * .85 + .12, 1)) + .15) * rng.uniform(.5, 1)
            w = rng.uniform(.72, 1.05)
            twig(cv, path(*p, d + s * rng.uniform(.1, .62), L, -s * .25 + rng.normal(0, .15), 6), .0016, .0007, C(214, 204, 178) * w, C(250, 246, 234) * w, .05, .02)

def c_lotus_pad(cv, rng):
    H = cv.H
    gy, gx = np.mgrid[0:H, 0:cv.W].astype(F)
    x, y = (gx + .5) / H - .5, (gy + .5) / H - .5
    r, th = np.hypot(x, y), np.arctan2(y, x)
    edge = .484 + .006 * np.sin(5 * th + 1) + .004 * np.sin(9 * th + 2) + .002 * np.sin(23 * th)
    q = r / edge
    a = np.clip((edge - r) * H + .5, 0, 1)
    g0, g1 = noise()
    ix, iy = (gx.astype(int)) % 1024, gy.astype(int) % 1024
    m1, m2 = g0[iy, ix], g1[iy, ix]
    nv = 21
    # radial veins that fork twice before the rim
    ph = th / (2 * np.pi) * nv + .10 * np.sin(q * 5 + th * 3)
    def line(p, w):
        f = np.abs(p - np.round(p))
        return 1 - smooth(w * .5, w * 1.6, f)
    wpx = 1 / np.maximum(2 * np.pi * r * H / nv, 1)
    v1 = line(ph, np.maximum(.030 * (1.15 - q), 1.2 * wpx)) * smooth(1.0, .55, q * .8)
    fork = smooth(.45, .98, q) * .26
    v2 = np.maximum(line(ph - fork, np.maximum(.018, wpx)), line(ph + fork, np.maximum(.018, wpx))) * smooth(.42, .52, q)
    net = smooth(.55, 1.2, np.abs(g1[(iy * 2) % 1024, (ix * 2) % 1024]))
    bulge = np.cos(ph * 2 * np.pi) * -.5 + .5
    base = lerp(C(58, 108, 56), C(112, 158, 88), np.clip(.45 + .13 * m1 + .24 * bulge - .12 * q, 0, 1)[..., None])
    base = lerp(base, C(44, 92, 50), np.clip(.18 - .14 * m1, 0, .5)[..., None])
    vc = C(170, 196, 122)
    base = lerp(base, vc, np.clip(v1 * .75 + v2 * .38, 0, 1)[..., None])
    base = lerp(base, vc, (net * .05)[..., None])
    base = lerp(base, C(196, 214, 160), np.exp(-(q / .055) ** 2)[..., None])           # pale navel
    base = base * (1 - .20 * np.exp(-((q - .10) / .05) ** 2))[..., None]
    rim = smooth(.955, .995, q)
    base = lerp(base, C(150, 128, 78), (rim * .55)[..., None])
    wax = np.clip(.5 + m1 * .3, 0, 1) * smooth(.1, .5, q) * smooth(1, .7, q)
    base = lerp(base, C(178, 206, 188), (wax * .16)[..., None])                         # glaucous bloom
    dth = np.sin(ph * 2 * np.pi) * .30 * smooth(.08, .4, q)
    dr = -.5 * np.exp(-(q / .16) ** 2) * 1.2 + .45 * smooth(.86, 1, q)
    nx = -(dr * np.cos(th) - dth * np.sin(th)) + m2 * .05
    ny = -(dr * np.sin(th) + dth * np.cos(th))
    N = np.stack([nx, ny, np.ones_like(nx)], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True)
    # a few water beads
    cv.put(0, 0, np.clip(base * (.92 + .10 * m2)[..., None], 0, 1).astype(F), a.astype(F), N.astype(F))
    for k in range(16):
        t, rr = rng.uniform(0, 6.28), rng.uniform(.03, .40)
        disc(cv, rng, .5 + rr * math.cos(t), .5 + rr * math.sin(t), rng.uniform(.004, .011), C(168, 200, 164), 1, 0, .25, 1, 0, .8)

def c_lotus_petal(kind):
    cols = {
        "pink": (C(250, 232, 196), C(250, 214, 216), C(226, 96, 142), C(196, 52, 110)),
        "white": (C(244, 236, 184), C(252, 250, 240), C(253, 251, 247), C(246, 226, 224)),
        "blue": (C(232, 226, 240), C(150, 160, 226), C(84, 96, 196), C(54, 58, 160)),
        "red": (C(250, 206, 176), C(226, 86, 98), C(190, 26, 58), C(140, 12, 42)),
    }[kind]

    def f(cv, rng):
        H, W = cv.H, cv.W
        gy, gx = np.mgrid[0:H, 0:W].astype(F)
        u, v = (gx + .5) / W * 2 - 1, (gy + .5) / H
        m1 = noise()[0][:H, :W]; m2 = noise()[1][:H, :W]
        t = np.clip(v + .012 * m1 + .025 * np.sin(u * 17) + .10 * np.abs(u) ** 2, 0, 1)
        c = lerp(cols[0], cols[1], smooth(.02, .28, t)[..., None])
        c = lerp(c, cols[2], smooth(.30, .93, t)[..., None])
        c = lerp(c, cols[3], (smooth(.90, 1.02, t) * .8 + smooth(.86, 1, np.abs(u)) * .22)[..., None])
        # fine parallel veins, branching toward the margin
        vv = np.sin(u * 26 + 3 * np.sin(v * 2.2) * u) * .6 + np.sin(u * 61 + 5 * v * u) * .4
        vs = smooth(.35, 1, vv) * smooth(0, .15, v) * smooth(1.05, .5, v)
        c = lerp(c, c * (.80 if kind != "white" else .92) + cols[3] * .04, (vs * .55)[..., None])
        c = c * (1 + .03 * m2)[..., None]
        c = lerp(c, c * 1.06 + .02, (np.exp(-(u / .16) ** 2) * .5 * smooth(1, .4, v))[..., None])
        dv = np.cos(u * 26) * .16 * smooth(0, .2, v)
        N = np.stack([-dv, 0 * u + m2 * .04, np.ones_like(u)], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True)
        cv.put(0, 0, np.clip(c, 0, 1).astype(F), np.ones((H, W), F), N.astype(F))
    return f

def c_coconut_frond(cv, rng):
    """half a frond: the rachis runs along the bottom edge, leaflets sweep up and toward the tip"""
    asp = cv.asp
    n = 118
    P = pal((34, 60, 20), (82, 116, 38), (146, 172, 66), (186, 196, 104), (172, 190, 60))
    order = list(range(n))
    for i in order:
        t = i / (n - 1)
        x = .05 + t * (asp - .30)
        L = (.96 * (1 - .42 * t ** 2.2) * (.55 + .45 * smooth(0, .16, t)) + .0) * rng.uniform(.92, 1.04)
        a = 1.30 - .72 * t + rng.normal(0, .045)
        b = -.30 + rng.normal(0, .12)
        L = min(L, .955 / max(math.sin(a + b * .4), .3))
        dry = rng.random() < .05
        c0, c1 = (C(120, 100, 48), C(190, 160, 90)) if dry else (P["dark"], lerp(P["mid"], P["light"], rng.uniform(.2, .9)))
        blade(cv, rng, x, a, L, .0235 * (1 - .35 * t), b, lerp(c0, c1, .6), c1, rng.uniform(.95, 1.25), .30, .008)
    g = path(.0, .012, 0, asp - .22, 0, 30)
    twig(cv, g, .024, .006, C(150, 150, 74), C(140, 156, 70), .3)

def c_coconut_leaflet(cv, rng):
    H, W = cv.H, cv.W
    gy, gx = np.mgrid[0:H, 0:W].astype(F)
    u, v = (gx + .5) / W * 2 - 1, (gy + .5) / H
    m1 = noise()[0][:H, :W]
    c = lerp(C(66, 98, 32), C(130, 160, 56), np.clip(.25 + v * .6 + .25 * m1, 0, 1)[..., None])
    c = c * (1 + .07 * np.sin(u * 30))[..., None]
    c = lerp(c, C(186, 194, 104), (np.exp(-(u / .09) ** 2) * .8)[..., None])
    c = lerp(c, C(166, 140, 74), (smooth(.93, 1, v))[..., None])
    ss = np.where(u > 0, -.35, .35)
    c = c * np.where(u > 0, .92, 1.04)[..., None]
    N = np.stack([ss * -1, 0 * u, np.ones_like(u)], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True)
    cv.put(0, 0, np.clip(c, 0, 1).astype(F), np.ones((H, W), F), N.astype(F))

def c_banana_leaf(cv, rng):
    """whole leaf, base at the left, midrib horizontal; wind-torn along the parallel veins"""
    asp = cv.asp
    H, W = cv.H, cv.W
    gy, gx = np.mgrid[0:H, 0:W].astype(F)
    x, y = (gx + .5) / H, (gy + .5) / H - .5
    t = (x - .02) / (asp - .04)
    f = outline((-.1, 0), (0, .10), (.05, .55), (.14, .86), (.35, 1), (.7, .97), (.86, .80), (.95, .48), (1.0, .0), (1.1, 0))
    hw = f(np.clip(t, -.05, 1.05)).astype(F) * .478
    s = y / np.maximum(hw, 1e-3)
    as_ = np.abs(s)
    side = (y > 0)
    g0, g1 = noise()
    ix, iy = gx.astype(int) % 1024, gy.astype(int) % 1024
    m1 = g0[iy, ix]
    vp = t - .055 * as_ ** 1.6                     # vein coordinate: perpendicular, sweeping to the tip at the rim
    a = np.clip((hw - np.abs(y)) * H + .5, 0, 1)
    for sd in (True, False):
        for k in range(11):
            c0 = rng.uniform(.10, .95)
            depth = rng.uniform(.15, .85)
            wd = rng.uniform(.002, .010)
            cut = (np.abs(vp - c0) < wd * smooth(1 - depth, 1.0, as_)) & (side == sd) & (as_ > 1 - depth)
            a = np.where(cut, 0, a)
    a = gaussian_filter(a, .7)
    ph = np.sin(vp * 520) * .5 + np.sin(vp * 210 + 1) * .5
    c = lerp(C(74, 122, 38), C(150, 184, 70), np.clip(.45 + .11 * m1 + .12 * ph + .16 * (side - .5) + .15 * t, 0, 1)[..., None])
    c = c * (1 + .07 * np.sin(vp * 900))[..., None]
    c = lerp(c, C(170, 140, 70), (smooth(.965, 1.0, as_) * .55 * np.clip(.5 + m1, 0, 1))[..., None])
    rib = .017 * (1.15 - t)
    r = 1 - smooth(rib * .7, rib * 1.1, np.abs(y))
    c = lerp(c, C(204, 214, 130), (r * .9)[..., None])
    c = c * (1 - .30 * np.exp(-((np.abs(y) - rib * 1.5) / .012) ** 2))[..., None]
    ny = np.where(side, .30, -.30) * smooth(.0, .1, np.abs(y)) + np.where(r > .5, y / np.maximum(rib, 1e-3), 0)
    nx = np.cos(vp * 520) * .22 + np.cos(vp * 210 + 1) * .2
    N = np.stack([nx, ny, np.ones_like(nx)], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True)
    cv.put(0, 0, np.clip(c, 0, 1).astype(F), a.astype(F), N.astype(F))

def c_bed(kind):
    def f(cv, rng):
        P = {"white": P_CREEPER, "red": P_HIBISCUS, "yellow": P_TULSI}[kind]
        kw = dict(shape="lance" if kind != "yellow" else "obov", nv=8, vein=.35, gloss=.3 if kind != "yellow" else .05, fold=.3, midw=.05)
        if kind == "yellow":
            kw.update(serr=.35, nserr=4)
        backfill(cv, rng, 30, .15, .034, P, .50, cy=.34, ry=.30, **{k: v for k, v in kw.items() if k != "gloss"})
        ends = []
        for a0, l, x, tn in [(2.6, .50, .46, .7), (.55, .50, .54, .72), (2.2, .70, .47, .82), (.95, .70, .53, .84), (1.85, .80, .49, .94), (1.30, .80, .51, .96), (1.57, .86, .5, 1.0)]:
            q = path(x, 0, a0, l, (1.57 - a0) * .4, 30, .1, rng)
            twig(cv, q, .009, .005, C(110, 116, 66), C(118, 142, 70))
            pairs(cv, rng, q, 6, .17, .036, P, .95, .15, .9, tn, kind != "yellow", .35, False, (1, .75), **kw)
            ends.append((q[-1], tn)); ends.append((q[19], tn * .95))
        ends.sort(key=lambda e: e[1])
        for (p, tn) in ends:
            if kind == "white":        # tagara (Tabernaemontana)
                for k in range(3):
                    z = np.clip(p + rng.normal(0, .055, 2), .075, .925)
                    fl_star(cv, rng, *z, rng.uniform(.058, .070), C(238, 240, 214), C(254, 254, 250), 5, .42, "obov", max(tn, .85), C(236, 226, 150), None, .55)
            elif kind == "red":        # rangana (Ixora coccinea)
                z = np.clip(p, .12, .88)
                n = 26
                for i in range(n):
                    qn = math.sqrt(1 - i / n)
                    th = i * 2.39996
                    fl_star(cv, rng, z[0] + math.cos(th) * qn * .085, z[1] + math.sin(th) * qn * .07, .030, C(196, 28, 26), C(236, 58, 40), 4, .40, "narrow", max(tn, .8) * (.70 + .36 * (1 - qn) + .14 * math.sin(th) * qn), C(250, 170, 60), .3)
            else:                       # sevanti (chrysanthemum)
                z = np.clip(p, .10, .90)
                fl_mum(cv, rng, *z, rng.uniform(.080, .098), max(tn, .86))
    return f

def c_ashoka_bloom(cv, rng):
    kw = dict(shape="lance", nv=11, vein=.32, gloss=.3, wav=.09, fold=.35, midw=.06)
    for i in range(12):
        a = i * .5236 + rng.normal(0, .15)
        leaf(cv, rng, .5 + .10 * math.cos(a), .5 + .10 * math.sin(a), a, .37, .052, P_ASHOKA, tone=rng.uniform(.55, .9), bend=-math.cos(a) * .4, **kw)
    for x, y, r in [(.34, .56, .20), (.66, .58, .20), (.50, .38, .22), (.52, .70, .18)]:
        fl_ashoka(cv, rng, x, y, r)

def c_ball(cv, rng):
    fl_kadamba(cv, rng, .5, .5, .385)

def c_pflower(cv, rng):
    class Fix:                                      # face-on bloom, still slightly irregular
        pass
    st = rng
    hand = .55
    for i in range(6):
        petal(cv, st, .5, .5, i * 6.283 / 6 - hand * .35 + st.normal(0, .04), .47 * st.uniform(.95, 1.0), .165, C(250, 240, 214), C(253, 252, 247), "obov", bend=hand, streak=.07, cup=.45, k=.6, notch=.07, wav=.05, shadow=.3, shblur=.012, shoff=(0, -.012))
    disc(cv, st, .5, .5, .095, C(244, 132, 40), 1, .05, .12, 1, 0, 0)
    disc(cv, st, .5, .5, .042, C(206, 74, 24), 1, .05, .15, 1, 0, 0)

def c_cflower(cv, rng):
    fl_champak(cv, rng, .5, .20, .62, 1.57, 1, .72)

def c_hflower(cv, rng):
    fl_hibiscus(cv, rng, .5, .5, .455, 1, .15)

def c_palm_trunk(cv, rng):
    """tiles vertically: ring scars"""
    H, W = cv.H, cv.W
    gy, gx = np.mgrid[0:H, 0:W].astype(F)
    u, v = (gx + .5) / W, (gy + .5) / H
    nz = fbm(512, 1.1, 77, (1, 1), 3)[:H, :W] if H == 512 else np.resize(fbm(1024, 1.1, 77), (H, W))
    crk = fbm(512, .9, 78, (.25, 1), 5)[:H, :W] if H == 512 else np.resize(fbm(1024, .9, 78), (H, W))
    k = v * 8 + .10 * np.sin(u * 2 * np.pi) + .05 * nz
    f = k - np.floor(k)
    scar = np.exp(-((f - .06) / .07) ** 2)
    c = lerp(C(112, 100, 84), C(168, 156, 136), np.clip(.5 + .4 * nz + .25 * f, 0, 1)[..., None])
    c = c * (1 - .42 * scar - .18 * smooth(.6, 1.6, crk))[..., None]
    hgt = f * .5 + .15 * nz - .25 * smooth(.6, 1.6, crk)
    gy_, gx_ = np.gradient(hgt)
    N = np.stack([-gx_ * 14, -gy_ * 14, np.ones_like(u)], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True)
    cv.put(0, 0, np.clip(c, 0, 1).astype(F), np.ones((H, W), F), N.astype(F))

def c_banana_stem(cv, rng):
    H, W = cv.H, cv.W
    gy, gx = np.mgrid[0:H, 0:W].astype(F)
    u, v = (gx + .5) / W, (gy + .5) / H
    m1 = noise()[0][:H, :W]
    st = np.sin(u * 40 + 2 * np.sin(v * 3)) * .5 + np.sin(u * 95) * .5
    c = lerp(C(116, 142, 62), C(176, 188, 104), np.clip(.45 + .3 * m1 + .15 * st + .15 * v, 0, 1)[..., None])
    sh = u * 2 + v * 1.3                         # overlapping sheath margins
    f = sh - np.floor(sh)
    c = c * (1 - .35 * np.exp(-(f / .05) ** 2))[..., None]
    c = lerp(c, C(104, 72, 44), (np.clip(smooth(.2, 1.1, m1) * smooth(.9, .1, v) + .35 * np.exp(-((f - .97) / .04) ** 2), 0, .85))[..., None])
    N = np.stack([-np.cos(u * 40) * .15, 0 * u, np.ones_like(u)], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True)
    cv.put(0, 0, np.clip(c, 0, 1).astype(F), np.ones((H, W), F), N.astype(F))

def c_swatches(cv, rng):
    cols = dict(stem_green=C(96, 128, 60), stem_brown=C(112, 92, 66), stamen_gold=C(246, 190, 58), pod_green=C(156, 176, 74),
                banana_green=C(112, 148, 52), banana_yellow=C(224, 188, 66), banana_bract=C(112, 34, 52), coconut_green=C(128, 148, 58),
                coconut_brown=C(120, 84, 48), mango_fruit=C(204, 168, 62), fig_red=C(190, 62, 32), twig=C(96, 80, 58),
                calyx_dark=C(58, 42, 28), petal_white=C(250, 247, 238), straw=C(196, 176, 116), moss=C(76, 98, 48))
    H = cv.H
    q = H // 4
    m1, m2 = noise()
    for i, k in enumerate(SWATCHES):
        c_, r_ = i % 4, i // 4
        y0 = H - (r_ + 1) * q
        m = m1[y0:y0 + q, c_ * q:c_ * q + q] * .08 + m2[y0:y0 + q, c_ * q:c_ * q + q] * .05
        g = np.linspace(.88, 1.1, q)[:, None]
        N = np.zeros((q, q, 3), F); N[..., 2] = 1
        cv.put(y0, c_ * q, np.clip(cols[k] * (g + m)[..., None], 0, 1).astype(F), np.ones((q, q), F), N)

PAINT = {
    "mango": c_mango, "ashoka": c_ashoka, "banyan": c_banyan, "kadamba": c_kadamba, "parijata": c_parijata, "palasha": c_palasha,
    "champak": c_champak, "creeper": c_creeper, "parijata_blossom": c_parijata_blossom, "coconut_frond": c_coconut_frond, "banana_leaf": c_banana_leaf,
    "jasmine": c_jasmine, "hibiscus": c_hibiscus, "tulsi": c_tulsi, "fern": c_fern, "grass": c_grass, "reeds": c_reeds, "lotus_pad": c_lotus_pad,
    "bed_white": c_bed("white"), "bed_red": c_bed("red"), "bed_yellow": c_bed("yellow"), "ashoka_bloom": c_ashoka_bloom,
    "lotus_petal_pink": c_lotus_petal("pink"), "lotus_petal_white": c_lotus_petal("white"), "lotus_petal_blue": c_lotus_petal("blue"), "lotus_petal_red": c_lotus_petal("red"),
    "kadamba_ball": c_ball, "parijata_flower": c_pflower, "champak_flower": c_cflower, "hibiscus_flower": c_hflower, "palm_trunk": c_palm_trunk,
    "swatches": c_swatches, "banana_stem": c_banana_stem, "coconut_leaflet": c_coconut_leaflet,
}
CLUMP = {"clump_mango": "mango", "clump_ashoka": "ashoka", "clump_banyan": "banyan", "clump_kadamba": "kadamba",
         "clump_parijata": "parijata_blossom,parijata", "clump_palasha": "palasha", "clump_champak": "champak"}

def down(z):
    h, w = z.shape[:2]
    return z.reshape(h // SS, SS, w // SS, SS, -1).mean((1, 3)).squeeze()

def finish(cv):
    """premultiplied downsample, then bleed colour and normals outward from the cut-out"""
    a = down(cv.a[..., None])
    rgb = down(cv.rgb * cv.a[..., None]) / np.maximum(a, 1e-4)[..., None]
    n = down(cv.n * cv.a[..., None]) / np.maximum(a, 1e-4)[..., None]
    solid = a > .5
    if not solid.all():
        _, (iy, ix) = distance_transform_edt(~solid, return_indices=True)
        fr, fn = rgb[iy, ix], n[iy, ix]
        far = np.stack([gaussian_filter(fr[..., k], 5) for k in range(3)], -1)
        k = smooth(0, .5, a)[..., None]
        rgb = lerp(far, np.where(a[..., None] > .02, rgb, far), k)
        n = lerp(fn, n, k)
    rgb = np.clip(rgb, 0, 1) ** .84                         # lift the greens to measured leaf albedo
    n = n / np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-4)
    return np.concatenate([np.clip(rgb, 0, 1), a[..., None]], -1).astype(F), n.astype(F)

def paint(name):
    c, r, w, h = CELLS[name]
    seed = zlib.crc32(name.encode()) % 100000
    cv = Canvas(w * 256, h * 256)
    if name in CLUMP:
        src = []
        for q in CLUMP[name].split(","):
            c0 = Canvas(CELLS[q][2] * 256, CELLS[q][3] * 256)
            PAINT[q](c0, np.random.default_rng(zlib.crc32(q.encode()) % 100000))
            src.append((c0.rgb, c0.a, c0.n))
        c_clump(name[6:])(cv, np.random.default_rng(seed), src)
    else:
        PAINT[name](cv, np.random.default_rng(seed))
    col, nrm = finish(cv)
    return name, col[::-1], nrm[::-1]          # flip to image rows

def bark():
    n = 1024
    gy, gx = np.mgrid[0:n, 0:n].astype(F) / n
    w1, w2 = fbm(n, 1.6, 11, lo=2), fbm(n, 1.6, 12, lo=2)
    rng = np.random.default_rng(3)

    def plates(K, sy, warp, w):
        """periodic, vertically stretched cellular ridges with a domain warp"""
        P = rng.random((K, 2))
        px, py = (gx + warp * w1) % 1.0, (gy + warp * 2.0 * w2) % 1.0
        T = np.concatenate([(P + [i, j]) * [1.0, sy] for i in (-1, 0, 1) for j in (-1, 0, 1)])
        d, _ = cKDTree(T).query(np.stack([px.ravel(), (py * sy).ravel()], -1), k=2)
        return smooth(0, w, (d[:, 1] - d[:, 0]).reshape(n, n).astype(F))
    big, small = plates(260, .22, .020, .020), plates(1500, .20, .012, .010)
    fibre = fbm(n, .85, 13, (.12, 1), 6)               # vertical grain
    grain = fbm(n, .55, 14, (.5, 1), 40)
    blot = fbm(n, 1.5, 15, lo=2)
    h = big * .62 + small * .20 + .16 * fibre + .05 * grain
    c = lerp(C(86, 73, 60), C(164, 147, 126), np.clip(.08 + big * .50 + small * .16 + .20 * fibre + .08 * grain + .05 * blot, 0, 1)[..., None])
    c = lerp(c, C(160, 153, 140), (smooth(.2, 1.3, blot) * big * .30)[..., None])
    c = lerp(c, C(104, 108, 78), (smooth(.4, 1.3, w2) * big * .20)[..., None])        # faint lichen
    gx_ = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * .5
    gy_ = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * .5
    s = 9.0
    N = np.stack([-gx_ * s, gy_ * s, np.ones_like(h)], -1)          # rows run downward, +Y is up
    N /= np.linalg.norm(N, axis=-1, keepdims=True)
    return c, N


def u8(x):
    return (np.clip(x, 0, 1) * 255 + .5).astype(np.uint8)

def main():
    from concurrent.futures import ProcessPoolExecutor
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="")
    ap.add_argument("--preview", default="")
    ap.add_argument("--jobs", type=int, default=max(1, (os.cpu_count() or 4) - 6))
    ap.add_argument("--size", type=int, default=ATLAS)
    a = ap.parse_args()
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "public", "textures")
    names = [x for x in a.only.split(",") if x] or list(CELLS)
    if a.preview:
        os.makedirs(a.preview, exist_ok=True)
    color = np.zeros((ATLAS, ATLAS, 4), F)
    normal = np.zeros((ATLAS, ATLAS, 3), F); normal[..., 2] = 1
    heavy = sorted(names, key=lambda n: -(n in CLUMP) * 9 - CELLS[n][2] * CELLS[n][3])
    with ProcessPoolExecutor(min(a.jobs, len(names))) as ex:
        for name, col, nrm in ex.map(paint, heavy):
            c, r, w, h = CELLS[name]
            y, x = int(r * 256), int(c * 256)
            color[y:y + col.shape[0], x:x + col.shape[1]] = col
            normal[y:y + col.shape[0], x:x + col.shape[1]] = nrm
            print(f"{name:20s} coverage {col[..., 3].mean():.2f}", flush=True)
            if a.preview:
                bg = np.array([.80, .83, .86], F)
                Image.fromarray(u8(np.concatenate([lerp(bg, col[..., :3], col[..., 3:]), nrm * .5 + .5], 1))).save(os.path.join(a.preview, name + ".png"))
    if a.only:
        return
    ci = Image.fromarray(u8(color), "RGBA"); ni = Image.fromarray(u8(normal * .5 + .5), "RGB")
    if a.size != ATLAS:
        ci, ni = ci.resize((a.size,) * 2, Image.BOX), ni.resize((a.size,) * 2, Image.BOX)
    ci.save(os.path.join(root, "foliage_color.webp"), quality=88, method=5, exact=True)
    ni.save(os.path.join(root, "foliage_normal.webp"), quality=86, method=5)
    c, n = bark()
    Image.fromarray(u8(c)).save(os.path.join(root, "bark_color.webp"), quality=90, method=6)
    Image.fromarray(u8(n * .5 + .5)).save(os.path.join(root, "bark_normal.webp"), quality=92, method=6)
    for f in ("foliage_color", "foliage_normal", "bark_color", "bark_normal"):
        p = os.path.join(root, f + ".webp")
        print(f, Image.open(p).size, os.path.getsize(p) // 1024, "KB")

if __name__ == "__main__":
    main()
