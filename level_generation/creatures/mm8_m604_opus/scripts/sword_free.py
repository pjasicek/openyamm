"""Death and Dead, very last step of the motion: the free sword stands in MODEL space, not in the hand. From the release on its path (flight, landing f24, bounce, lying flat) is the one of clip_death.py (kept in work/panel1_state/clips.npz); whatever moved the arm after that cannot move it. sword_free.py -> work/clips.npz. export.py writes inverse(hand) x sword as keys; gate: sword_gate.py."""
from anim import *
import gearlib as SW
d = dict(np.load(P / 'work/clips.npz')); o = np.load(P / 'work/panel1_state/clips.npz'); on = [str(x) for x in np.load(P / 'work/panel1_state/rig.npz')['names']]; SV = np.vstack([x for x, _, _ in SW.LO.p.values()]); FREE = 4      # first frame out of the hand (release .10 s = f3)
R, p = d['Death|R'], d['Death|p']; js, jt = ix['Sword'], ix['Socket_SwordTip']; low = lambda R, p: np.stack([(SV @ R[f, js].T + p[f, js])[:, 2].min() for f in range(len(R))]) * 1e3
print('lowest before mm', low(R, p).round(1).tolist()); a, b = on.index('Sword'), on.index('Socket_SwordTip')
print('at the release: hand moved mm', (np.linalg.norm(p[:5, js] - o['Death|p'][:5, a], axis=1) * 1e3).round(1).tolist())
for j, k in ((js, a), (jt, b)): R[FREE:, j], p[FREE:, j] = o['Death|R'][FREE:, k], o['Death|p'][FREE:, k]
z = low(R, p); lift = np.zeros(len(z)); lift[FREE:] = np.maximum(1.5 - z[FREE:], 0) * 1e-3; p[:, [js, jt], 2] += lift[:, None]; p[24:, [js, jt], 2] -= .0004      # the middle of what the keys do between the frames while the hand still moves
print('lowest now mm', low(R, p).round(1).tolist()); q = SV @ R[-1, js].T + p[-1, js]; print('lying: top mm', round(q[:, 2].max() * 1e3, 1), 'length', round(float(np.linalg.norm(p[-1, jt] - p[-1, js])), 3), 'tip and hilt z mm', (p[-1, [jt, js], 2] * 1e3).round(1).tolist())
d['Dead|R'], d['Dead|p'] = np.repeat(R[-1:], 2, 0), np.repeat(p[-1:], 2, 0); np.savez(P / 'work/clips.npz', **d)
