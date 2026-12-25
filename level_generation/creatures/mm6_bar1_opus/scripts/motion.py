"""motion.py <glb> [clips...]: the three measurements of opus_wave/motion_trace (energy.py, arm_spin.py, cloth_motion.py) and arm_in_body.py of opus_wave/attack_review for this model, on a finished or clay GLB, for every clip.
energy: top hand speed in heights of the head per second, way of hips and feet. spin: turn of the upper arm about its own axis against its swing, worst frame. cloth: movement against its own bone per 1/30 s, share of points that turn back, and how long it moves on after the body has stopped."""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent))
from fk import G, np
u = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9); g = G('mm6_bar1', sys.argv[1]); only = sys.argv[2:]; j = g.j; un = lambda M: M[..., :3, :3] / np.linalg.norm(M[..., :3, :3], axis=-2, keepdims=True)
sk = j['skins'][0]; ib = g.acc(sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float); nm = [g.n[k]['name'] for k in sk['joints']]; main = next((m for m in j['meshes'] if (m.get('extras') or {}).get('openyamm_lods')), j['meshes'][0]); V, JJ, WW, F = [], [], [], []; o = 0
for p in main['primitives']: a = p['attributes']; V.append(g.acc(a['POSITION'])); JJ.append(g.acc(a['JOINTS_0'])); WW.append(g.acc(a['WEIGHTS_0'])); F.append(g.acc(p['indices']).reshape(-1, 3).astype(int) + o); o += len(V[-1])
V, JJ, WW, F = np.concatenate(V).astype(float), np.concatenate(JJ).astype(int), np.concatenate(WW).astype(float), np.concatenate(F); WW /= WW.sum(1, keepdims=True); own = np.array(nm)[JJ[np.arange(len(V)), WW.argmax(1)]]; H1 = np.c_[V, np.ones(len(V))]
CL = {'front/back scale pieces': ('Flap', 'B_Pelvis'), 'hair': ('Hair', 'B_Head'), 'scabbard and sheath': (('Scabbard', 'Sheath'), 'B_Pelvis')}
from scipy.spatial import cKDTree
for A in j['animations']:
    c = A['name']
    if only and c not in only: continue
    t, W = g.world(c)
    if len(t) < 5: continue
    gr = np.arange(0, t[-1] + 1e-4, 1 / 30); ix = [int(np.abs(t - x).argmin()) for x in gr]; W = {k: v[ix] for k, v in W.items() if k}; n = len(gr); pos = lambda k: W[k][:, :3, 3]; Hh = pos('B_Head')[0, 1]; sp = lambda x: np.r_[0, np.linalg.norm(np.diff(x, axis=0), axis=1)] * 30
    hv = {s: sp(pos(f'B_{s}_Hand')) / Hh for s in 'LR'}; print(f"== {c} {t[-1]:.2f}s | hand L {hv['L'].max():.1f} at {gr[hv['L'].argmax()]:.2f}, R {hv['R'].max():.1f} at {gr[hv['R'].argmax()]:.2f} heights/s | hips way {np.linalg.norm(np.ptp(pos('B_Pelvis')[:, [0, 2]], axis=0)) / Hh * 100:.0f}% drop {np.ptp(pos('B_Pelvis')[:, 1]) / Hh * 100:.0f}% | step {max(np.linalg.norm(np.ptp(pos(f'B_{s}_Foot')[:, [0, 2]], axis=0)) for s in 'LR') / Hh * 100:.0f}%")
    for s in 'RL':
        ax = u(pos(f'B_{s}_Forearm') - pos(f'B_{s}_UpperArm')); R = un(W[f'B_{s}_UpperArm']); D = np.einsum('nij,nkj->nik', R[1:], R[:-1]); w = np.stack([D[:, 2, 1] - D[:, 1, 2], D[:, 0, 2] - D[:, 2, 0], D[:, 1, 0] - D[:, 0, 1]], 1); an = np.degrees(np.arccos(np.clip((np.trace(D, axis1=1, axis2=2) - 1) / 2, -1, 1))); q = (u(w) * ax[:-1]).sum(1); spn = np.abs(an * q); sw = an * np.sqrt(np.maximum(0, 1 - q * q)); k = spn.argmax(); bad = np.nonzero((spn > 12) & (spn > sw))[0] + 1
        print(f'   upper arm {s}: most spin {spn[k]:.0f} deg/frame at frame {k + 1} with swing {sw[k]:.0f}; more spin than swing (over 12) in frames {bad.tolist()}')
    J = np.stack([W[x] @ ib[k] for k, x in enumerate(nm)], 1); X = np.stack([np.einsum('vk,vkij,vj->vi', WW, J[f][JJ], H1)[:, :3] for f in range(n)])
    body = np.maximum.reduce([sp(pos(k)) for k in ('B_Pelvis', 'B_Head', 'B_R_Calf', 'B_L_Calf')]) / 30 * 1000; stop = np.nonzero(body > 6)[0]; stop = stop[-1] if len(stop) else 0
    for lab, (key, b) in CL.items():
        s = np.array([any(x in q for x in ([key] if isinstance(key, str) else key)) for q in own]); L = np.einsum('fji,fvj->fvi', un(W[b]), X[:, s] - W[b][:, None, :3, 3]) * 1000; d = np.diff(L, axis=0); v = np.linalg.norm(d, axis=2); dot = (d[1:] * d[:-1]).sum(2); rev = ((dot < -.3 * v[1:] * v[:-1]) & (np.minimum(v[1:], v[:-1]) > 4)).mean(1) * 100; p95 = np.percentile(v, 95, axis=1); mv = np.nonzero(p95 > 6)[0]
        print(f'   {lab}: {s.sum()} points, 95% move {p95.max():.0f} mm/frame at {p95.argmax() + 1}; turning back at most {rev.max():.0f}% of the points at frame {rev.argmax() + 1}, frames over 25%: {(np.nonzero(rev > 25)[0] + 1).tolist()}; body stops at frame {stop}, cloth at {mv[-1] + 1 if len(mv) else 0}')
    tor = np.isin(own, ('B_Spine', 'B_Spine1', 'B_Spine2', 'B_Pelvis')); tf = F[tor[F].all(1)]; o = []
    for S in 'RL':
        sh, el, ha = pos(f'B_{S}_UpperArm'), pos(f'B_{S}_Forearm'), pos(f'B_{S}_Hand'); am = np.isin(own, [f'B_{S}_{q}' for q in ('Forearm', 'ForearmTwist', 'Hand')]) | np.char.startswith(own, f'B_{S}_Finger'); wo = (0, 0)
        for f in range(n):
            tr = X[f][tf]; cen = tr.mean(1); nn = np.cross(tr[:, 1] - tr[:, 0], tr[:, 2] - tr[:, 0]); nn = u(nn); d, i = cKDTree(cen).query(X[f][am]); sg = ((X[f][am] - cen[i]) * nn[i]).sum(1); q = (-sg[(sg < 0) & (d < .06)]).max(initial=0) * 1000; wo = max(wo, (q, f))
        hd = np.isin(own, ('B_Head',)); cl = min((cKDTree(X[f][hd]).query(X[f][am])[0].min(), f) for f in range(n)); o.append(f'{S}: forearm/hand in trunk {wo[0]:.0f} mm at {wo[1]}, off the head {cl[0] * 100:.0f} cm at {cl[1]}, elbow under its shoulder at least {(sh - el)[:, 1].min() * 100:.0f} cm')
    print('   arm ' + ' | '.join(o))
