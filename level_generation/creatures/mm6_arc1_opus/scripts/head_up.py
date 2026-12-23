"""head_up.py [degrees=8.3]: neck and head raised by a constant angle (half each) in Standing and Fidget, 6.5 in Walking (lead, STOP B and the new head: she looks straight ahead); the clips that start or end in the standing pose take it at that end and lose
it within .2 s (.6 s in the shot, where she looks up anyway), so nothing jumps. The side locks go half the way with the head. Reads work/stateB1/clips.npz (accepted clips), writes work/clips.npz.
Running: neck and head take back most of the roll of the trunk and look ahead (user, head movement: the tilt was 14 degrees, limit 7)."""
import sys, numpy as np
from pathlib import Path
from scipy.spatial.transform import Rotation as Ro
P = Path(__file__).resolve().parents[1]; A = float(sys.argv[1]) if len(sys.argv) > 1 else 8.3; c = dict(np.load(P / 'work/stateB1/clips.npz')); g = np.load(P / 'work/rig_split.npz'); NM = [str(x) for x in g['names']]; BR = g['R']; ne, hd = NM.index('B_Neck'), NM.index('B_Head'); locks = [NM.index('Hair_L'), NM.index('Hair_R')]; ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
pitch = lambda R: np.degrees(np.arcsin(np.clip((R[:, hd] @ BR[hd].T @ np.array([0, -1., 0]))[:, 2], -1, 1))); st = c['Standing|R'][0, hd]
for n in ('Standing', 'Walking', 'Fidget', 'Attack', 'Cast', 'Hit', 'Death'):
    R, p = c[n + '|R'].copy(), c[n + '|p'].copy(); k = len(R); t = np.arange(k) / 30; ang = lambda f: np.degrees(np.linalg.norm(Ro.from_matrix(R[f, hd] @ st.T).as_rotvec())); w = np.ones(k); old = pitch(R)
    if n not in ('Standing', 'Walking', 'Fidget'): a, b = ang(0) < 2, ang(-1) < 2; fi, fo = (.6, .45) if n in ('Attack', 'Cast') else (.2, .2); w = np.maximum((1 - ss(0, fi, t)) * a, ss(t[-1] - fo, t[-1], t) * b); print(n, 'starts / ends in the standing pose', a, b)
    A_ = 6.5 if n == 'Walking' else A; ax = R[:, hd] @ BR[hd].T @ np.array([1., 0, 0]); q = lambda s: Ro.from_rotvec(-ax * np.radians(A_) * (w * s)[:, None]).as_matrix(); qn, qh, ql = q(.5), q(1.), q(.55); p0 = p.copy(); R[:, ne] = qn @ R[:, ne]; p[:, hd] = p[:, ne] + np.einsum('nij,nj->ni', qn, p0[:, hd] - p0[:, ne]); R[:, hd] = qh @ R[:, hd]
    for l in locks: p[:, l] = p[:, hd] + np.einsum('nij,nj->ni', qh, p0[:, l] - p0[:, hd]); R[:, l] = ql @ R[:, l]
    c[n + '|R'], c[n + '|p'] = R, p; new = pitch(R); j = lambda x: np.abs(np.diff(x, 2)).max().round(3); print(f'{n}: view up/down {old.min():.1f}..{old.max():.1f} -> {new.min():.1f}..{new.max():.1f} deg, roughness (second difference) {j(old)} -> {j(new)}')
def level(n, roll, up):
    """roll: share of the head's side lean about its cycle mean that stays; up: degrees the face is raised to; half in the neck, half in the head, the loop stays closed"""
    R, p = c[n + '|R'].copy(), c[n + '|p'].copy(); H = R[:, hd] @ BR[hd].T; f = H @ np.array([0, -1., 0]); u = H @ np.array([0, 0, 1.]); f_ = f * [1, 1, 0]; f_ /= np.linalg.norm(f_, axis=1)[:, None]; side = np.cross(f_, [0, 0, 1.]); lean = np.degrees(np.arcsin(np.clip((u * side).sum(1), -1, 1))); pit = np.degrees(np.arcsin(np.clip(f[:, 2], -1, 1))); take = lean - roll * (lean - lean[:-1].mean()); rai = up - pit.mean()
    best = None
    for sg in (1, -1):      # the sign that takes the lean away
        g_ = (Ro.from_rotvec(f_ * np.radians(sg * take)[:, None]) * Ro.from_rotvec(side * np.radians(rai))).as_matrix(); l2 = (np.einsum('nij,nj->ni', g_, u) * side).sum(1)
        if best is None or np.ptp(l2) < best[0]: best = (np.ptp(l2), sg)
    q = lambda s: (Ro.from_rotvec(f_ * np.radians(best[1] * take * s)[:, None]) * Ro.from_rotvec(side * np.radians(rai * s))).as_matrix(); qn, qh, ql = q(.5), q(1.), q(.55); p0 = p.copy(); R[:, ne] = qn @ R[:, ne]; p[:, hd] = p[:, ne] + np.einsum('nij,nj->ni', qn, p0[:, hd] - p0[:, ne]); R[:, hd] = qh @ R[:, hd]
    for l in locks: p[:, l] = p[:, hd] + np.einsum('nij,nj->ni', qh, p0[:, l] - p0[:, hd]); R[:, l] = ql @ R[:, l]
    c[n + '|R'], c[n + '|p'] = R, p; H = R[:, hd] @ BR[hd].T; u = H @ np.array([0, 0, 1.]); print(f'{n}: lean of the head {np.ptp(lean):.1f} -> {np.ptp(np.degrees(np.arcsin((u * side).sum(1)))):.1f} deg, view up/down {pit.min():.1f}..{pit.max():.1f} -> {pitch(R).min():.1f}..{pitch(R).max():.1f}, loop closed to {np.abs(R[0] - R[-1]).max():.5f}')
level('Running', .35, -1.0); np.savez_compressed(P / 'work/clips.npz', **c)
