"""spots.py shells fur hip 30: collapses of single pieces for the last corrections -> work/reduce/spots/<piece>.npz. fur: both cuffs, outward side first; hip: the skin between belt and thigh that LOD3 left out"""
import subprocess, sys; from pathlib import Path; import numpy as np
P = Path(__file__).resolve().parents[2]; W = P / 'work/reduce/spots'; W.mkdir(exist_ok=True); g = np.load(P / 'work/frozen/rig.npz'); PN = np.array([str(x) for x in g['parts']]); G = [np.load(P / f'work/frozen/geo_{w}.npz') for w in ('Body', 'Head')]
lab = np.concatenate([PN[q['part']] for q in G]).astype(str); tri = np.concatenate([q['v'][q['f']] for q in G]); cen = tri.mean(1); fn = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); fn /= np.linalg.norm(fn, axis=1, keepdims=True) + 1e-12; x, y, z = cen.T
if 'shells' in sys.argv:      # separate shells of every part (for the locks) and the skin that is dark at rest (as lods.py drops it)
    from PIL import Image; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    w = np.unique(tri.reshape(-1, 3).round(5), axis=0, return_inverse=True)[1].ravel().reshape(-1, 3); m_ = w.max() + 1; comp = np.zeros(len(lab), int); k0 = 0; lit = []
    for l in np.unique(lab): i = np.nonzero(lab == l)[0]; f = w[i]; c = connected_components(coo_matrix((np.ones(2 * len(f)), (np.r_[f[:, 0], f[:, 1]], np.r_[f[:, 1], f[:, 2]])), shape=(m_, m_)), directed=False)[1][f[:, 0]]; u = np.unique(c, return_inverse=True)[1].ravel(); comp[i] = u + k0; k0 += u.max() + 1
    for n_, q in zip(('Body', 'Head'), G): ao = np.asarray(Image.open(P / f'work/frozen/{n_}_ao.png').convert('L'), float) / 255; e = len(ao); uv = q['uv'].reshape(-1, 3, 2) * [1, -1] + [0, 1]; pt = (uv[:, None] * (np.array([[4, 1, 1], [1, 4, 1], [1, 1, 4], [2, 2, 2]])[None, :, :, None] / 6)).sum(2); lit.append(ao[np.clip((pt[..., 1] * e).astype(int), 0, e - 1), np.clip((pt[..., 0] * e).astype(int), 0, e - 1)].max(1))
    np.savez(W / 'shells.npz', comp=comp, drop=(np.concatenate(lit) < .05) & np.isin(lab, ['Head', 'Body']))
def run(name, keep, w, n, *fl): np.savez(W / f'{name}_w.npz', w=w, lock=np.zeros(len(lab), bool), drop=~keep, free=np.zeros(len(lab), bool)); subprocess.run([sys.executable, '-W', 'ignore', '-B', str(P / 'scripts/qem.py'), str(P / 'work/lod0.glb'), 'Barbarian', str(W / f'{name}.npz'), str(n), '--weights', str(W / f'{name}_w.npz'), *fl], check=True)
if 'fur' in sys.argv:
    fur = np.char.startswith(lab, 'Fur'); w = np.ones(len(lab))
    for s in 'LR': i = lab == 'Fur.' + s; c = cen[i].mean(0); r = cen[i] - c; r[:, 2] = 0; r /= np.linalg.norm(r, axis=1, keepdims=True); o = (fn[i] * r).sum(1); w[i] = np.where(o > .1, 4., .6) * np.where(cen[i][:, 1] < c[1], 1.6, 1.)
    run('fur', fur, w, 370)
if 'hip' in sys.argv:
    drop = np.load(W / 'shells.npz')['drop']; b = np.char.startswith(lab, 'Belt'); zb = lambda m: cen[b & m][:, 2].min(); back = y > .03; k = (lab == 'Body') & drop & (z > .74) & (z < 1.16); print('belt from', zb(back).round(3), 'back', zb(~back).round(3), 'front'); k &= ~(back & (z > zb(back) - .005) & (np.abs(x) < .13)); n = int(sys.argv[sys.argv.index('hip') + 1]); print('hip skin', k.sum(), '->', n)
    run('hip', k, np.ones(len(lab)), n, '--nouv', '--flip', '.1', '--wuv', '0', '--wn', '.004')
