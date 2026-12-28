"""Exact depth of one group of bones in another on keys and half keys (true triangles, igl; the engine's blend between keys): pairs.py [name...] -> work/pairs.txt. Depth in mm, + = apart, - = inside. Names: hand ankle blade arm hilt."""
import sys, subprocess, numpy as np
from rig import *
PR = dict(hand=[('Finger.Index3.L', 'Finger.Thumb3.L Finger.Thumb2.L'), ('Finger.Index2.L', 'Finger.Thumb3.L Finger.Thumb2.L'), ('Finger.Middle3.L', 'Finger.Thumb3.L Finger.Thumb2.L'), ('Finger.Middle2.L', 'Finger.Thumb3.L Finger.Thumb2.L'), ('Finger.Index3.L', 'Meta.Index.L Meta.Middle.L Meta.Thumb.L Finger.Thumb1.L Carpus.thumb.L Carpus.mid.L'), ('Finger.Index3.L', 'Finger.Middle3.L Finger.Middle2.L')],
          ankle=[('Foot.heel.L', 'Fibula.L'), ('Foot.heel.L', 'Tibia.L'), ('Foot.heel.R', 'Fibula.R'), ('Foot.heel.R', 'Tibia.R'), ('Foot.talus.L', 'Fibula.L'), ('Foot.talus.R', 'Fibula.R')],
          blade=[('Scapula.R', 'RIBS'), ('Scapula.L', 'RIBS')], arm=[('Humerus.R', 'RIBS'), ('Humerus.L', 'RIBS'), ('Ulna.R', 'RIBS'), ('Radius.R', 'RIBS')])
ON = dict(hand=('Hit', 'Sprint', 'Running', 'Walking', 'Fidget', 'Death', 'Attack'), ankle=('Death', 'Sprint', 'Running', 'Walking', 'Attack'), blade=('Death', 'Hit', 'Fidget', 'Attack', 'Sprint'), arm=('Death', 'Attack', 'Hit')); TMP = P / 'work/tmp/pairs_poses.npz'
import os; TMP = Path(os.environ.get("PAIRS_TMP", TMP)); ONLY = os.environ.get("PAIRS_CLIPS"); ON = {k: tuple(ONLY.split(",")) for k in ON} if ONLY else ON
want = [a for a in sys.argv[1:] if a in PR] or list(PR)
if 'igl' not in sys.argv:
    import clips, export, between
    ks = sorted({k for w in want for k in ON[w]}); C_ = clips.clips(ks); o = {}
    for k in ks: o[k + '|R'], o[k + '|p'] = between.both(*export.full(k, C_[k]))
    np.savez(TMP, **o); sys.exit(subprocess.run([str(P.parent / 'claude_shared/partuv_venv/bin/python'), '-W', 'ignore', __file__, 'igl', *want]).returncode)
import igl
from concurrent.futures import ThreadPoolExecutor
POSE = np.load(TMP); parts, names = body(); PT = {n: (v, np.asarray(f), j) for (v, f, m, j, c), n in zip(parts, names)}; RB = [n for n in PT if np.ndim(PT[n][2]) == 0 and PT[n][2] == JI['Spine2']]
def cloud(v, f, d):
    a, b, c = (v[f[:, i]] for i in range(3)); ar = np.linalg.norm(np.cross(b - a, c - a), axis=1) / 2; g = np.random.default_rng(2); n = int(np.clip(ar.sum() / d ** 2, 500, 40000)); t = g.choice(len(f), n, p=ar / ar.sum()); r = g.random((n, 2)); s = np.sqrt(r[:, :1]); return np.vstack([v, a[t] * (1 - s) + b[t] * s * (1 - r[:, 1:]) + c[t] * s * r[:, 1:]])
def merge(ns): o = np.cumsum([0] + [len(PT[n][0]) for n in ns]); return np.vstack([PT[n][0] for n in ns]), np.vstack([PT[n][1] + k for n, k in zip(ns, o)]).astype(np.int64)
def depth(k, a, bs):
    """both ways: points of a in every b, points of b in a"""
    R, p = POSE[k + '|R'], POSE[k + '|p']; va, fa, ja = PT[a]; ca = cloud(va, fa, .0007); out = np.full(len(R), 1e3)
    J_ = {}
    for b in bs: J_.setdefault(PT[b][2], []).append(b)
    for jb, ns in J_.items():
        vb, fb = merge(ns); cb = cloud(vb, fb, .0012 if len(ns) > 5 else .0007); cb = cb[np.linalg.norm(cb - va.mean(0), axis=1) < .25]
        for i in range(len(R)):
            A = R[i, jb].T @ R[i, ja]; t = R[i, jb].T @ (p[i, ja] - p[i, jb]) + JX[jb] - A @ JX[ja]; x = ca @ A.T + t; y = (cb - t) @ A; near = lambda x, v: x[(np.abs(x - np.clip(x, v.min(0), v.max(0))).max(1) < .004)]
            for q, v, f in ((near(x, vb), vb, fb), (near(y, va), va, fa.astype(np.int64))):
                if len(q): out[i] = min(out[i], igl.signed_distance(q, v, f, igl.SIGNED_DISTANCE_TYPE_FAST_WINDING_NUMBER)[0].min() * 1000)
    return out
jobs = [(w, k, a, RB if b == 'RIBS' else [x for x in b.split() if x in PT]) for w in want for a, b in PR[w] for k in ON[w]]; L = []
with ThreadPoolExecutor(6) as ex:
    for (w, k, a, bs), d in zip(jobs, ex.map(lambda q: depth(*q[1:]), jobs)):
        i = int(d.argmin()); bad = np.flatnonzero(d < 0) / 2; L.append(f'{w:6s}{k:8s} {a:16s} x {"ribs" if len(bs) > 5 and a[0] in "SHUR" else " ".join(bs)[:44]:44s} least {min(d[i], 99):6.2f} at {i / 2:g}' + (f' | inside {len(bad)}: {bad[0]:g}..{bad[-1]:g}' if len(bad) else '')); print(L[-1], flush=True)
(P / f'work/pairs{"" if len(want) == len(PR) else "_" + "_".join(want)}.txt').write_text('\n'.join(L))
