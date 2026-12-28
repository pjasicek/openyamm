"""Does the hair obey gravity? For Hit, Death and Dead: angle of every beard and braid link and of the side strands from straight down (0 = hangs, 90 = level, more = points up), and how far the beard and braid stand off the body, from the exported GLB: gravity.py [clips]"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import read
from scipy.spatial import cKDTree
n = read.names; hair = {'beard': np.isin(n, ('Beard', 'Tip')), 'braid': np.isin(n, ('Plait', 'Tail', 'Tie'))}; body = np.isin(n, ('Hauberk', 'Belt', 'Yoke', 'Bark', 'Scales', 'Skin', 'Sleeve', 'Mantle', 'Apron', 'Buckle', 'Ring'))
ends = dict(beard=['Lock1', 'Lock2', 'Lock3'], braid=['Braid1', 'Braid2'], strandR=['WhiskerR'], strandL=['WhiskerL'])
for clip in sys.argv[1:] or ['Hit', 'Death', 'Dead']:
    ts, w = read.g.world(clip); V0 = read.V[:, :3] * 1000; B = read.ib; tip = {}
    for k, js in ends.items(): j = read.bones.index(js[-1]); own = np.flatnonzero((read.J == j).any(1) & ((read.W * (read.J == j)).sum(1) > .9)); o = own[V0[own, 1].argmin()]; tip[k] = np.r_[(np.linalg.inv(np.linalg.inv(B[j])) @ np.r_[read.V[o, :3], 1])[:3], 1]
    print(clip, ' t   | spine from upright | link angles from straight down: beard 1 2 3 | braid 1 2 | strands R L | farthest from the body mm: beard braid | lowest braid')
    for i in range(0, len(ts), 1 if clip == 'Hit' else 3):
        if clip == 'Dead' and i: break
        v = read.sample(w, i); P_ = {k: [w[j][i][:3, 3] * 1000 for j in js] + [(w[js[-1]][i] @ tip[k])[:3] * 1000] for k, js in ends.items()}
        an = {k: [np.degrees(np.arccos(np.clip(-(b - a)[1] / np.linalg.norm(b - a), -1, 1))) for a, b in zip(p[:-1], p[1:])] for k, p in P_.items()}; T = cKDTree(v[:len(n)][body]); far = {k: T.query(v[:len(n)][m])[0].max() for k, m in hair.items()}; up = np.degrees(np.arccos(np.clip(w['B_Spine2'][i][1, 1], -1, 1)))
        print(f"{ts[i]:5.3f} | {up:4.0f} | " + ' '.join(f'{x:4.0f}' for x in an['beard']) + ' | ' + ' '.join(f'{x:4.0f}' for x in an['braid']) + ' | ' + ' '.join(f'{an[k][0]:4.0f}' for k in ('strandR', 'strandL')) + f" | {far['beard']:4.0f} {far['braid']:4.0f} | {v[:len(n)][hair['braid']][:, 1].min():4.0f}")
