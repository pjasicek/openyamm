"""Close views of one frame: peekpose.py <out> <clip> <frame> x,y,z size az:el ..."""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0]); from geo import *
from PIL import Image
o, c_, f, at, sz = sys.argv[1:6]; c = np.load(P / 'work/clips.npz'); f = int(f); b, s = skin(c[c_ + '|R'][f], c[c_ + '|p'][f]); at = c[c_ + '|p'][f, ix[at]] if at in ix else [float(x) for x in at.split(',')]
Image.fromarray((np.concatenate([render(b, s, *map(float, v.split(':')), at, float(sz), 560) for v in sys.argv[6:]], 1) * 255).astype('u1')).save(P / f'review/{o}.png')
