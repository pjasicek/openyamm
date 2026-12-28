"""One set of pictures of the model in this root (before or now) for the correction sheet: cells.py <out dir>. Used by corrsheet.py."""
import sys, json
from boards import *
out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True); H = 760
S = at('Standing', 0); S[:, :2] -= c['Standing|p'][0, 0, :2]
def sv(n, i): i.save(out / f'{n}.png')
J = []
for d in ('front', 'q', 'side', 'qb', 'back'):
    J.append((f'legs_{d}', S, d, dict(center=(0, 0, .47), wide=1.0)))
    J.append((f'head_{d}', S, d, dict(center=(0, -.03, 1.50), wide=.62)))
    J.append((f'body_{d}', S, d, dict(center=(0, 0, .87), wide=1.86)))
J += [('head_top', S, 'top', dict(center=(0, -.03, 1.6), wide=.42)), ('head_high', S, unit(np.array([.5, -.75, .75])), dict(center=(0, -.03, 1.58), wide=.46)), ('face', S, 'front', dict(center=(0, -.03, 1.50), wide=.30)), ('armL', S, 'front', dict(center=(.34, 0, 1.05), wide=.62)), ('armR_side', S, 'side', dict(center=(-.3, -.1, 1.02), wide=.66)), ('armL_back', S, 'back', dict(center=(.34, 0, 1.05), wide=.62))]
for n, f in (('Attack', 12), ('Attack', 15), ('Attack', 18), ('Attack', 21), ('Attack', 24), ('Attack', 27), ('Attack', 30), ('Attack', 33), ('Attack', 36)):
    v = at(n, f); v[:, :2] -= c[n + '|p'][f, 0, :2]
    for d in ('side', 'front', 'back', 'q'): J.append((f'at{f}_{d}', v, d, dict(box=(-1.0, .95, -.05, 2.15))))
def one(j): n, v, d, k = j; sv(n, draw_(v, d, H, ao=6, **k))
with ThreadPoolExecutor(4) as ex: list(ex.map(one, J))
import posed
FJ_ = json.loads((P / 'scripts/fist.json').read_text())
for nm, closed in (('open', 0), ('fist', 1)):
    for s in 'LR':
        R = BR[None].copy()
        if closed: fingers(R, s, np.array(FJ_['hinge'], float), np.array(FJ_['base'], float) * ([1, 1, 1] if s == 'L' else [1, -1, -1]))
        rolls(R); halves(R); v = skin(R, fk(R, Bp[:1]))[0]; hh = ix[f'B_{s}_Hand']; HR = BR[hh]; q = Bp[hh] - HR[:, 0] * .075; m = np.isin(part, [i for i, n in enumerate(PARTS) if n in ('Hand.' + s, 'Bracer.' + s)])[FC].all(1)
        for k, d in enumerate((HR[:, 2], -HR[:, 2], HR[:, 1], -HR[:, 1])): sv(f'{nm}{s}{k}', draw_(v, d, 560, FC[m], MATS[m], up=HR[:, 0], center=q, wide=.26))
print('cells', out)
