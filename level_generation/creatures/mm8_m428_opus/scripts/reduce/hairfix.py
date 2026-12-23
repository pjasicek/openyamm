"""hairfix.py <in.glb> <out.glb> <level> [rounds]: closes the dots that hairdots.py counts. Every dot pixel gives a push along the hair's own normal in the rest pose, fading out over FALL: what lies under the hair moves inward (all layers by the same field, so they keep their order),
the hair outward. Each round tries wide and narrow, strong and weak pushes of the hair, of the dress and of both, and keeps the best. Triangles, UVs, normals and weights stay."""
import sys, numpy as np; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent)); import hairpoke as hp, hairdots as hd; from hairpoke import nn
src, out, l = sys.argv[1:4]; rounds = int(sys.argv[4]) if len(sys.argv) > 4 else 14; hp.l = l; CAP = .016; P = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(P.parent / 'lod_repair_claude/scripts'), str(P.parents[2] / 'tools')]; from splice_lods import compact; from build_actor_lods import write_glb
g, k, F, X, L = hp.prep(src); X0 = X.copy(); ih = np.char.startswith(L, 'Hair'); H = F[ih]; hair = np.zeros(len(X), bool); hair[H.ravel()] = True
def put():
    n = 0
    for p in g.d['meshes'][k]['primitives']: m = g.d['accessors'][p['attributes']['POSITION']]['count']; p['attributes']['POSITION'] = g.add(X[n:n + m], 'VEC3', 5126, True); n += m
def look():
    c, N, w, n = [], [], [], 0
    for clip, s, a, cnt, dot, t, h, d, (V, q, z) in hd.scan(g, k, F, L, (150., 180., 210.)):
        n += cnt; y, x = np.nonzero(dot); A = q[F[t]]; e1, e2, v = A[:, 1] - A[:, 0], A[:, 2] - A[:, 0], np.c_[x, y] - A[:, 0]; de = e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]; u = (v[:, 0] * e2[:, 1] - v[:, 1] * e2[:, 0]) / de; o = (e1[:, 0] * v[:, 1] - e1[:, 1] * v[:, 0]) / de; b = np.c_[1 - u - o, u, o]; c.append((b[..., None] * X[F[t]]).sum(1)); N.append(nn(X[H[h]])); w.append(d)
    return n, (np.concatenate(c), np.concatenate(N), np.concatenate(w)) if n else None
from multiprocessing import get_context; Pool = get_context('fork').Pool; OPT = [(f, m, a) for f in (.012, .025, .045) for m in ('both', 'hair', 'dress') for a in (.7, .3, .15)]
def push(X, R, FALL, mode, gain):
    c, N, w = R; o = np.unique(np.c_[np.round(c / .005), np.round(N * 2)], axis=0, return_inverse=True)[1].ravel(); i = np.array([z[np.argmax(w[z])] for z in np.split(np.argsort(o, kind='stable'), np.cumsum(np.bincount(o))[:-1])]); c, N, w = c[i], N[i], np.minimum(w[i], .012) + .002; f = w * np.exp(-((X[:, None] - c[None]) ** 2).sum(2) / FALL ** 2); j = f.argmax(1); m = f[np.arange(len(X)), j]; mv = N[j] * m[:, None] * gain; mv[m < .0003] = 0
    X = X + mv * np.where(hair, 0. if mode == 'dress' else 1., 0. if mode == 'hair' else -1.)[:, None]; e = X - X0; q = np.linalg.norm(e, axis=1, keepdims=True); return X0 + e * np.minimum(1, CAP / np.maximum(q, 1e-9))
def trial(o):
    global X; X = push(bX, bR, *o); put(); n, R = look(); return n, o, X, R
best, bR = look(); bX = X.copy(); print('LOD' + l, 'start', best, flush=True)
for r in range(rounds):
    if not best: break
    with Pool(9) as pool: T_ = pool.map(trial, OPT)
    n, o, x, R = min(T_, key=lambda t: t[0])
    if n > best * .97: break
    best, bX, bR = n, x, R; print('LOD' + l, 'round', r + 1, 'dot pixels', n, 'push', o, 'moved mm', round(1000 * np.linalg.norm(bX - X0, axis=1).max(), 1), flush=True)
X = bX; put(); q = np.linalg.norm(X - X0, axis=1) * 1000; print('LOD' + l, 'best', best, 'moved vertices', int((q > .01).sum()), 'of', len(X), 'hair max mm', round(q[hair].max(), 1), 'dress max mm', round(q[~hair].max(), 1)); write_glb(Path(out), g.d, bytes(compact(g.d, g.B)))
