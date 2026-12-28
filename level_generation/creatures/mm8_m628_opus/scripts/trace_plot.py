"""Paths of the arrow's point, both hands, the bow's grip and the head in Attack, from the victim, from his right and from above -> review/stopA/4_attack_paths.png"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/final.npz'); NM = [str(x) for x in g['names']]; IX = {n: i for i, n in enumerate(NM)}; d = np.load(P / 'work/fin_Attack.npz'); R, p, s = d['R'], d['p'], d['s']; F_ = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 17)
V, F = g['v'], g['f']; a = np.unique(F[g['part'] == [str(x) for x in g['parts']].index('Bow.Arrow')]); j = IX['Arrow']; q = (V[a] - g['pos'][j]) @ g['R'][j]; ax = np.ptp(q, 0).argmax(); c = np.array([q[:, k].mean() for k in range(3)]); e = [c.copy(), c.copy()]; e[0][ax], e[1][ax] = q[:, ax].min(), q[:, ax].max(); w = [p[25, j] + R[25, j] @ x for x in e]; tip = e[int(w[1][1] < w[0][1])]; T = p[:, j] + np.einsum('nab,b->na', R[:, j], tip); T[s < .5] = np.nan
S = {'arrow point': (T, (255, 90, 60)), 'draw hand (right)': (p[:, IX['B_R_Finger2']], (255, 210, 60)), 'bow hand (left)': (p[:, IX['Bow']], (90, 200, 255)), 'hips': (p[:, IX['B_Pelvis']], (120, 220, 120)), 'head': (p[:, IX['B_Head']], (200, 200, 200))}; W = 900; k = 385; im = Image.new('RGB', (3 * W, W), (32, 34, 38)); D = ImageDraw.Draw(im); REL = 27
for i, (n, f) in enumerate((('from the victim: his right hand is on the left', lambda v: (v[0], v[2] - .02)), ('from his right side, the victim is on the right', lambda v: (-v[1] - .15, v[2] - .02)), ('from above, the victim is at the bottom', lambda v: (v[0], v[1] + 1.35)))):
    D.text((i * W + 12, 10), n, (255, 255, 255), font=F_)
    for m, (v, col) in S.items():
        z = [None if np.isnan(x).any() else (i * W + W / 2 + f(x)[0] * k, W - 30 - f(x)[1] * k * .95) for x in v]
        for u, (A, B) in enumerate(zip(z, z[1:])): A and B and D.line([A, B], fill=col, width=2)
        for u, A in enumerate(z):
            if A: r = 8 if u == REL else 3; D.ellipse([A[0] - r, A[1] - r, A[0] + r, A[1] + r], fill=(255, 255, 255) if u == REL else col); u % 4 == 0 and D.text((A[0] + 6, A[1] - 9), str(u), (235, 235, 235), font=F_)
for i, (m, (_, col)) in enumerate(S.items()): D.text((12 + i * 200, 34), m, col, font=F_)
D.text((12, 58), 'numbers = frames at 30 per second; white dot = frame 27, release', (255, 255, 255), font=F_); im.save(P / 'review/stopA/4_attack_paths.png')
u = T[~np.isnan(T[:, 0])]; print('arrow in hand frames', np.nonzero(s > .5)[0][[0, -1]], 'point at release', T[27 if s[27] > .5 else 26].round(3))
