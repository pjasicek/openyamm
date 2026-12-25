"""motion.py [glb] [cloth|spin|energy ...]: the checks of opus_wave/motion_trace/ on every clip of this model (default work/clay.glb). cloth: speed of every hanging group against its body part, points that turn back, movement 0.2 s after the body stops, snaps. spin: spin of the upper arm and forearm about their own axes against their swing. energy: hand, spear tip and body in the attack and the cast."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/opus_wave/motion_trace')
from fk import G
P = Path(__file__).resolve().parent.parent; a = sys.argv[1:]; glb = next((x for x in a if x.endswith('.glb')), str(P / 'work/clay.glb')); do = [x for x in a if not x.endswith('.glb')] or ['cloth', 'spin', 'energy']; g = G('x', glb); j = g.j; u = lambda v: v / np.linalg.norm(v, axis=-1, keepdims=True)
GR = dict(cape=(('Cape',), 'B_Spine1'), loin=(('Loin',), 'B_Pelvis'), tassel=(('Tassel',), 'Spear'), cords=(('B_Cord',), 'B_Pelvis'))
sk = j['skins'][0]; NAMES = np.array([g.n[k]['name'] for k in sk['joints']]); IB = g.acc(sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float)
node = next(n for n in g.n if 'mesh' in n and 'skin' in n); pr = j['meshes'][node['mesh']]['primitives']; cat = lambda k: np.concatenate([np.asarray(g.acc(p['attributes'][k])) for p in pr]); V = np.c_[cat('POSITION').astype(float), np.ones(sum(len(g.acc(p['attributes']['POSITION'])) for p in pr))]; J = cat('JOINTS_0').astype(int); W = cat('WEIGHTS_0').astype(float); W /= W.sum(1, keepdims=True); dom = NAMES[J[np.arange(len(J)), W.argmax(1)]]
rot = lambda M: M[:, :3, :3] / np.linalg.norm(M[:, :3, :3], axis=1, keepdims=True)
def twist(R, ax):
    out = []
    for A, B, x in zip(R[:-1], R[1:], ax[:-1]): D = B @ A.T; an = np.degrees(np.arccos(np.clip((np.trace(D) - 1) / 2, -1, 1))); w = np.array([D[2, 1] - D[1, 2], D[0, 2] - D[2, 0], D[1, 0] - D[0, 1]]); w = w / (np.linalg.norm(w) + 1e-9); out.append((an * w @ x, an * np.sqrt(max(0, 1 - (w @ x) ** 2))))
    return np.array(out)
def yaw(M): D = M @ M[0].T; return np.degrees(np.unwrap(np.arctan2(D[:, 0, 2] - D[:, 2, 0], D[:, 0, 0] + D[:, 2, 2])))
def lean(M): D = M @ M[0].T; return np.degrees(np.arccos(np.clip(D[:, 1, 1], -1, 1)))
print('joints', len(NAMES), [n for n in NAMES if not n.startswith('B_') or any(k in n for k in ('Loin', 'Cape', 'Tass'))][:60])
for A in j['animations']:
    c = A['name']; t, WN = g.world(c); dt = np.diff(t); JM = np.stack([WN[n] @ IB[k] for k, n in enumerate(NAMES)], 1); loop = c in ('Standing', 'Walk2', 'Jog', 'Sprint', 'Fidget')
    if 'cloth' in do and c != 'Dead':
        for nm, (keys, base) in GR.items():
            s = np.array([any(k in d for k in keys) for d in dom])
            if not s.any(): print('none', nm); continue
            X = np.stack([np.einsum('vk,vkij,vj->vi', W[s], JM[f][J[s]], V[s])[:, :3] for f in range(len(t))]); M = WN[base]; L = np.einsum('fji,fvj->fvi', rot(M), X - M[:, None, :3, 3]) * 1000; d = np.diff(L, axis=0) / (dt[:, None, None] * 30); sp = np.linalg.norm(d, axis=2); dot = (d[1:] * d[:-1]).sum(2); rev = ((dot < -.3 * sp[1:] * sp[:-1]) & (np.minimum(sp[1:], sp[:-1]) > 4)).mean(1) * 100
            wb = np.linalg.norm(np.diff(M[:, :3, 3], axis=0), axis=1) * 1000 / (dt * 30) + np.array([np.degrees(np.arccos(np.clip((np.trace(b @ q.T) - 1) / 2, -1, 1))) for q, b in zip(rot(M)[:-1], rot(M)[1:])]) / (dt * 30) * 5; limbs = max((np.linalg.norm(np.diff(WN[k][:, :3, 3], axis=0), axis=1) * 1000 / (dt * 30) for k in ('B_R_Hand', 'B_L_Hand', 'B_R_Calf', 'B_L_Calf')), key=lambda q: q.max())
            p95 = np.percentile(sp, 95, axis=1); calm = np.array([wb[max(0, i - 6):i + 1].max() < 6 and limbs[max(0, i - 6):i + 1].max() < 12 for i in range(len(wb))]); q = p95[calm] if calm.any() else np.array([np.nan]); run = 0; best = 0
            for r in rev: run = run + 1 if r > 25 else 0; best = max(best, run)
            sn = sp[1:] / np.maximum(sp[:-1], 6); jump = np.where((sp[1:] > 45), sn, 0).max(1)
            print(f'CLOTH {c:9} {nm:9} median {np.median(sp):5.1f} p95 max {p95.max():6.1f} at {t[p95.argmax() + 1]:.2f} | turning back: most {rev.max():3.0f} % at {t[rev.argmax() + 1]:.2f}, longest run {best} fr | {calm.sum():2d} calm fr: p95 {np.nanmax(q):5.1f} | snap x{jump.max():.1f} at {t[jump.argmax() + 1]:.2f}')
            if 'v' in do: print('   ', ' '.join(f'{t[i + 1]:.2f}:{np.median(sp[i]):.0f}/{p95[i]:.0f}/{rev[i - 1] if i else 0:.0f}/{wb[i]:.0f}' for i in range(len(sp))))
    if 'spin' in do:
        for S in 'RL':
            sh, el, ha = [WN[f'B_{S}_{k}'][:, :3, 3] for k in ('UpperArm', 'Forearm', 'Hand')]; ua, fa = u(el - sh), u(ha - el); f = (dt * 30)[:, None]; tu = twist(rot(WN[f'B_{S}_UpperArm']), ua) / f; tf = twist(rot(WN[f'B_{S}_Forearm']), fa) / f; k = np.abs(tu[:, 0]).argmax(); bad = [i for i in range(len(tu)) if abs(tu[i, 0]) > 8 and abs(tu[i, 0]) > tu[i, 1]]; bend = np.degrees(np.arccos(np.clip((ua * fa).sum(1), -1, 1)))
            print(f'SPIN {c:9} {S} upper arm spin max {abs(tu[k, 0]):5.1f} (swing {tu[k, 1]:5.1f}) at {t[k + 1]:.2f} | spin over swing in fast frames: {[(round(float(t[i + 1]), 2), round(float(tu[i, 0]), 1), round(float(tu[i, 1]), 1)) for i in bad]} | forearm spin max {np.abs(tf[:, 0]).max():5.1f} (swing there {tf[np.abs(tf[:, 0]).argmax(), 1]:.1f}) at {t[np.abs(tf[:, 0]).argmax() + 1]:.2f}')
            if 'v' in do and max(np.abs(tu[:, 0])) > 8: print('   ', ' '.join(f'{t[i + 1]:.2f}:{tu[i, 0]:.0f}/{tu[i, 1]:.0f}/{bend[i + 1]:.0f}' for i in range(len(tu))))
    if 'energy' in do and c in ('Attack', 'Cast'):
        H = WN['B_Head'][0, 1, 3]; ps = WN['B_Pelvis'][:, :3, 3]; ch = 'B_Spine1'; tip = (WN['Spear'] @ np.array([0, 0, .92 * 1.70 / 1.663, 1]))[:, :3]
        for S in 'RL':
            h = np.linalg.norm(np.diff(WN[f'B_{S}_Hand'][:, :3, 3], axis=0), axis=1) / dt / H; ft = max(np.linalg.norm(np.ptp(WN[f'B_{q}_Foot'][:, :3, 3][:, [0, 2]], axis=0)) for q in 'LR'); ts = np.linalg.norm(np.diff(tip, axis=0), axis=1) / dt / H
            print(f'ENERGY {c} {S} {t[-1]:.2f}s | hand top {h.max():.1f} heights/s at {t[h.argmax() + 1]:.2f} | spear tip top {ts.max():.1f} at {t[ts.argmax() + 1]:.2f} | pelvis travel {np.linalg.norm(np.ptp(ps[:, [0, 2]], axis=0)) / H * 100:.0f} % drop {np.ptp(ps[:, 1]) / H * 100:.0f} % | pelvis turn {np.ptp(yaw(rot(WN["B_Pelvis"]))):.0f} chest turn {np.ptp(yaw(rot(WN[ch]))):.0f} lean {np.ptp(lean(rot(WN[ch]))):.0f} | foot step {ft / H * 100:.0f} %')
