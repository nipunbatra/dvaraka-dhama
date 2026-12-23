"""Build one or more figures: python build.py [--h 0.006] [--out dir] name [name ...]"""
import argparse, os, sys, time
import numpy as np
from sdf import *

ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, 'assets_raw', 'creatures_npz')


def registry():
    import citizens, beasts, birds
    r = {}
    for m in (citizens, beasts, birds):
        r.update(m.FIGURES)
    return r


def samples(v, f, n=5000):
    t = v[f]; ar = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) / 2
    r = np.random.default_rng(0); i = r.choice(len(f), n, p=ar / ar.sum()); a = r.random((n, 2)); m = a.sum(1) > 1; a[m] = 1 - a[m]
    return t[i, 0] + (t[i, 1] - t[i, 0]) * a[:, :1] + (t[i, 2] - t[i, 0]) * a[:, 1:], ar.sum()


def compare(v0, f0, v, f):
    """worst extent ratio and 95th percentile two-way distance (fraction of the diagonal) of a reduced mesh"""
    from scipy.spatial import cKDTree
    if len(f) < 20:
        return 0.0, 1.0
    b0 = np.ptp(v0[f0].reshape(-1, 3), axis=0); r = (np.ptp(v, axis=0) / b0).min(); s0, s = samples(v0, f0)[0], samples(v, f)[0]
    return r, max(np.percentile(cKDTree(s).query(s0)[0], 95), np.percentile(cKDTree(s0).query(s)[0], 95)) / np.linalg.norm(b0)


def reduce_mesh(V, Fc, at, tgt, wt, lk, li):
    """simplify; a result counts only if its shape still matches the source, whatever its triangle count"""
    tries = [(('Prune',), 1.0, .05, 1)] if li == 0 else [(('Prune',), 1.0, .05, 1)] * (li == 1)
    tries += [(('Prune', 'Permissive'), k, err, l) for l in ((1, 0) if lk is not None else (0,)) for k, err in ((1.0, .05), (.3, .05), (.1, .08), (.03, .12))]
    best, score = None, 1e9
    for fl, k, err, l in tries:
        r = simplify(V, Fc, at, tgt, [x * k for x in wt], err, fl, lk if l else None)
        n = len(r[1]); ext, dev = compare(V, Fc, r[0], r[1])
        if n <= 1.08 * tgt and ext > .93 and dev < .018:
            return r, True
        sc = max(0, n / tgt - 1.08) + 12 * max(0, .93 - ext) + 60 * max(0, dev - .018)
        if sc < score:
            best, score = r, sc
    return best, False


def fix_normals(V, I, n, layer):
    """detail normals from the dense mesh are kept unless they disagree with the coarse facets"""
    _, inv = np.unique(np.concatenate([np.round(V * 1e5), layer[:, None]], 1).astype(np.int64), axis=0, return_inverse=True)
    inv = inv.reshape(-1)
    g = vnormals(V, inv[I].astype(np.uint32), inv.max() + 1, I)[inv]
    fn = np.cross(V[I[:, 1]] - V[I[:, 0]], V[I[:, 2]] - V[I[:, 0]]); ar = np.linalg.norm(fn, axis=1, keepdims=True); fn = fn / (ar + 1e-20)
    keep = ar[:, 0] > np.median(ar) * .02
    for _ in range(3):
        worst = np.ones(len(V))
        for k in range(3):
            np.minimum.at(worst, I[keep, k], (n[I[keep, k]] * fn[keep]).sum(1))
        w = step(.30, .02, worst)[:, None]
        n = n * (1 - w) + g * w
        n = A(n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-9))
    return n


