"""Before and after pictures F6 to F15 for CLAUDE_FIXES.md: the old sculpt (work/astra_last/sculpt.npz) beside the new parts, same camera and light; clips from fixclips/blow drawn on the present GLB."""
import sys; sys.argv = sys.argv[:1]; sys.path.insert(0, __file__.rsplit('/', 1)[0])
import shot; from shot import *
from PIL import Image as I_
O = str(W.parent / 'review/claude/fixes') + '/'; O = O if __import__('os').path.isdir(O) else '/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_mer1_astra/review/claude/fixes/'
d = np.load('/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_mer1_astra/work/astra_last/sculpt.npz'); old = {k[:-2]: (d[k] * .001 if np.abs(d[k]).max() > 20 else d[k], d[k[:-2] + '_f'], 'x') for k in d.files if k.endswith('_v')}; print(sorted(old))
names = [f.stem for f in sorted((W / 'parts').glob('*.npz'))]; new = {n: load(n) for n in names}; new = {n: (p.v, p.f, p.m) for n, p in new.items()}; NC = ('Club',)
A = [v for k, v in old.items() if k not in NC]; B = [v for k, v in new.items() if k not in NC]
def pair(n, dr, c, w, a=A, b=B):
    for t, ms in (('before', a), ('after', b)): im = I_.fromarray(small(view(ms, dr, h=1500, ao=6, center=c, wide=w, plain=True))); im.save(f'{O}F{n}_{t}.jpg', quality=82); print(f'{O}F{n}_{t}.jpg', im.size)
pair(6, (-.5, -1, .1), (0, -.1, 1.10), .95); pair(7, (-.3, -1, .1), (0, -.1, .36), .62); pair(8, (-.4, -1, .3), (0, -.08, 1.43), .5); pair(9, (-.15, -1, .1), (-.06, -.22, .93), .5); pair(10, (-.7, -1, .15), (0, -.05, .16), .62); pair(11, (-1, 0, .02), (0, -.04, 1.05), 1.1); pair(12, (0, 1, .05), (0, .1, 1.12), .85)
pair(13, (-1, -.3, 0), (*np.mean([new['Club'][0].min(0)[:2], new['Club'][0].max(0)[:2]], 0), float(new['Club'][0][:, 2].mean())), .75, [old['Club']] if 'Club' in old else A, [new['Club']])
