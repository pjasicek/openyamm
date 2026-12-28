"""What the first review panel looks for (LEADG_NOTES.md), measured on the real body in every frame: cutlass roll about itself and how much of it the victim sees, twist of the arms, swing foot, first and last frames against the stand,
rest of the bones at the end of Death, fingers on the grip. panel.py [clip,clip] -> work/panel.txt"""
import sys
import numpy as np, export, clips, cutlass
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as Ro
from rig import *
parts, names = body(); C = clips.clips(); want = sys.argv[1].split(',') if len(sys.argv) > 1 else [k for k in C if k != 'Dead']; out = []; EYE = np.array([0, -1.3, 1.6]); say = lambda s: (out.append(s), print(s, flush=True)); nz = lambda x: x / (np.linalg.norm(x, axis=-1, keepdims=True) + 1e-12); W = {n: (v, j) for (v, f, m, j, a), n in zip(parts, names) if m == 0}; SW = np.vstack([v for v, *_ in cutlass.parts])
def at(n, R, p, i):
    v, j = W[n]
    if np.ndim(j) == 0: return (v - JX[j]) @ R[i, j].T + p[i, j]
    return sum(j[0][k] * ((v - JX[k]) @ R[i, k].T + p[i, k]) for k in np.flatnonzero(j[0]))
def twist(R, j, x):
    """per frame: swing of the long axis x and turn about it, degrees"""
    o = [[0, 0]]
    for i in range(1, len(R)):
        c = np.cross(x[i - 1], x[i]); s = np.linalg.norm(c); a = np.arctan2(s, x[i - 1] @ x[i]); S = Ro.from_rotvec(c / (s + 1e-12) * a); d = Ro.from_matrix(R[i, j] @ R[i - 1, j].T); o.append([np.degrees(a), np.degrees((d * S.inv()).as_rotvec() @ x[i])])
    return np.array(o)
F = {k: export.full(k, C[k]) for k in C}; R0, p0 = F['Standing']; lst = lambda a: ' '.join(f'{x:.0f}' for x in a)
for k in want:
    R, p = F[k]; n = len(R); b = R[:, JI['Sword'], :, 1]; t = twist(R, JI['Sword'], b); say(f'== {k} ({n} frames)'); say('  cutlass roll per frame   ' + lst(t[:, 1])); say(f'     swing per frame       ' + lst(t[:, 0]))
    if k in ('Attack', 'Hit'):
        c = p[:, JI['Sword']] + b * .32; v = nz(c - EYE); say('  part of its length seen by the victim, % ' + lst(100 * np.sqrt(1 - np.clip((v * b).sum(1), -1, 1) ** 2))); e = R[:, JI['Sword'], :, 0]; say('  flat side towards the victim, %          ' + lst(100 * np.abs((v * e).sum(1))))
    for s in ('Right', 'Left'):
        for a, z in (('Arm', 'ForeArm'), ('ForeArm', 'Hand')): x = nz(p[:, JI[s + z]] - p[:, JI[s + a]]); q = twist(R, JI[s + a], x); bad = np.flatnonzero((np.abs(q[:, 1]) > 15) & (np.abs(q[:, 1]) > q[:, 0])); say(f'  {s} {a:8s} turn at most {np.abs(q[:, 1]).max():.0f} at {np.abs(q[:, 1]).argmax()} (swing there {q[np.abs(q[:, 1]).argmax(), 0]:.0f}); more turn than swing: {[(int(i), int(q[i, 1]), int(q[i, 0])) for i in bad]}')
    if k in ('Walking', 'Running', 'Sprint', 'Attack'):
        for s in ('Left', 'Right'):
            for j in ('Foot', 'ToeBase'): y = -p[:, JI[s + j], 1] * 1000; say(f'  {s} {j:8s} forward mm per frame ' + lst(np.diff(y)))
    if k in ('Attack', 'Hit', 'Death', 'Fidget'):
        g = lambda i: max(np.linalg.norm(at(m, R, p, i) - at(m, R0, p0, 0), axis=1).max() for m in W) * 1000; say(f'  first frame off the stand {g(0):.1f} mm' + ('' if k == 'Death' else f', last {g(n - 1):.1f} mm'))
    if k == 'Death':
        G = dict(skull='Skull', jaw='Jaw', ribs='Rib', wings='Wing', humR='Humerus.R', foreR='Ulna.R', handR='Meta.', humL='Humerus.L', foreL='Ulna.L', femR='Femur.R', tibR='Tibia.R', femL='Femur.L', tibL='Tibia.L', feet='Foot'); sw = lambda i: SW @ R[i, JI['Sword']].T + p[i, JI['Sword']]
        say('  lowest point mm: ' + '  '.join(G) + '  cutlass low high')
        for i in [*range(16, n, 4), n - 1]: say(f'   {i:3d} ' + ' '.join(f"{min(at(m, R, p, i)[:, 2].min() for m in W if m.startswith(q) and 'toe' not in m) * 1000:6.0f}" for q in G.values()) + f' | {sw(i)[:, 2].min() * 1000:.0f} {sw(i)[:, 2].max() * 1000:.0f}')
        T_ = {m: cKDTree(at(m, R, p, n - 1)) for m in W}; d = {m: T_[m].query(sw(n - 1))[0].min() * 1000 for m in W}; say('  cutlass nearest at the end ' + ', '.join(f'{m} {v:.0f}' for m, v in sorted(d.items(), key=lambda x: x[1])[:6])); h = p[:, JI['RightHand']]; g = np.einsum('fba,fb->fa', R[:, JI['RightHand']], p[:, JI['Sword']] - h); say('  grip in the hand moves mm ' + lst(np.linalg.norm(g - g[0], axis=1) * 1000)); fi = [j for j in J if j.startswith('RightHandIndex') or j.startswith('RightHandMiddle')]; say('  fingers open by degrees ' + lst(np.degrees([Ro.from_matrix((R[i, JI['RightHand']].T @ R[i, JI[fi[1]]]) @ (R[0, JI['RightHand']].T @ R[0, JI[fi[1]]]).T).magnitude() for i in range(n)])))
R, p = F['Standing']; s = cKDTree(np.vstack([SW, *[(v[f] * 0 + v[f].mean(1, keepdims=True)).reshape(-1, 3) for v, f, *_ in cutlass.parts]]) @ R[0, JI['Sword']].T + p[0, JI['Sword']]); say('== fingers to the nearest point of grip or guard, mm: ' + ', '.join(f"{m.replace('Finger.', '').replace('.R', '')} {s.query(at(m, R, p, 0))[0].min() * 1000:.0f}" for m in W if m.startswith('Finger') and m.endswith('.R'))); (P / 'work/panel.txt').write_text('\n'.join(out))
