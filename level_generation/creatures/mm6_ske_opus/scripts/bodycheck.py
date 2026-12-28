"""The real body in every clip: widest opening at each joint (nearest surface of the two bones, mm) against the bind pose, bones passing through others that must not, floor, cutlass. bodycheck.py [clips] -> work/bodycheck.txt"""
import sys
import numpy as np, export, clips, cutlass
from scipy.spatial import cKDTree
from rig import *
parts, names = body(); C = clips.clips(); want = sys.argv[1].split(',') if len(sys.argv) > 1 else list(C); out = []
def dense(v, f, d=.004):
    a, b, c = (v[f[:, i]] for i in range(3)); w = np.linalg.norm(np.cross(b - a, c - a), axis=1) / 2; n = int(np.clip(w.sum() / d ** 2 * 2, 60, 2500)); g = np.random.default_rng(1); t = g.choice(len(f), n, p=w / w.sum()); r = g.random((n, 2)); s = np.sqrt(r[:, :1]); return np.vstack([v, a[t] * (1 - s) + b[t] * s * (1 - r[:, 1:]) + c[t] * s * r[:, 1:]])
W = {}
for (v, f, m, j, a), n in zip(parts, names):
    if m == 0: W[n] = (dense(v, f), j)
S = np.vstack([dense(v, f) for v, f, *_ in cutlass.parts])
def at(n, R, p, i):
    v, j = W[n]
    if np.ndim(j) == 0: return (v - JX[j]) @ R[i, j].T + p[i, j]
    w = j[0]; return sum(w[k] * ((v - JX[k]) @ R[i, k].T + p[i, k]) for k in np.flatnonzero(w))
JT = []
for s in 'LR': JT += [(f'shoulder.{s}', f'Scapula.{s}', f'Humerus.{s}'), (f'collar end.{s}', f'Collar.{s}', f'Scapula.{s}'), (f'elbow ulna.{s}', f'Humerus.{s}', f'Ulna.{s}'), (f'elbow radius.{s}', f'Humerus.{s}', f'Radius.{s}'), (f'wrist radius.{s}', f'Radius.{s}', f'Carpus.thumb.{s}'), (f'wrist ulna.{s}', f'Ulna.{s}', f'Carpus.little.{s}'), (f'hip.{s}', f'Wing.{s}', f'Femur.{s}'), (f'knee.{s}', f'Femur.{s}', f'Tibia.{s}'), (f'kneecap.{s}', f'Femur.{s}', f'Kneecap.{s}'), (f'ankle.{s}', f'Tibia.{s}', f'Foot.talus.{s}'), (f'ball.{s}', f'Meta.toe1.{s}', f'Toe.1a.{s}'), (f'knuckle.{s}', f'Meta.Middle.{s}', f'Finger.Middle1.{s}'), (f'thumb.{s}', f'Carpus.thumb.{s}', f'Finger.Thumb1.{s}')]
JT += [*[(f'{a.lower()}-{b.lower()}.{s}', f'Foot.{a}.{s}', f'Foot.{b}.{s}') for s in 'LR' for a, b in (('talus', 'heel'), ('talus', 'instep'), ('heel', 'instep'))], ('low back', 'Sacrum', 'Lumbar.0'), ('l0', 'Lumbar.0', 'Lumbar.1'), ('l1', 'Lumbar.1', 'Lumbar.2'), ('l2', 'Lumbar.2', 'Lumbar.3'), ('l3', 'Lumbar.3', 'Chestbone.0'), ('n0', 'Chestbone.11', 'Neck.0'), *[(f'n{i + 1}', f'Neck.{i}', f'Neck.{i + 1}') for i in range(6)], ('skull', 'Neck.6', 'Skull'), ('jaw', 'Skull', 'Jaw')]
JT = [t for t in JT if t[1] in W and t[2] in W]; b0 = {}
R0, p0 = bindR()[None], JX[None]
for t, a, b in JT: b0[t] = cKDTree(at(a, R0, p0, 0)).query(at(b, R0, p0, 0))[0].min() * 1000
trunk = [n for n in W if n.split('.')[0] in ('Rib', 'Sternum', 'Arch', 'Chestbone', 'Lumbar', 'Wing', 'Sacrum')]; head = ['Skull', 'Jaw']; arm = lambda s: [n for n in W if n.endswith('.' + s) and n.split('.')[0] in ('Ulna', 'Radius', 'Carpus', 'Meta', 'Finger') and 'toe' not in n]; leg = lambda s: [n for n in W if n.endswith('.' + s) and n.split('.')[0] in ('Femur', 'Tibia', 'Fibula', 'Kneecap')]
for k in want:
    q = C[k]; R, p = export.full(k, q); n = len(R); worst = {}; clear = {}; low = []; who = []
    for i in range(n):
        P_ = {m: at(m, R, p, i) for m in W}; m_ = min(P_, key=lambda x: P_[x][:, 2].min()); low.append((P_[m_][:, 2].min(), )); who.append(m_)
        for t, a, b in JT: d = cKDTree(P_[a]).query(P_[b])[0].min() * 1000 - b0[t]; worst[t] = max(worst.get(t, (-99, 0)), (d, i))
        T_ = lambda L: cKDTree(np.vstack([P_[m] for m in L])); A = lambda L: np.vstack([P_[m] for m in L]); sw = S @ R[i, JI['Sword']].T + p[i, JI['Sword']]; low[-1] += (sw[:, 2].min(),)
        for t, x, y in (('arm R - trunk', T_(trunk), A(arm('R'))), ('arm L - trunk', T_(trunk), A(arm('L'))), ('arm R - skull', T_(head), A(arm('R'))), ('arm L - skull', T_(head), A(arm('L'))), ('arm R - thigh', T_(leg('R')), A(arm('R'))), ('arm L - thigh', T_(leg('L')), A(arm('L'))), ('legs', T_(leg('L')), A(leg('R'))), ('cutlass - body', T_([m for m in W if m not in arm('R')]), sw), ('jaw - chest', T_(['Sternum', 'Collar.L', 'Collar.R', 'Neck.0', 'Neck.1']), A(['Jaw']))): d = x.query(y)[0].min() * 1000; clear[t] = min(clear.get(t, (999, 0)), (d, i))
    o = sorted(((d, t, i) for t, (d, i) in worst.items()), reverse=True); L = np.array(low) * 1000
    out.append(f'{k:9s} opens by mm: ' + ', '.join(f'{t} {d:.1f}@{i}' for d, t, i in o[:7]) + '\n          clear mm: ' + ', '.join(f'{t} {d:.0f}@{i}' for t, (d, i) in clear.items()) + f'\n          lowest bone {L[:, 0].min():.0f} mm at {L[:, 0].argmin()} ({who[L[:, 0].argmin()]}, frames under -4 mm {np.flatnonzero(L[:, 0] < -4).tolist()}), cutlass {L[:, 1].min():.0f} at {L[:, 1].argmin()}'); print(out[-1], flush=True)
print('bind gaps mm', {t: round(v, 1) for t, v in b0.items() if v > 3}); (P / 'work/bodycheck.txt').write_text('\n'.join(out))
