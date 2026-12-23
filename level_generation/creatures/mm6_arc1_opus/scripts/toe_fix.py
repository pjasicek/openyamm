"""toe_fix.py: after the UV freeze: the toe of each boot is drawn forward and down onto its sole (it stood open like a mouth). Only positions change, 8 corners a boot; UVs, weights and paint stay.
Reads and writes work/rig_split.npz and work/geo_{Body,Head}.npz; the state before is in work/stateB0/. Running it twice does nothing."""
import numpy as np
from pathlib import Path
P = Path(__file__).resolve().parents[1]; g = dict(np.load(P / 'work/rig_split.npz')); PT = np.array([str(x) for x in g['parts']]); 
MOVE = {'Boot.L': [((.178, -.1609, .0363), (.176, -.1735, .0235)), ((.1514, -.1594, .0506), (.1514, -.1665, .0495)), ((.1873, -.153, .0506), (.1873, -.1590, .0495)), ((.1466, -.149, .0402), (.1465, -.1665, .0225)),
                   ((.1285, -.1475, .0268), (.1340, -.1550, .0205)), ((.1937, -.1532, .0218), (.1928, -.1605, .0225)), ((.1416, -.14, .0254), (.1416, -.14, .017)), ((.1607, -.1303, .0262), (.1607, -.1303, .017))],
        'Boot.R': [((-.1616, -.1642, .0368), (-.1615, -.1755, .0235)), ((-.1499, -.1593, .0503), (-.1499, -.1665, .0495)), ((-.1877, -.1531, .0502), (-.1877, -.1590, .0495)), ((-.1859, -.1459, .0359), (-.1905, -.1580, .0225)),
                   ((-.1423, -.1649, .0245), (-.1423, -.1695, .0215)), ((-.1359, -.1599, .0383), (-.1335, -.1570, .0290)), ((-.1624, -.1441, .0258), (-.1624, -.1441, .017)), ((-.1815, -.122, .0251), (-.1815, -.122, .017))]}
for n, moves in MOVE.items():
    k = np.nonzero(g['part'] == list(PT).index(n))[0]; X = g['v'][k].copy()
    for a, b in moves:
        d = np.linalg.norm(X - a, axis=1); hit = k[np.linalg.norm(X - X[d.argmin()], axis=1) < 1e-5]
        if d.min() > 2e-4: print(n, a, 'not found, already moved?', (d.min() * 1000).round(1), 'mm'); continue
        g['v'][hit] = b; print(n, a, '->', b, len(hit))
np.savez_compressed(P / 'work/rig_split.npz', **g)
for w in ('Body', 'Head'): q = dict(np.load(P / f'work/geo_{w}.npz')); q['v'] = g['v']; np.savez(P / f'work/geo_{w}.npz', **q)
