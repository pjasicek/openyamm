"""Speed of the visible hanging parts (skirt, tunic, beard, hair tail) per 1/30 s against their body part, on the finished GLB (after opus_wave/motion_trace/cloth_motion.py). clothmove.py [glb] [-v]
Jiggle = the part moves on, or turns back, while the body part under it is nearly still. 'still' frames: the reference moves less than 4 mm and turns less than 1 degree per frame."""
import sys, numpy as np
from pathlib import Path
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P.parent / 'opus_wave/motion_trace')); from fk import G
a = [x for x in sys.argv[1:] if x != '-v']; g = G('mm6_dwa1', a[0] if a else str(P / 'ready/mm6_dwa1.glb')); j = g.j; sk = j['skins'][0]; ib = g.acc(sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float); nm = [g.n[k]['name'] for k in sk['joints']]
m = next(x for x in j['meshes'] if x['name'] == 'Dwarf'); A = [[g.acc(p['attributes'][k]) for k in ('POSITION', 'JOINTS_0', 'WEIGHTS_0')] for p in m['primitives']]; V, J, W = (np.concatenate(x) for x in zip(*A)); W = W / W.sum(1, keepdims=True); dom = np.array(nm)[J[np.arange(len(V)), W.argmax(1)]]; H = np.c_[V, np.ones(len(V))]
SETS = (('skirt', 'Skirt', 'B_Pelvis'), ('beard', 'Beard', 'B_Head'), ('tail', 'HairTail', 'B_Head'), ('tunic', ('B_Spine', 'B_Spine1'), 'B_Spine1'))
for c in ('Standing', 'Walk2', 'Run2', 'Sprint', 'Attack', 'Hit', 'Fidget', 'Death'):
    t, M = g.world(c); Q = np.stack([M[n] @ ib[k] for k, n in enumerate(nm)], 1); X = np.stack([np.einsum('vk,vkij,vj->vi', W, Q[f][J.astype(int)], H)[:, :3] for f in range(len(t))])
    for lab, pre, base in SETS:
        s = np.isin(dom, pre) if isinstance(pre, tuple) else np.char.startswith(dom, pre); B = M[base]; R = B[:, :3, :3]; L = np.einsum('fji,fvj->fvi', R, X[:, s] - B[:, None, :3, 3]) * 1000; d = np.diff(L, axis=0); sp = np.linalg.norm(d, axis=2); dot = (d[1:] * d[:-1]).sum(2); rev = np.r_[0, ((dot < -.3 * sp[1:] * sp[:-1]) & (np.minimum(sp[1:], sp[:-1]) > 3)).mean(1) * 100]
        bm = np.linalg.norm(np.diff(B[:, :3, 3], axis=0), axis=1) * 1000; D = np.einsum('fij,fkj->fik', R[1:], R[:-1]); bt = np.degrees(np.arccos(np.clip((np.trace(D, axis1=1, axis2=2) - 1) / 2, -1, 1))); p95 = np.percentile(sp, 95, axis=1); still = (bm < 4) & (bt < 1); ac = np.linalg.norm(np.diff(d, axis=0), axis=2); 
        print(f'{c:9}{lab:6} 95% of points, mm/frame: max {p95.max():5.1f} at {t[p95.argmax() + 1]:.2f} | body still in {still.sum():2d} frames, then max {p95[still].max() if still.any() else 0:5.1f} at {t[1:][still][p95[still].argmax()] if still.any() else 0:.2f} | turning back: max {rev.max():3.0f} % at {t[rev.argmax() + 1]:.2f}, frames over 25 %: {[round(float(x), 2) for x in t[1:][rev > 25]]}')
        if '-v' in sys.argv: print('   ', ' '.join(f'{t[i + 1]:.2f}:{p95[i]:.0f}/{bm[i]:.0f}/{rev[i]:.0f}' for i in range(len(p95))))
