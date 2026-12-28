"""handview.py <glb> <out.jpg> [look]: both hands from four sides in Standing beside native 0 and -180 (clay; with a look name: painted)"""
from ren import *
glb = sys.argv[1]
if len(sys.argv) > 3:
    sys.path.insert(0, str(D / 'tex')); import os; os.environ['GLB'] = glb; from stop_b import *; fig = cand(sys.argv[3]); draw = lambda c, s: fig.shot('Standing', 0, c, s)
else: fig = Fig(glb); X, N = fig.pose(fig.at('Standing', 0)); draw = lambda c, s: shot(X, N, fig.F, fig.col, c, s)
M = fig.at('Standing', 0); rows = []
for S in 'LR':
    m = M[f'B_{S}_Hand']; t = m[:3, 3] + m[:3, :3] @ [0, -.062, .012]; rows.append([label(draw(cam(a, 5, t, .24, 1.2), (560, 560)), f'{S} hand {a}') for a in ((0, 90, 180, -90))])
r = []
for i, (cx, cy) in ((0, (.78, .43)), (4, (.06, .43)), (1, (.80, .44)), (2, (.1, .44))):
    im = Image.open(P.parent / f'mm7_m302/native/m302sa{i}.png').convert('RGBA'); q = np.array(im); q[(q == q[0, 0]).all(-1), 3] = 0; im = Image.fromarray(q); im = im.crop(im.getbbox()); b = Image.new('RGB', (im.width + 60, im.height), (196, 202, 206)); b.paste(im, (30, 0), im); x = 30 + (im.width if cx > .5 else 0); x0 = x - 27 if cx > .5 else x - 3; y0 = int(im.height * (1 - .49)); r.append(label(b.crop((x0, y0, x0 + 30, y0 + 30)).resize((560, 560), 0), f'native {-45 * i}'))
sheet([r] + rows, sys.argv[2])
