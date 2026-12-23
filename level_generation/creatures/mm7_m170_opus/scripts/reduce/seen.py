"""seen.py <config.json> <source.glb> [size] [step]: which LOD0 triangles are ever drawn in front: every <step>th frame of every clip, 46 directions, orthographic, back faces culled as in the game.
Writes work/reduce/rd/seen.npy (pixels per triangle, summed) in the order of rd.Rig."""
import json, sys, time, numpy as np
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H)); import rd
cfg = json.loads(Path(sys.argv[1]).read_text()); rig = rd.Rig(cfg, sys.argv[2]); size = int(sys.argv[3]) if len(sys.argv) > 3 else 700; step = int(sys.argv[4]) if len(sys.argv) > 4 else 2; t0 = time.time()
D = [(e, a) for e, n in ((-45, 8), (-15, 12), (10, 12), (40, 8), (70, 6)) for a in np.arange(n) * 2 * np.pi / n + e]; X = rig.X; tot = np.zeros(len(rig.F), np.int64); d = rig.g.d; jobs = []
for c in d['animations']:
    end = max(d['accessors'][s['input']]['max'][0] for s in c['samplers']); n = int(round(end * 30)) + 1; jobs += [(c['name'], k / 30) for k in range(0, n, step)]
def one(job):
    p = rig.pose(X, rig.J, rig.W, *job); lo, hi = p.min(0), p.max(0); mid = (lo + hi) / 2; r = np.linalg.norm(p - mid, axis=1).max(); s = size / (2 * r); out = np.zeros(len(rig.F), np.int64)
    for e, a in D:
        e = np.radians(e); v = np.array([np.sin(a) * np.cos(e), np.sin(e), np.cos(a) * np.cos(e)]); u = np.cross([0, 1, 0], v); u /= np.linalg.norm(u); w = np.cross(v, u); q = p - mid; h = size + 4; i = rd.raster(np.c_[q @ u * s + h / 2, -(q @ w) * s + h / 2, -(q @ v) * s], rig.F, h, h)[1]; out += np.bincount(i[i >= 0], minlength=len(out))
    return out
with ThreadPoolExecutor(6) as ex:
    for o in ex.map(one, jobs): tot += o
np.save(Path(cfg['project']) / 'work/reduce/rd/seen.npy', tot); print(len(jobs), 'frames', len(D), 'directions', f'{time.time() - t0:.0f} s')
for x in dict.fromkeys(rig.L.tolist()): m = rig.L == x; print(f'{x}:{int((tot[m] == 0).sum())}/{m.sum()}', end='  ')
print('\nnever seen', int((tot == 0).sum()), 'of', len(tot))
