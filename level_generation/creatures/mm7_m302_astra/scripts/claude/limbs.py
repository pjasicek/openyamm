"""limbs.py <glb> <out.jpg> [views=0,2,4] [h=1000]: sprite (HD restoration, native bitmap) and model at equal height with a ruler every 5 % of the height. Used to read limb widths."""
import json
from ren import *
a = [x for x in sys.argv[1:] if '=' not in x]; o = dict(x.split('=') for x in sys.argv[1:] if '=' in x); fig = Fig(a[0]); H = int(o.get('h', 1000)); nat = P.parent / 'mm7_m302'; atlas = Image.open(nat / 'atlas/base_0.png').convert('RGBA'); fr = json.loads((nat / 'manifest.json').read_text())['frames']; rows = []
def tight(im):
    A = np.array(im); im = im.crop(im.getbbox()); k = H / im.height; im = im.resize((round(im.width * k), H), Image.LANCZOS if im.height > 300 else Image.NEAREST); b = Image.new('RGB', (int(H * .74), H + 20), (196, 202, 206)); b.paste(im, ((b.width - im.width) // 2, 10), im); return ruler(b)
def ruler(b):
    d = ImageDraw.Draw(b)
    for i in range(0, 21):
        y = 10 + H * (1 - i / 20); d.line([(0, y), (b.width, y)], fill=(120, 60, 60) if i % 2 == 0 else (170, 160, 160)); d.text((2, y - 13), str(i * 5), fill=(90, 20, 20), font=FONT)
    return b
for i in [int(x) for x in o.get('views', '0,2,4').split(',')]:
    k = f'm302sa{i}'; n = Image.open(nat / 'native' / (k + '.png')).convert('RGBA'); q = np.array(n); q[(q == q[0, 0]).all(-1), 3] = 0; x, y, w, h = fr[k]['atlas_xywh']; X, N = fig.pose(fig.at('Standing', 0)); body = np.arange(len(X)) < len(fig.v); top = X[body, 1].max(); lo = X[body, 1].min(); hh = top - lo; az = -45 * i; c = cam(az, 0, (0, lo + hh / 2, 0), hh * (H + 20) / H); m = shot(X, N, fig.F, fig.col, c, (int(H * .74), H + 20))
    rows.append([tight(atlas.crop((x, y, x + w, y + h))), tight(Image.fromarray(q)), ruler(m)])
sheet([sum(rows, [])] if o.get('one') else rows, a[1])
