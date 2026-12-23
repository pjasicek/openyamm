"""Path of both hands in the attack, front and side view, a dot per frame, and the speed. PIL only."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; c = np.load(P / 'work/clips.npz'); g = np.load(P / 'work/rig.npz'); N = [str(x) for x in g['names']]; ix = {n: i for i, n in enumerate(N)}; mc = np.load(P / 'work/mesh_clips.npz'); im = Image.new('RGB', (1800, 700), (24, 27, 32)); d = ImageDraw.Draw(im); p = c['Attack|p']; R = c['Attack|R']; W = g['w']; F = g['f']
H = {}
for s in 'LR': j = [ix[f'B_{s}_Finger{k}2'] for k in (1, 2, 3)]; m = W[:, j].sum(1) > .5; H[s] = mc['Attack'][:, m].mean(1)      # the claws, not the wrist
sp = {s: np.linalg.norm(np.diff(H[s], axis=0), axis=1) * 30 for s in 'LR'}; k = int(sp['R'].argmax()); blow = k + 1; S = 330; col = {'L': (90, 150, 255), 'R': (255, 120, 80)}
def pane(x0, ax, sg, title):
    d.text((x0 + 10, 10), title, fill=(230, 230, 230)); T = lambda q: (x0 + 300 + sg * q[ax] * S, 660 - q[2] * S); d.line([(x0, 660), (x0 + 600, 660)], fill=(120, 120, 120)); X = mc['Attack'][blow]
    for f in F[::2]: a = [T(X[i]) for i in f]; d.line(a + a[:1], fill=(58, 64, 72))
    for s in 'LR':
        q = [T(x) for x in H[s]]; d.line(q, fill=col[s], width=2)
        for i, (x, y) in enumerate(q):
            r = 9 if i == blow and s == 'R' else 3; d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 235, 60) if r > 5 else col[s])
            if i % 4 == 0 and s == 'R': d.text((x + 6, y - 12), str(i), fill=(210, 210, 210))
    for z in (.5, 1.0, 1.5): d.text((x0 + 4, 654 - z * S), f'{z:.1f} m', fill=(140, 140, 140))
pane(0, 0, 1, 'front view (his left = right in the picture)'); pane(600, 1, 1, 'side view (forward = left)'); d.text((1210, 10), 'speed of the claws, m/s; yellow = the blow', fill=(230, 230, 230)); mx = max(sp['R'].max(), 1)
for s in 'LR': d.line([(1230 + (i + .5) * 12.5, 640 - v / mx * 560) for i, v in enumerate(sp[s])], fill=col[s], width=3)
d.line([(1230 + (k + .5) * 12.5, 640), (1230 + (k + .5) * 12.5, 80)], fill=(255, 235, 60)); [d.text((1200, 632 - v / mx * 560), str(v), fill=(150, 150, 150)) for v in range(0, int(mx) + 1, 3)]; im.save(P / 'review/s3_attack_path.png')
u = np.diff(H['R'], axis=0); u /= np.linalg.norm(u, axis=1)[:, None] + 1e-9; turn = np.degrees(np.arccos(np.clip((u[1:] * u[:-1]).sum(1), -1, 1))); print('blow at frame', blow, f'{(k + .5) / 30:.3f} s, {sp["R"][k]:.1f} m/s; claws there', H['R'][blow].round(2), '; speed', sp['R'].round(1).tolist()); print('turn of the path, deg/frame, 6 frames round the blow', turn[max(0, k - 5):k + 5].round().tolist())
