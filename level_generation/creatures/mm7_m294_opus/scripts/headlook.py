"""Large head pictures against the head master with soft portrait light: headlook.py out.png [mesh=head] [views=front,tq,left] [res=900] [crop=x0,y0,x1,y1 of the front master] [grid=1] [add=hair,garments]"""
import sys
from PIL import Image, ImageDraw
from geo import *
import rast
S = json.loads((P / 'scripts/face.json').read_text()); o = dict(x.split('=', 1) for x in sys.argv[2:]); R = int(o.get('res', 900)); m = Mesh(); src = o.get('mesh', 'head')
for x in src.split(','): m.p |= Mesh.load(P / 'work' / (x + '.npz')).p
for x in filter(None, o.get('add', '').split(',')): m.p |= {k: q for k, q in Mesh.load(P / 'work' / (x + '.npz')).p.items()}
def soft(v, f, c, az, el, at, size, res, light):
    """colour x (key + fill + sky) with smooth normals and a small sheen"""
    return rast.portrait(v, f, c, az, el, at, size, res, light, paint=paint, n=NRM)
x0, y0, x1, y1 = map(float, o.get('crop', '290,140,990,840').split(',')); sz = (y1 - y0) * S['k']; at = (((x0 + x1) / 2 - 640) * S['k'], -.05, S['z0'] - ((y0 + y1) / 2 - 556) * S['k']); nm = [n for n in m.p if not n.startswith('Hand')]
v, f, c = m.tris(nm); cells = []; import normals; NRM = normals.mesh(m, nm) if 'Head' in m.p else None
paint = tint(m, nm) if 'tint' in o else None
def ma(n, b): i = Image.open(P / f'references_head/{n}.png').convert('RGBA'); return np.asarray(Image.alpha_composite(Image.new('RGBA', i.size, (110, 110, 110, 255)), i).convert('RGB').crop(tuple(int(q) for q in b)).resize((R, R), Image.LANCZOS)) / 255.
for w in o.get('views', 'front,tq,left').split(','):
    if w == 'master': im = ma('front', (x0, y0, x1, y1))
    elif w == 'mleft': im = ma('left', (502 - (x1 - x0) / 2, y0, 502 + (x1 - x0) / 2, y1))
    else: az, el = dict(front=(0, 0), tq=(-38, 3), tql=(38, 3), left=(90, 0), low=(0, -22), high=(0, 28)).get(w) or tuple(map(float, w.split(':'))); a_ = at if w == 'front' else (0, -.10 if w == 'left' else -.06, at[2]); im = soft(v, f, c, az, el, a_, sz, R, None)
    im = Image.fromarray((np.clip(im, 0, 1) * 255).astype('u1')); g = ImageDraw.Draw(im)
    if 'grid' in o and w in ('front', 'master'):
        st = int(o['grid'])
        for q in range(int(x0 // st + 1) * st, int(x1), st): X = (q - x0) / (x1 - x0) * R; g.line([(X, 0), (X, R)], fill=(90, 130, 200)); g.text((X + 2, 2), str(q), fill=(255, 255, 0))
        for q in range(int(y0 // st + 1) * st, int(y1), st): Y = (q - y0) / (y1 - y0) * R; g.line([(0, Y), (R, Y)], fill=(90, 130, 200)); g.text((2, Y + 2), str(q), fill=(255, 255, 0))
    cells.append(np.asarray(im) / 255.)
sheet(cells, int(o.get('cols', len(cells))), P / sys.argv[1])
