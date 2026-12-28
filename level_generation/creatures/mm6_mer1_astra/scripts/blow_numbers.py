"""blow_numbers.py: the attack in numbers from the exported GLB, now and before (work/tmp/old_Attack.npy if there): peak frames and speeds, tip on the hit, hand to head, knees against feet, club direction."""
import sys, os; sys.argv = sys.argv[:1]
from play import *; from pathlib import Path; from scipy.spatial import cKDTree
D = Path(__file__).resolve().parent.parent; LB = lab; nm = np.array(names)
def turn_(M, k): R = M[:, ids.index(name(k)), :3, :3]; r = np.einsum('fba,fbc->fac', R[:-1], R[1:]); return np.degrees(np.arccos(np.clip((np.trace(r, axis1=1, axis2=2) - 1) / 2, -1, 1))) * 30
def run(M, hit, t):
    cl = np.array([scene(m)[len(v):] for m in M]); h = np.array([joint(m, 'R_Hand') for m in M]); far = np.linalg.norm(cl[hit] - h[hit], axis=1).argmax(); tip = cl[:, far]; sp = np.linalg.norm(np.diff(tip, axis=0), axis=1) * .03; hs = np.linalg.norm(np.diff(h, axis=0), axis=1) * .03
    print(t, 'frames', len(M), f'hit {hit} = {hit / 30:.3f} s'); print('  fastest frame: ' + ', '.join(f'{k} {turn_(M, k)[:hit + 6].argmax() + 1} ({turn_(M, k)[:hit + 6].max():.0f} deg/s)' for k in ('Pelvis', 'Spine2', 'R_UpperArm', 'R_Forearm', 'Club')) + f', hand {hs[:hit + 6].argmax() + 1} ({hs.max():.1f} m/s), tip {sp[:hit + 6].argmax() + 1} ({sp.max():.1f} m/s)'); print('  tip speed, frames', hit - 5, 'to', hit + 5, sp[hit - 6:hit + 5].round(1)); print('  tip at the hit, m in front', round(-tip[hit, 1] * .001, 2), 'height', round(tip[hit, 2] * .001, 2), 'side', round(tip[hit, 0] * .001, 2))
    pal = (LB == 'R_Palm') | (LB == 'L_Palm'); hd = np.isin(LB, ['Face', 'Cap', 'Crop']); ds = []
    for m in M: w = scene(m)[:len(v)]; ds.append(cKDTree(w[hd]).query(w[pal])[0].min())
    print('  hands to head, mm', round(min(ds)), 'in frame', int(np.argmin(ds)))
    for b in ('L_', 'R_'):
        k, f, th = (np.array([joint(m, b + q) for m in M]) for q in ('Calf', 'Foot', 'Thigh')); R = M[:, ids.index(name(b + 'Foot')), :3, :3]; fw = -R[:, :, 1] * [1, 1, 0]; fw /= np.linalg.norm(fw, axis=1)[:, None]; sd = np.c_[-fw[:, 1], fw[:, 0], 0 * fw[:, 0]]; q = k - f; print('  knee over', b, 'foot: forward', (q * fw).sum(1).min().round(), 'to', (q * fw).sum(1).max().round(), 'mm; to the side at most', np.abs((q * sd).sum(1)).max().round(), 'mm; foot moves', np.linalg.norm(f - f[0], axis=1).max().round(), 'mm')
run(matrices('Attack'), 17, 'now')
if (o := D / 'work/tmp/old_Attack.npy').exists(): run(np.load(o), 23, 'before')
