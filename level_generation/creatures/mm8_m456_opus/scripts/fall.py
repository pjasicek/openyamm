"""Death: height (mm) of the lowest point of boots, hips and back, helmet, arms and of the whole body on every frame (no jump: something must stay near the floor)."""
from gates import *
G = {'boots': ('Boot', 'Sole'), 'hips': ('Legs', 'Belt'), 'back': ('Cuirass', 'Waist'), 'head': ('Guard', 'Crest', 'Band', 'Dome'), 'arms': ('Hand', 'Forearm')}
V = {k: np.unique(F_(*[n for n in PARTS if n.split('.')[0] in v])) for k, v in G.items()}
R, p = c['Death|R'], c['Death|p']
for f in range(len(R)):
    x = skin(R[f][None], p[f][None])[0]; o = {k: round(float(x[v][:, 2].min()) * 1000) for k, v in V.items()}
    if f < 46: print(f, f'{f / 30:.2f}', o, 'LOWEST', min(o.values()))
