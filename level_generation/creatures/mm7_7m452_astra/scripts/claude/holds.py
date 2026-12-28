"""holds.py <clips> [clip]: distance (mm) of the grip point of each hand from the middle of the shaft, its place along the shaft, and the jump of the wrist per frame"""
from solve import *
g = np.load(sys.argv[1])
for c in sorted({k.split('|')[0] for k in g.files}):
    if len(sys.argv) > 2 and c != sys.argv[2]: continue
    r, p = g[c + '|R'].astype(float), g[c + '|p'].astype(float); ax = r[:, IX['Sword']][:, :, 0]; o = p[:, IX['Sword']]
    for s in 'LR':
        h = p[:, IX[f'B_{s}_Hand']] + np.einsum('nij,j->ni', r[:, IX[f'B_{s}_Hand']], A([0, GRIP, PAD * (-1 if s == 'L' else 1)])); t = ((h - o) * ax).sum(1); d = np.linalg.norm(h - o - ax * t[:, None], axis=1) * 1e3; f = r[:, IX[f'B_{s}_Forearm']]; q = np.swapaxes(f, 1, 2) @ r[:, IX[f'B_{s}_Hand']]; j = np.degrees(Ro.from_matrix(np.swapaxes(q[:-1], 1, 2) @ q[1:]).magnitude()) if len(r) > 1 else A([0]); print(f'{c:9s}{s} off the wood max {d.max():.0f} mm; frames over 6 mm: {np.flatnonzero(d > 6).tolist()[:40]}; along {t.min():.3f}..{t.max():.3f}; wrist jump max {j.max():.0f} deg at {j.argmax()}')
