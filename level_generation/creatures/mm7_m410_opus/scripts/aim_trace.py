"""The attack seen from the victim, per frame from work/clips.npz: aim_trace.py [blow frame]. After opus_wave/attack_review/trace.py (that one reads installed models only).
off = angle between the blade and straight ahead (0 = at the victim), up = blade above level, fore = blade against the forearm, v = speed of the tip towards the victim (m/s),
along = share of the tip's movement along the blade (1 = a clean thrust), tip = distance of the tip in front of the chest, x = tip beside the middle line (+ his left), z = height of the tip. Metres.
Also writes work/look.npz for strip.py: the look limits (Look_<clip>) and the attack cut short (CutHit, CutDeath), blended the way the game does it. Run with claude_shared/gltf_venv."""
import sys
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as Ro, Slerp
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/rig.npz'); c = np.load(P / 'work/clips.npz'); ix = {str(n): i for i, n in enumerate(g['names'])}; par = g['parent'].astype(int); J = len(par); blow = int(sys.argv[1]) if len(sys.argv) > 1 else 24
R, p, hold = c['Attack|R'], c['Attack|p'], c['Attack|hold']; D, H, E = ix['Dagger'], ix['B_R_Hand'], ix['B_R_Forearm']; b = R[:, D][:, :, 1]; tip = p[:, D] + b * .38; f = p[:, H] - p[:, E]; f /= np.linalg.norm(f, axis=1)[:, None]; v = np.gradient(tip, 1 / 30, axis=0); chest = p[:, ix['B_Spine1']]
print('frame  s     off   up  fore     v  along   tip     x     z')
for i in range(8, 49):
    if hold[i]: print(f'{i:4d} {i / 30:.3f} {np.degrees(np.arccos(np.clip(-b[i, 1], -1, 1))):5.0f} {np.degrees(np.arcsin(b[i, 2])):5.0f} {np.degrees(np.arccos(np.clip(b[i] @ f[i], -1, 1))):5.0f} {-v[i, 1]:6.2f} {v[i] @ b[i] / max(np.linalg.norm(v[i]), .05):6.2f} {-(tip[i, 1] - chest[i, 1]):6.2f} {tip[i, 0]:5.2f} {tip[i, 2]:5.2f}' + ('   <- blow' if i == blow else ''))
print('fastest towards the victim: frame', int((-v[:, 1]).argmax()), '; tip furthest ahead: frame', int((-tip[:, 1]).argmax()))
# --- local poses, as the game blends them
DD = {ix['Dagger']: (H, g['hand_R'], g['hand_p']), ix['Dagger_Sheathed']: (ix['Sheath'], np.eye(3), g['R'][ix['Sheath']].T @ (g['pos'][ix['Dagger_Sheathed']] - g['pos'][ix['Sheath']]))}      # their places never change, only their size
def local(R, p):
    s = np.array([np.linalg.norm(R[j][:, 1]) for j in DD]); R = R.copy()
    for j, (k, M, o) in DD.items(): R[j] = R[k] @ M
    r, q = R.copy(), p.copy(); [(r.__setitem__(j, R[par[j]].T @ R[j]), q.__setitem__(j, R[par[j]].T @ (p[j] - p[par[j]]))) for j in range(J) if par[j] >= 0]; return r, q, s
def world(r, q, s):
    R, p = r.copy(), q.copy()
    for j in range(J):
        if par[j] >= 0: R[j] = R[par[j]] @ r[j]; p[j] = p[par[j]] + R[par[j]] @ q[j]
    for j, k in zip(DD, s): R[j] = R[j] * k
    return R, p
def mix(a, b, k): return np.stack([Slerp([0, 1], Ro.from_matrix(np.stack([x, y])))(k).as_matrix() for x, y in zip(a[0], b[0])]), a[1] * (1 - k) + b[1] * k, a[2] * (1 - k) + b[2] * k
def look(R, p, yaw, pitch):                               # game/fx/ActorModelAim.h: neck and head each take half of the turn
    t = (Ro.from_euler('z', yaw, degrees=True) * Ro.from_euler('x', -pitch, degrees=True)).as_rotvec() / 2; Q = Ro.from_rotvec(t).as_matrix(); R, p = R.copy(), p.copy()
    for n in ('B_Neck', 'B_Head'):
        for j in range(J):
            k = j
            while k >= 0 and k != ix[n]: k = par[k]
            if k == ix[n]: p[j] = p[ix[n]] + Q @ (p[j] - p[ix[n]]); R[j] = Q @ R[j]
    return R, p
out = {}; CORN = [(y, x) for y in (45, 0, -45) for x in (25, -25)] + [(45, 0), (-45, 0)]
for clip, fr in (('Standing', (0,)), ('Walking', (0, 8, 15, 23)), ('Attack', (0, 8, 18, 24, 45)), ('Fidget', (30, 50))):
    q = [look(c[clip + '|R'][f], c[clip + '|p'][f], *a) for f in fr for a in CORN]; out[f'Look_{clip}|R'], out[f'Look_{clip}|p'] = np.stack([x[0] for x in q]), np.stack([x[1] for x in q])
for name, clip, fade in (('CutHit', 'Hit', .06), ('CutDeath', 'Death', .10)):      # the attack is cut at frames 12, 18, 24 and 34; 8 pictures each at 60 per second
    q = []
    for cut in (12, 18, 24, 34):
        a = local(R[cut], p[cut])
        for i in range(8): t = i / 60; f = min(round(t * 30), len(c[clip + '|R']) - 1); q.append(world(*mix(a, local(c[clip + '|R'][f], c[clip + '|p'][f]), min(1, t / fade))))
    out[name + '|R'], out[name + '|p'] = np.stack([x[0] for x in q]), np.stack([x[1] for x in q])
np.savez_compressed(P / 'work/look.npz', **out); print('look corners per frame (yaw, pitch):', CORN)
