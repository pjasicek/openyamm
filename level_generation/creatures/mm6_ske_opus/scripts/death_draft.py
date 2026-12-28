"""First draft of his death on the stick skeleton: from his own stand into the picked fall, mirrored so that he tips to his right as in the sprite. Settings: work/death_draft.json."""
import json, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P / 'scripts'))
import retarget as T, moves as M, audition as A
from scipy.interpolate import PchipInterpolator as PC
from proxy import IX
FX = np.diag([-1., 1, 1])
def mirror(D):
    O = dict(D); w = lambda k: k[:-1] + ('R' if k[-1] == 'L' else 'L')
    for k in M.PTS + M.VEC: O[w(k)] = D[k] * [-1, 1, 1]
    for k in M.ROT: O[k] = FX @ D[k] @ FX
    O['cl0L'], O['cl0R'] = D['cl0R'] * [-1, 1, 1], D['cl0L'] * [-1, 1, 1]; return O
c = json.loads((P / 'work/death_draft.json').read_text()); n = c['n'] + 1; t = np.arange(n) / 30; S = M.rep(M.stand(), n); F = mirror(M.own(T.solve(T.donor(c['key'], c['clip'], times=PC(c['t'], c['s'])(t)))))
off = (S['foL'][0] + S['foR'][0]) / 2 - (F['foL'][0] + F['foR'][0]) / 2; F = M.shift(F, M.PTS, off * [1, 1, 0]); D = M.mix(S, F, M.ease(t, *c['in'])); lie = M.ease(t, *c['lie'])[:, None]; b = D['blR'] * [1, 1, 1 - .92 * lie[0, 0]]; D['blR'] = T.nz(D['blR'] * (1 - lie) + T.nz(D['blR'] * [1, 1, .05]) * lie)
q = T.solve(D); low = q['p'][:, :, 2].min(1); print('lowest joint mm', (low * 1000).round().astype(int)); A.fall('draft', q); J = json.loads((P / 'work/audition.json').read_text())['Death']; out = {'draft': (q['R'], q['p'])}
for k in ('0 installed', 'D', 'A'): x = T.take(*J[k][:5]); p = x['p'].copy(); p[..., :2] -= p[:1, :1, :2]; out[k] = (x['R'], p)
A.write('Death2', out); (P / 'work/film/hits_Death2.json').write_text(json.dumps({k: 0 for k in out}))
