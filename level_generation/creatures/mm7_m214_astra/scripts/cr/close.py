"""Close-ups of a posed frame: close.py out.png clip frame joint:az:el:size[:dx,dy,dz] ... [per=4]"""
import sys
from view import *
from PIL import Image, ImageDraw
o, k, f = sys.argv[1], sys.argv[2], int(sys.argv[3]); per = 4; M = Model(); c = np.load(P / 'work/cr/clips.npz'); v, n = M.pose(c[k + '|R'][f], c[k + '|p'][f], 1.); im = []
for q in sys.argv[4:]:
    if q.startswith('per='): per = int(q[4:]); continue
    j, a, e, s, *r = q.split(':'); at = c[k + '|p'][f][RIG.ix[j]] + (np.array([float(x) for x in r[0].split(',')]) if r else 0); i = Image.fromarray((np.clip(M.draw(v, n, float(a), float(e), at, float(s), 640, 2, ('Arrow.live',), 0), 0, 1) * 255).astype('u1')); ImageDraw.Draw(i).text((6, 4), f'{j} {a} {e}', fill=(255, 255, 200)); im.append(np.array(i))
while len(im) % per: im.append(np.full_like(im[0], 60))
Image.fromarray(np.vstack([np.hstack(im[i:i + per]) for i in range(0, len(im), per)])).save(o)