def finish(fig, h=None, out=OUT, verbose=True):
    t0 = time.time()
    data = {}
    sc = fig.meta.get('scale', 1.0)
    src = [None] * 3
    if fig.layers:
        V0, F0 = fig.polygonise(h)
        N0 = vnormals(V0, F0); L0 = fig.labels(V0, N0); full = fig.meta.get('full', float(np.ptp(V0, axis=0).max()))

        def surface(g, V, Fc, lab):
            V, Fc, lab, vsrc = split_labels(V, Fc, lab)
            # normals are shared across paint lines but split between layers
            _, inv = np.unique(vsrc * 256 + lab // 16, return_inverse=True)
            N = vnormals(V, inv.reshape(-1)[Fc].astype(np.uint32), len(np.unique(inv)), Fc)[inv.reshape(-1)]
            z = np.linalg.norm(N, axis=1) < .5
            N[z] = [0, 1, 0]
            col, tint, metal = g.shade(V, N, lab)
            limb = g.limb(V, lab // 16) if g.limb else np.zeros((len(V), 4), F)
            return g, V, Fc, lab, vsrc, N, col, tint, metal, limb
        src[0] = surface(fig, V0, F0, L0)
        keep = (fig.lock(V0, L0 // 16, L0 % 16) > 0) if fig.lock else None
        src[1] = surface(fig, V0, F0, absorb(V0, F0, L0, (full * .010) ** 2, keep))
        # the distant model starts from a plainer, slightly closed surface without narrow bands or ornaments
        far = lambda li: (lambda g: (lambda V3, F3: surface(g, V3, F3, absorb(V3, F3, g.labels(V3, vnormals(V3, F3)), *((full * .010) ** 2, None) if li == 1 else ((full * .035) ** 2, None, *fig.meta.get('bands', (full * .020, 3.5))))))(
            *g.polygonise(max(h * 1.5, fig.h * 1.95), iso=full * (.0022 if li == 1 else .0035))))(fig.meta['coarse']() if 'coarse' in fig.meta and li == 2 else fig)
        src[2] = far(2)
        Fc = F0
    else:
        Fc = np.zeros((0, 3), np.uint32)
    t1 = time.time()
    det = fig.detail or (lambda p: np.ones(len(p), F))
    res = []
    for li, target in enumerate(fig.lods):
        ex = [e for e in fig.extra if li in e.get('lods', (0, 1, 2))]
        nx = sum(len(e['f']) for e in ex)
        out_p = []
        if src[li]:
            tgt = max(target - nx, 60)
            size = float(np.ptp(src[0][1], axis=0).max())
            # attribute weights are relative to position error scaled by mesh extent
            k = [1.0, .8, .35][li]
            for attempt in (0, 1):
                g, V, Fl, lab, vsrc, N, col, tint, metal, limb = src[li]
                w = (det(V) if li < 2 else np.ones(len(V), F))[:, None]
                at = np.concatenate([N * w, col * w, tint[:, None] * w, metal[:, None] * w], 1)
                nk = fig.meta.get('nw', .020) * k
                ck = fig.meta.get('cw', .030) * k
                wt = [nk] * 3 + [ck] * 3 + [ck * .5, ck * .8]
                lk = seam_locks(V, vsrc, fig.lock(V, lab // 16, lab % 16) * (1, 2.6, 0)[li]) if fig.lock and li < 2 else None
                (V2, I2, A2, j), ok = reduce_mesh(V, Fl, at, tgt, wt, lk, li)
                if ok or li != 1:
                    break
                src[1] = far(1)
            n2 = N[j] if li == 0 else A2[:, :3] / (np.linalg.norm(A2[:, :3], axis=1, keepdims=True) + 1e-9)
            c2 = col[j]          # colour, tint and metal must come from the same source vertex
            n2 = fix_normals(V2, I2, np.where(np.isfinite(n2), n2, N[j]), lab[j] // 16)
            out_p.append((V2, I2, n2, c2, tint[j], metal[j], limb[j]))
        for e in ex:
            n = e.get('n')
            v = A(e['v']); f = np.asarray(e['f'], np.uint32)
            n = vnormals(v, f) if n is None else A(n)
            z = lambda key, d: A(e[key]) if key in e else np.full(len(v), d, F)
            out_p.append((v, f, n, A(e['color']), z('tint', 0), z('metal', 0), A(e['limb']) if 'limb' in e else np.zeros((len(v), 4), F)))
        off, vs, fs = 0, [], []
        for q in out_p:
            vs.append(q); fs.append(q[1] + off); off += len(q[0])
        cat = [np.concatenate([q[i] for q in vs]) for i in (0, 2, 3, 4, 5, 6)]
        res.append((cat[0], np.concatenate(fs).astype(np.uint32), *cat[1:]))
    if not np.isscalar(sc) or sc != 1.0:
        sc = np.ones(3) * np.asarray(sc)
        un = lambda n: A(n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9))
        res = [(A(v * sc), f, un(n / sc), c, t, m, A(l * [1, 1, sc[1], sc[2]])) for v, f, n, c, t, m, l in res]
    if 'shift' in fig.meta:
        sh = np.asarray(fig.meta['shift'], float)
        res = [(A(v + sh), f, n, c, t, m, A(l + np.where(l[:, 1:2] > 0, [0, 0, sh[1], sh[2]], 0))) for v, f, n, c, t, m, l in res]
    # ambient occlusion against the LOD0 mesh
    OV, OF = res[0][0], res[0][1]
    size = float(np.ptp(OV, axis=0).max())
    for li, (v, f, n, c, t, m, l) in enumerate(res):
        if li == 0:
            ao = AO0 = ambient(v, n, OV, OF, fig.meta.get('ao', size * .22), 128, fig.ground, bias=size * .0020, tri=f)
        else:           # reduced surfaces dip inside the original, so take the occlusion of the nearest matching LOD0 vertices
            from scipy.spatial import cKDTree
            q, ix = cKDTree(OV).query(v, 16)
            wa = np.maximum((res[0][2][ix] * n[:, None]).sum(2), 0) ** 2 / (q + size * .004) + 1e-6
            ao = A((AO0[ix] * wa).sum(1) / wa.sum(1))
            ao = np.maximum(ao, (0, .25, .45)[li])
        ao = np.clip(ao ** .9, .15, 1)
        dead = np.linalg.norm(n, axis=1) < .5
        if dead.any():
            n = n.copy(); n[dead] = [0, 1, 0]
        for key, arr in zip(('v', 'f', 'n', 'c', 't', 'm', 'l', 'ao'), (v, f, n, c, t, m, l, ao)):
            data[f'{key}{li}'] = arr
    os.makedirs(out, exist_ok=True)
    np.savez_compressed(os.path.join(out, fig.name + '.npz'), **data)
    if verbose:
        s = np.ptp(OV, axis=0)
        chk = [compare(OV, OF, r[0], r[1]) for r in res[1:]]
        print(('ok   ' if all(e > .88 and q < .025 for e, q in chk) else 'CHECK') + f" {fig.name:22s} hi {len(Fc):8d}  lods {[len(r[1]) for r in res]}  fit {' '.join('%.2f/%.3f' % q for q in chk)}  size x{s[0]:.2f} y{s[1]:.2f} z{s[2]:.2f} miny {OV[:,1].min():.3f}  {t1 - t0:.1f}+{time.time() - t1:.1f}s", flush=True)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('names', nargs='*')
    ap.add_argument('--h', type=float, default=None, help='scale factor on the voxel size')
    ap.add_argument('--out', default=OUT)
    ap.add_argument('-j', type=int, default=24)
    a = ap.parse_args()
    reg = registry()
    names = a.names or list(reg)
    if len(names) == 1:
        fig = reg[names[0]]()
        finish(fig, fig.h * (a.h or fig.meta.get('voxel', 1)), a.out)
    else:
        import subprocess
        from concurrent.futures import ThreadPoolExecutor
        env = dict(os.environ, OMP_NUM_THREADS='1', VECLIB_MAXIMUM_THREADS='1')

        def run(n):
            r = subprocess.run([sys.executable, __file__, n, '--out', a.out] + (['--h', str(a.h)] if a.h else []), env=env, capture_output=True, text=True)
            print(r.stdout.strip() or (n + ' FAILED\n' + r.stderr[-1500:]), flush=True)
        with ThreadPoolExecutor(a.j) as ex:
            list(ex.map(run, names))
