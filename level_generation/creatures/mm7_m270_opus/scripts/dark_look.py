"""dark_look.py <out.png> maps=<dir,dir> px= zoom= size= tier=0,1,2 levels=0 spec..: far_view pictures with other maps folders side by side (LOD0; far levels read work/reduce/maps). spec = clip:frame:az:el[:dx,dy,dz], or head:clip:frame:az:el for a head close up.
Prints the share of the figure's pixels whose brightest channel is below 16 and below 32."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); import far_view as V; from far_view import *
o = dict(a.split('=', 1) for a in sys.argv[2:] if '=' in a); S_ = [a.split(':') for a in sys.argv[2:] if '=' not in a]; px, zoom = int(o.get('px', 550)), float(o.get('zoom', 1)); rows = []; HD = NM.index(o.get('head', 'B_Head')) if o.get('head', 'B_Head') in NM else [i for i, n in enumerate(NM) if 'Head' in n][0]
for t in [int(x) for x in o.get('tier', '0').split(',')]:
    r = []
    for s in S_:
        for d in o.get('maps', str(P / 'work/maps')).split(','):
            for l in o.get('levels', '0').split(','):
                V.M = Path(d); V._T.clear(); V.O = Path(d) if 'far' in o and l != '0' else P / 'work/reduce'; m = V.level(l, t); h = s[0] == 'head'; q = s[1:] if h else s; R, p = at(q[0], float(q[1])); c = (p[HD] + np.array([0, 0, float(o.get('up', .05))])) if h else centre(p, q[0] == 'Dead'); c = c + (np.array([float(x) for x in q[4].split(',')]) if len(q) > 4 else 0); size = float(o.get('hsize', .42)) if h else float(o.get('size', 2.05)); n = int(o.get('hpx', 560)) if h else int(round(size * px / 1.9)); z = []
                a, _ = picture(m, [pose(x, R, p) for x in m], float(q[2]), float(q[3]), c, size, n, 4, z=z); fig = z[0].reshape(n, 4, n, 4).min((1, 3)) < 1e8; e = (enc(np.clip(a, 0, 1)) * 255); mx = e.max(2)[fig]; im = Image.fromarray(e.astype('u1')); im = im.resize((int(n * zoom),) * 2, Image.LANCZOS if zoom < 1 else 0); ImageDraw.Draw(im).text((4, 4), f'{Path(d).parent.name if Path(d).name == "maps" else Path(d).name} LOD{l} tier {"ABC"[t]} {":".join(s)}', fill=(255, 255, 0)); r.append(np.asarray(im)); print(f'{Path(d).parent.name}/{Path(d).name} LOD{l} {"ABC"[t]} {":".join(s):28s} below 16: {np.mean(mx < 16) * 100:5.1f} %  below 32: {np.mean(mx < 32) * 100:5.1f} %')
    H = max(x.shape[0] for x in r); rows.append(np.hstack([np.pad(x, ((0, H - x.shape[0]), (0, 0), (0, 0))) for x in r]))
W = max(x.shape[1] for x in rows); Image.fromarray(np.vstack([np.pad(x, ((0, 0), (0, W - x.shape[1]), (0, 0))) for x in rows])).save(sys.argv[1])
