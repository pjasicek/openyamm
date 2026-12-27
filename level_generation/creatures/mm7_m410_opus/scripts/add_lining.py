"""add_lining.py <unlined.glb> <out.glb>: inner sides where the game would look through the figure (lead, 2026-12-24): reversed copies of the faces in work/lod/lining_<level>.json, same places, UVs and weights; no vertex moves.
Their normals lean down, so that the inside lies in its own shade. At most 95 faces of the mask in LOD0; every level keeps its cap. work/lod/lining.txt lists what was added."""
import json, os, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P / 'scripts')); from glblib import Glb
g = Glb(sys.argv[1]); M = g.d['meshes']; base = next(m for m in M if m['name'] == 'M410'); W = Path(os.environ.get('LOD_DIR', P / 'work/lod')); CAP = dict(LOD0=12000, LOD1=3900, LOD2=1500, LOD3=840); CAP.update({q.split('=')[0]: int(q.split('=')[1]) for q in filter(None, os.environ.get('LOD_CAP', '').split(','))}); LEAST = dict(LOD0=3, LOD1=3, LOD2=4, LOD3=5); PN = [str(x) for x in np.load(P / 'work/frozen/rig.npz')['parts']]; geo = [np.load(P / f'work/frozen/geo_{w}.npz')['part'] for w in ('Body', 'Head')]; out = []
def seen(lv):
    """faces whose back shows: finer rays over chosen moments (lining.py) and, for a lighter level, every frame of every clip (reduce/sky.py, lining_all_<level>.json), both with the same say"""
    a = json.load(open(W / f'lining_{lv}.json')); f = W / f'lining_all_{lv}.json'
    if not f.exists(): return a
    c = {}; [c.__setitem__((i, k), c.get((i, k), 0) + 5e4 * n / max(sum(x[2] for x in q), 1)) for q in (a, json.load(open(f))) for i, k, n in q]; return [[*q, int(n)] for q, n in sorted(c.items(), key=lambda x: -x[1])]
for lv in CAP:
    m = base if lv == 'LOD0' else M[base['extras']['openyamm_lods'][int(lv[3]) - 1]]; n0 = sum(g.d['accessors'][p['indices']]['count'] // 3 for p in m['primitives']); room = CAP[lv] - n0; pick = [[] for _ in m['primitives']]; tally = {}; rays = 0; left = 0
    for i, k, c in seen(lv):
        part = PN[geo[i][k]] if lv == 'LOD0' else 'any'; fam = part.split('.')[0].split('_')[0].rstrip('0123456789') if lv == 'LOD0' else ('Body' if i == 0 else 'Head')
        if c < LEAST[lv] or room <= 0 or (fam == 'Mask' and tally.get(fam, 0) >= 95): left += c; continue
        pick[i].append(k); room -= 1; rays += c; tally[fam] = tally.get(fam, 0) + 1
    for p, ks in zip(m['primitives'], pick):
        if not ks: continue
        a = p['attributes']; F = g.acc(p['indices']).reshape(-1, 3).astype(int); V = g.acc(a['POSITION']).astype(float); N = g.acc(a['NORMAL']).astype(float); T = F[ks][:, ::-1]; fn = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); fn /= np.maximum(np.linalg.norm(fn, axis=1), 1e-12)[:, None]; n = -N[T]; new = n.copy(); open_ = np.ones(n.shape[:2], bool)
        for s in (1.4, 1., .7, .4, .2, 0.):      # as much downward lean as the face allows
            q = n + np.array([0, -s, 0]); q /= np.maximum(np.linalg.norm(q, axis=2), 1e-9)[..., None]; ok = open_ & (((q * fn[:, None]).sum(2) > .2) | (s == 0)); new[ok] = q[ok]; open_ &= ~ok
        bad = (new * fn[:, None]).sum(2) < .05; new[bad] = np.repeat(fn[:, None], 3, 1)[bad]; key, ix = np.unique(np.c_[T.ravel(), new.reshape(-1, 3).round(3)], axis=0, return_inverse=True); vi = key[:, 0].astype(int); nn = key[:, 1:] / np.linalg.norm(key[:, 1:], axis=1)[:, None]; o = len(V); assert o + len(vi) < 65536
        for k_, j in list(a.items()): c = g.d['accessors'][j]; x = g.acc(j); a[k_] = g.add(np.vstack([x, nn.astype(x.dtype) if k_ == 'NORMAL' else x[vi]]), c['type'], c['componentType'], k_ == 'POSITION')
        p['indices'] = g.add(np.r_[F.ravel(), o + ix.ravel()].reshape(-1, 1), 'SCALAR', 5123)
    out.append(f'{lv}: {n0} + {sum(map(len, pick))} = {n0 + sum(map(len, pick))} triangles, closes {rays} of {rays + left} gap rays; ' + ', '.join(f'{k} {v}' for k, v in sorted(tally.items(), key=lambda t: -t[1])))
sys.path[:0] = [str(P.parent / 'lod_repair_claude/scripts'), str(P.parents[2] / 'tools')]
from splice_lods import compact; from build_actor_lods import write_glb
B = compact(g.d, g.B); write_glb(Path(sys.argv[2]), g.d, bytes(B)); (W / 'lining.txt').write_text('\n'.join(out) + '\n'); print('\n'.join(out)); print('WROTE', sys.argv[2])
