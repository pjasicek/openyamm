"""Step 2b: samples donor clips straight from the library GLBs at 30 fps as world matrices in Blender axes (z up, facing -y), without Blender -> work/donors/<key>.npz (R, p, R0, p0, names, parent, t).
work/donors.txt says which key is which clip: "<key> <glb under anim_library/> <clip>" per line (names stay out of git). Keys only on the command line: just those. Run with claude_shared/gltf_venv."""
import sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve(); P = HERE.parents[1]; ROOT = HERE.parents[4]; ONLY = sys.argv[1:]; sys.argv = sys.argv[:1]; sys.path.insert(0, str(ROOT / 'level_generation/creatures/mm6_gua_rebuild_claude/scripts'))
from pygltflib import GLTF2
from scipy.spatial.transform import Rotation as Ro
import clips_mm9 as cm
C = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0.]]); L = [l.split(None, 2) for l in (P / 'work/donors.txt').read_text().splitlines() if l.strip() and l[0] != '#']; (P / 'work/donors').mkdir(exist_ok=True); files = {}
for key, path, clip in L:
    if ONLY and key not in ONLY: continue
    g = files.setdefault(path, GLTF2().load(str(ROOT / 'anim_library' / path))); N = g.nodes; par = {c: i for i, n in enumerate(N) for c in n.children or []}; js = list(g.skins[0].joints); clip = clip.strip(); a = [a for a in g.animations if a.name == clip]
    if not a: print(key, 'missing', clip, [x.name for x in g.animations]); continue
    a = a[0]; ib = cm.read(g, g.skins[0].inverseBindMatrices).reshape(-1, 4, 4).transpose(0, 2, 1); bind = np.linalg.inv(ib); ch = {(c.target.node, c.target.path): (cm.read(g, a.samplers[c.sampler].input)[:, 0], cm.read(g, a.samplers[c.sampler].output)) for c in a.channels}
    dur = max(t[-1] for t, _ in ch.values()); n = max(2, round(dur * 30) + 1); tq = np.linspace(0, dur, n); Rw, pw = {}, {}
    def world(j):
        if j in Rw: return
        nd = N[j]; t = np.repeat(np.array(nd.translation or [0, 0, 0.])[None], n, 0); q = np.repeat(np.array(nd.rotation or [0, 0, 0, 1.])[None], n, 0)
        if (j, 'translation') in ch: k, v = ch[(j, 'translation')]; t = cm.pchip(k, v, tq)
        if (j, 'rotation') in ch: k, v = ch[(j, 'rotation')]; q = cm.qnorm(cm.pchip(k, cm.quat_continuous(v), tq))
        r = Ro.from_quat(q).as_matrix(); p = par.get(j)
        if p is not None: world(p); Rw[j] = Rw[p] @ r; pw[j] = pw[p] + np.einsum('nij,nj->ni', Rw[p], t)
        else: Rw[j] = r; pw[j] = t
    for j in js: world(j)
    np.savez_compressed(P / f'work/donors/{key}.npz', R=np.stack([C @ Rw[j] for j in js], 1), p=np.stack([pw[j] @ C.T for j in js], 1), R0=np.einsum('ij,njk->nik', C, bind[:, :3, :3]), p0=bind[:, :3, 3] @ C.T, names=np.array([N[j].name for j in js]), parent=np.array([js.index(par[j]) if par.get(j) in js else -1 for j in js]), t=tq); print(key, round(dur, 3), 's')
