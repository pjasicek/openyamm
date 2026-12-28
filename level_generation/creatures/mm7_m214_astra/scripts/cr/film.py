"""Films of a clip in grey, without Blender. film.py out.png clip file.npz views f0:f1:step [cells per row] [size] ; views: front, eye (camera 1.6 m high, 3 m in front of her), right left above tq back, joined by commas. Every view is a block of rows."""
import sys
from view import *
from PIL import Image, ImageDraw
VW = dict(front=(0, 0, 0), eye=(0, 11.3, 3.06), right=(-90, 0, 0), left=(90, 0, 0), above=(0, 75, 0), tq=(-45, 5, 0), tql=(45, 5, 0), back=(180, 0, 0), backq=(-140, 5, 0))
def strip(M, c, clip, frames, views, per=8, res=330, size=2.15, at=(0, -.10, 1.0), mark=(), follow=False, zoom=None):
    out = []
    for vw in views:
        a, e, ps = VW[vw]; cells = []
        for f in frames:
            v, n = M.pose(c[clip + '|R'][f], c[clip + '|p'][f], float(c[clip + '|s'][f])); q = np.array(at, float)
            if follow: q[:2] += c[clip + '|p'][f][0][:2]
            if zoom is not None: q = c[clip + '|p'][f][RIG.ix[zoom]].copy()
            im = M.draw(v, n, a, e, q, size, res, 2, (), ps); im = Image.fromarray((np.clip(im, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(im); d.text((6, 4), f'{vw}  f{f}  {f / 30:.2f}', fill=(255, 90, 70) if f in mark else (255, 255, 200)); cells.append(np.array(im))
        while len(cells) % per: cells.append(np.full_like(cells[0], 60))
        out += [np.hstack(cells[i:i + per]) for i in range(0, len(cells), per)]
    return np.vstack(out)
if __name__ == '__main__':
    o, clip, fn, vs, fr = sys.argv[1:6]; per = int(sys.argv[6]) if len(sys.argv) > 6 else 8; size = float(sys.argv[7]) if len(sys.argv) > 7 else 2.15; zoom = sys.argv[8] if len(sys.argv) > 8 else None; c = np.load(fn); a, b, s = (int(x) for x in fr.split(':')); b = min(b, len(c[clip + '|R'])); M = Model(face=size < 1.2)
    im = strip(M, c, clip, range(a, b, s), vs.split(','), per, 330 if per > 5 else 480, size, mark=(33,) if clip == 'Attack' else (), zoom=zoom); Image.fromarray(im).save(o); print('PICTURE', o, im.shape)
