"""join_gate.py: every clip's first and last frame against Standing f0: heel height of both boots, ball of the foot, knee and the farthest any vertex of him stands off (mm)."""
import os
import motion; from motion import *
c = np.load(os.environ.get('FILE', P / 'work/clips.npz')); PN = np.array(PARTS)[part]; bad = []; heel = {s: np.flatnonzero((PN == 'Boot.' + s) & (V[:, 2] < .02) & (V[:, 1] > V[(PN == 'Boot.' + s) & (V[:, 2] < .02), 1].max() - .02)) for s in 'LR'}
X0 = skin(c['Standing|R'][:1], c['Standing|p'][:1])[0]
for k, fs in (('Standing', (-1,)), ('Attack', (0, -1)), ('Hit', (0, -1)), ('Fidget', (0, -1)), ('Death', (0,))):
    for f in fs:
        x = skin(c[k + '|R'][[f]], c[k + '|p'][[f]])[0]; d = np.linalg.norm(x - X0, axis=1) * 1000; h = [round((x[heel[s], 2].mean()) * 1000, 1) for s in 'LR']; h0 = [X0[heel[s], 2].mean() * 1000 for s in 'LR']; kn = [np.linalg.norm(c[k + '|p'][f, ix[f'B_{s}_Calf']] - c['Standing|p'][0, ix[f'B_{s}_Calf']]) * 1000 for s in 'LR']; b = int(max(abs(h[i] - h0[i]) for i in (0, 1)) > 3 or max(kn) > 5 or d.max() > 15); bad += [f'{k} {f}'] * b
        print(f"{'FAIL' if b else 'ok  '} {k:9s} f{f % len(c[k + '|R']):2d} heels L R mm {h} (Standing {np.round(h0, 1).tolist()}), knees off {np.round(kn, 1).tolist()}, farthest vertex {d.max():.1f} mm ({PN[d.argmax()]})")
print('JOINS', 'FAIL' if bad else 'PASS', bad)
