"""survey.py <donor> ...: every attack-like clip of the sampled donors on our body at its own speed: the numbers of motion_trace/energy.py (body heights per second), when hips, chest, upper arm and hand are fastest."""
import sys, re; import numpy as np, rt
r = rt.Rig('work/rig.npz'); ix = r.ix; H = r.Bp[ix['B_Head']][2]
def spd(R): return np.r_[0, np.degrees(np.arccos(np.clip((np.einsum('nij,nij->n', R[1:], R[:-1]) - 1) / 2, -1, 1))) * 30]
def yaw(R): D = R @ R[0].T; return np.degrees(np.unwrap(np.arctan2(D[:, 1, 0] - D[:, 0, 1], D[:, 0, 0] + D[:, 1, 1])))
for n in sys.argv[1:]:
    D = rt.Donor(r, n)
    for c in D.clips:
        if not re.search('att|cast|throw|spell|shoot', c, re.I): continue
        R, root, t = D.get(c); p = r.fk(R, root); v = {s: np.r_[0, np.linalg.norm(np.diff(p[:, ix[f'B_{s}_Hand']], axis=0), axis=1) * 30 / H] for s in 'LR'}; s = max('LR', key=lambda q: v[q].max()); f = {q: np.ptp(p[:, ix[f'B_{q}_Foot'], :2], axis=0) for q in 'LR'}; step = max(np.linalg.norm(x) for x in f.values()) / H; i = v[s].argmax(); w = [spd(R[:, ix[x]]) for x in ('B_Pelvis', 'B_Spine1', f'B_{s}_UpperArm')]; lo = max(0, i - 8)
        print(f"{n:16}{c:18}{t[-1]:5.2f}s hand L {v['L'].max():4.1f} at {t[v['L'].argmax()]:.2f} R {v['R'].max():4.1f} at {t[v['R'].argmax()]:.2f} | peaks hips chest arm " + ' '.join(f'{t[lo + x[lo:i + 4].argmax()]:.2f}({x[lo:i + 4].max():.0f})' for x in w) + f" | hips {100 * np.linalg.norm(np.ptp(p[:, 0, :2], axis=0)) / H:3.0f}% drop {100 * np.ptp(p[:, 0, 2]) / H:3.0f}% | yaw hips {np.ptp(yaw(R[:, 0])):3.0f} chest {np.ptp(yaw(R[:, ix['B_Spine1']])):3.0f} | step {100 * step:3.0f}% | back in stand {np.degrees(np.arccos(np.clip((np.einsum('nij,nij->n', R[0], R[-1]) - 1) / 2, -1, 1))).max():.0f}")
