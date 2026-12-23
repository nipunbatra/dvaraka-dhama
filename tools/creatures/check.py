"""Sanity check of the built figures: python check.py [dir]. Bounds, surface area and deviation of every LOD against LOD0."""
import glob, os, sys
import numpy as np
from scipy.spatial import cKDTree
from build import OUT


def samples(v, f, n=6000):
    t = v[f]; ar = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) / 2
    r = np.random.default_rng(0); i = r.choice(len(f), n, p=ar / ar.sum()); a = r.random((n, 2)); m = a.sum(1) > 1; a[m] = 1 - a[m]
    return t[i, 0] + (t[i, 1] - t[i, 0]) * a[:, :1] + (t[i, 2] - t[i, 0]) * a[:, 1:], ar.sum()


bad = 0
for p in sorted(glob.glob(os.path.join(sys.argv[1] if len(sys.argv) > 1 else OUT, '*.npz'))):
    d = np.load(p); s0, a0 = samples(d['v0'], d['f0']); b0 = np.ptp(d['v0'], axis=0); D = np.linalg.norm(b0); out = []
    for k in (1, 2):
        s, a = samples(d['v%d' % k], d['f%d' % k]); r = (np.ptp(d['v%d' % k], axis=0) / b0).min()
        q = max(np.percentile(cKDTree(s).query(s0)[0], 95), np.percentile(cKDTree(s0).query(s)[0], 95)) / D
        ok = r > .85 and q < .03 and all(np.isfinite(d[c + str(k)]).all() for c in 'vnctml'); bad += not ok
        out.append('LOD%d %5d tris bounds %.2f area %.2f dev95 %.3f %s' % (k, len(d['f%d' % k]), r, a / a0, q, 'ok ' if ok else 'BAD'))
    print('%-22s' % os.path.basename(p)[:-4], len(d['f0']), ' | '.join(out))
print('failures:', bad)
