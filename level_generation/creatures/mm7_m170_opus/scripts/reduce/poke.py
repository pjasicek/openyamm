"""poke.py <config.json> <before.glb> <new.glb> <level 0|1> [size] [step]: does an inner part come through the cloth? Both LOD0s share one atlas, so a triangle's part is read from the texture coordinates. Every <step>th frame of all clips, 12 directions:
a pixel counts that shows a lining or skin where LOD0 shows the cloth over it, and none of that inner part within 3 pixels. Prints pixels by part and clip, and the worst frames; the same for the installed level for comparison."""
import json, sys, numpy as np
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from scipy.ndimage import maximum_filter
from scipy.spatial import cKDTree
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H)); import rd
cfg = json.loads(Path(sys.argv[1]).read_text()); rig = rd.Rig(cfg, sys.argv[2]); level = int(sys.argv[4]); size = int(sys.argv[5]) if len(sys.argv) > 5 else 550; step = int(sys.argv[6]) if len(sys.argv) > 6 else 3
K0 = np.concatenate([np.concatenate([rig.X[rig.F[rig.prim == k]], .2 * rig.UV[k][rig.FO[rig.prim == k]] + 10 * k], 2) for k in range(len(rig.UV))]).reshape(-1, 5); I0 = np.repeat(np.arange(len(rig.F)), 3); names = list(dict.fromkeys(rig.L.tolist())); own = np.array([names.index(x) for x in rig.L]); tree = cKDTree(K0); COVER = {names.index(p): [names.index(k)] for k, v in cfg['lining_parts'].items() for p in v}; COVER.update({names.index(x): [names.index(y) for y in names if y in cfg['cover']] for x in names if x in ('Skin', 'Hand.L', 'Hand.R', 'plug', 'eyes', 'Hair')})
def load(path):
    g = rd.Glb(path); node = next(n for n in g.d['nodes'] if n.get('name') == cfg['node'] and 'mesh' in n); m = g.d['meshes'][node['mesh']]; m = g.d['meshes'][m['extras']['openyamm_lods'][level - 1]] if level else m; X, F, J, W, L = [], [], [], [], []; o = 0
    for p in m['primitives']:
        q = p['attributes']; x = g.acc(q['POSITION']); f = g.acc(p['indices']).reshape(-1, 3).astype(int); w = np.concatenate([g.acc(q[s]).astype(float) for s in ('WEIGHTS_0', 'WEIGHTS_1') if s in q], 1); j = np.concatenate([g.acc(q[s]).astype(int) for s in ('JOINTS_0', 'JOINTS_1') if s in q], 1); w /= w.sum(1, keepdims=True); r = np.argsort(-w, 1)[:, :8]
        k = next(i for i, z in enumerate(g.d['meshes'][node['mesh']]['primitives']) if z['material'] == p['material']); u = g.acc(q['TEXCOORD_0']).astype(float)[f]; e = np.cross(x[f][:, 1] - x[f][:, 0], x[f][:, 2] - x[f][:, 0]); d, i = tree.query(np.concatenate([x[f], .2 * u + 10 * k], 2).reshape(-1, 5), k=6); c = own[I0[i]].reshape(len(f), 18); d = d.reshape(len(f), 18); v = np.stack([np.where(c == q, np.exp(-d / .004), 0).sum(1) for q in range(len(names))], 1); L.append(v.argmax(1)); X.append(x); F.append(f + o); J.append(np.take_along_axis(j, r, 1)); W.append(np.take_along_axis(w, r, 1)); o += len(x)
    c = max(w.shape[1] for w in W); pad = lambda a: np.pad(a, ((0, 0), (0, c - a.shape[1]))); return np.concatenate(X), np.concatenate(F), np.concatenate([pad(j) for j in J]), np.concatenate([pad(w) for w in W]), np.concatenate(L)
new, old = load(sys.argv[3]), load(sys.argv[2]); d = rig.g.d; jobs = []
for c in d['animations']: n = int(round(max(d['accessors'][s['input']]['max'][0] for s in c['samplers']) * 30)) + 1; jobs += [(c['name'], k / 30) for k in range(0, n, step)]
def one(job):
    p0 = rig.pose(rig.X, rig.J, rig.W, *job); lo, hi = p0.min(0), p0.max(0); mid = (lo + hi) / 2; s = size / np.linalg.norm(hi - lo); h = int(size * 1.2); out = [Counter(), Counter()]; spots = []
    for a in range(12):
        e = np.radians((5, 25, 50)[a % 3]); a = np.pi / 6 * a; v = np.array([np.sin(a) * np.cos(e), np.sin(e), np.cos(a) * np.cos(e)]); u = np.cross([0, 1, 0], v); u /= np.linalg.norm(u); w = np.cross(v, u); scr = lambda p: np.c_[(p - mid) @ u * s + h / 2, -((p - mid) @ w) * s + h / 2, -((p - mid) @ v) * s]
        i = rd.raster(scr(p0), rig.F, h, h)[1]; base = np.where(i >= 0, own[i], -1).reshape(h, h)
        for z, (X, F, J, W, L) in enumerate((new, old)):
            i = rd.raster(scr(rig.pose(X, J, W, *job)), F, h, h)[1]; q = np.where(i >= 0, L[i], -1).reshape(h, h)
            for k in np.unique(q[q != base]):
                if k < 0: continue
                if k not in COVER: continue
                m = (q == k) & np.isin(base, COVER[k]) & ~maximum_filter(base == k, 7)
                if m.any():
                    out[z][names[k], job[0]] += int(m.sum())
                    if z == 0: y, x = np.argwhere(m)[0]; spots.append((int(m.sum()), names[k], job, round(np.degrees(a)), i.reshape(h, h)[y, x]))
    return out, spots
tot = [Counter(), Counter()]; spots = []
with ThreadPoolExecutor(6) as ex:
    for o, s in ex.map(one, jobs): tot[0] += o[0]; tot[1] += o[1]; spots += s
for z, n in ((0, 'new'), (1, 'installed')):
    by = Counter()
    for (k, c), v in tot[z].items(): by[k] += v
    print(n, 'level', level, 'pixels', sum(by.values()), dict(by.most_common(14)))
for n, k, job, a, f in sorted(spots, key=lambda x: -x[0])[:6] + sorted([x for x in spots if x[2][0] not in ('Death', 'Dead')], key=lambda x: -x[0])[:8]: print(' ', n, k, job[0], round(job[1], 2), 'side', a, 'at rest', new[0][new[1][f]].mean(0).round(3).tolist())
