"""Measures cloudy paint: splotch.py <out.json> name=<maps dir>|name=<file.glb> ... [tier=a|b|c]. Base colour alone, no light, brightness as shown on screen (0..1), on points spread evenly over the skin; blurred on the surface with 25 mm (full width of a Gauss curve), divided by the same with 150 mm. Spread = p5 to p95 of that ratio per body part, and over the skin that is not a drawn edge. The pale skin (mask B) is left out of both blurs.
load(what, tier) -> dict(p, n, val, part, keep); ratio(d) -> per point; also used by cause.py."""
import io, json, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree
import oldglb
P = Path(__file__).resolve().parents[1]; L = np.array([.2126, .7152, .0722]); lin = lambda v: np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4); enc = lambda v: np.where(v <= .0031308, v * 12.92, 1.055 * np.maximum(v, 0) ** (1 / 2.4) - .055)
GROUP = [('Finger', None), ('Hand', None), ('Foot', None), ('Toe', None), ('Tail', None), ('UpperArm', 'upper arm'), ('Forearm', 'forearm'), ('Clavicle', 'trunk'), ('Thigh', 'thigh'), ('Calf', 'calf'), ('Neck', 'head, neck'), ('Head', 'head, neck'), ('Spine', 'trunk'), ('Pelvis', 'trunk')]
def group(n): return next((g for k, g in GROUP if k in n), None)
def glb(path, tier='a'):
    """v (Z up), f, corner uv and corner colour picture per primitive"""
    g = oldglb.Glb(path); m = next(x for x in g.N if 'mesh' in x and 'skin' in x)['mesh']; J = [g.N[k]['name'] for k in g.sk['joints']]; o = []; img = lambda t: np.asarray(Image.open(io.BytesIO((lambda b: g.b[b.get('byteOffset', 0):b.get('byteOffset', 0) + b['byteLength']])(g.j['bufferViews'][g.j['images'][g.j['textures'][t]['source']]['bufferView']]))))
    vi = [x['name'][-1] for x in g.j['extensions']['KHR_materials_variants']['variants']].index(tier)
    for p in g.j['meshes'][m]['primitives']:
        a = p['attributes']; mt = next(x['material'] for x in p['extensions']['KHR_materials_variants']['mappings'] if vi in x['variants']); M = g.j['materials'][mt]; c = lin(img(M['pbrMetallicRoughness']['baseColorTexture']['index'])[..., :3] / 255.); e = M['extras']; H, W = c.shape[:2]; w = np.stack([np.asarray(Image.fromarray(img(e['openyamm_region_mask']['index'])[..., k]).resize((W, H), Image.BILINEAR), float) / 255 for k in range(3)], -1); lum = c @ L; q = c.copy()
        for i, r in enumerate(e['openyamm_region_ramps']): x = np.linspace(*r['range'], len(r['colors'])); r = np.array(r['colors']); q += w[..., i, None] * (np.stack([np.interp(lum, x, r[:, j]) for j in range(3)], -1) - q)
        v = g.acc(a['POSITION']); n = g.acc(a['NORMAL']); Y = lambda v: np.stack([v[:, 0], -v[:, 2], v[:, 1]], -1); jt = g.acc(a['JOINTS_0']).astype(int); wt = g.acc(a['WEIGHTS_0']); o.append(dict(v=Y(v), n=Y(n), f=g.acc(p['indices']).astype(int).reshape(-1, 3), uv=g.acc(a['TEXCOORD_0']), col=q, w=w, bone=np.array(J)[jt[np.arange(len(jt)), wt.argmax(1)]]))
    return o
def maps(d, tier='a'):
    d = Path(d); r = np.load(P / 'work/frozen/rig.npz'); o = []; J = np.array([str(x) for x in r['names']]); b = J[r['w'].argmax(1)]
    for w, s in (('Body', 'gog'), ('Head', 'gog_head')):
        g = np.load(P / f'work/frozen/geo_{w}.npz'); c = lin(np.asarray(Image.open(d / f'tier_{s}_{tier}.png').convert('RGB')) / 255.); H = c.shape[0]; m = np.stack([np.asarray(x.resize((H, H), Image.BILINEAR), float) / 255 for x in Image.open(d / f'{s}_region_mask.png').split()[:3]], -1); f = g['f']; o.append(dict(v=r['v'][f.ravel()], n=g['n'].reshape(-1, 3), f=np.arange(f.size).reshape(-1, 3), uv=g['uv'].reshape(-1, 2) * [1, -1] + [0, 1], col=c, w=m, bone=b[f.ravel()]))
    return o
def points(o, N=420000, seed=3):
    g = np.random.default_rng(seed); T = sum(np.linalg.norm(np.cross(q['v'][q['f'][:, 1]] - q['v'][q['f'][:, 0]], q['v'][q['f'][:, 2]] - q['v'][q['f'][:, 0]]), axis=1).sum() for q in o); R = []
    for q in o:
        v, f = q['v'], q['f']; A = np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1); n = int(N * A.sum() / T); t = g.choice(len(f), n, p=A / A.sum()); b = g.dirichlet((1, 1, 1), n); pick = lambda x: (x[f[t]] * b[..., None]).sum(1); uv = pick(q['uv']); H, W = q['col'].shape[:2]; x, y = (np.clip((uv[:, 0] % 1) * W, 0, W - 1).astype(int), np.clip((uv[:, 1] % 1) * H, 0, H - 1).astype(int)); nn = pick(q['n']); R.append((pick(v), nn / np.linalg.norm(nn, axis=1)[:, None], enc(np.clip(q['col'][y, x] @ L, 0, 1)), q['w'][y, x], q['bone'][f[t, b.argmax(1)]], q['col'][y, x]))
    p, n, val, w, bone, col = (np.concatenate(x) for x in zip(*R)); G = {b: group(b) for b in np.unique(bone)}; h = p[:, 2].max(); return dict(p=p, n=n, val=val, w=w, part=np.array([G[b] or '' for b in bone]), keep=(w.sum(1) > .5) & (w[:, 2] < .25), col=col)
def blur(p, n, x, k, at, na, s, lim=2.2, chunk=4000):
    T = cKDTree(p[k]); q, m, y = p[k], n[k], x[k]; o = np.full(len(at), np.nan)
    for a in range(0, len(at), chunk):
        nb = T.query_ball_point(at[a:a + chunk], lim * s, workers=8); l = np.array([len(i) for i in nb]); j = np.concatenate([np.asarray(i, int) for i in nb]); r = np.repeat(np.arange(len(nb)), l); w = np.exp(-((q[j] - at[a:a + chunk][r]) ** 2).sum(1) / (2 * s * s)) * np.clip((m[j] * na[a:a + chunk][r]).sum(1), 0, 1); W = np.bincount(r, w, len(nb)); o[a:a + chunk] = np.where(W > 0, np.bincount(r, w * y[j], len(nb)) / np.maximum(W, 1e-9), np.nan)
    return o
def ratio(d, step=9, scale=1.):
    """at every step-th kept point: narrow / wide blur"""
    i = np.flatnonzero(d['keep'])[::step]; far = np.zeros(len(d['p']), bool); far[::12] = True; a = blur(d['p'], d['n'], d['val'], d['keep'], d['p'][i], d['n'][i], .025 / 2.355 * scale); b = blur(d['p'], d['n'], d['val'], d['keep'] & far, d['p'][i], d['n'][i], .150 / 2.355 * scale); return i, a / b, a
def table(d, i, r):
    o = {}
    for g in ('trunk', 'upper arm', 'forearm', 'thigh', 'calf', 'head, neck'):
        q = r[(d['part'][i] == g) & np.isfinite(r)]; o[g] = [round(float(x) * 100 - 100, 1) for x in np.percentile(q, [5, 95])]
    q = r[(d['part'][i] != '') & np.isfinite(r)]; o['all'] = [round(float(x) * 100 - 100, 1) for x in np.percentile(q, [5, 95])]; o['below -12 %'] = round(float((q < .88).mean()) * 100, 1); return o
def load(x, tier='a'): d = points(glb(x, tier) if str(x).endswith('.glb') else maps(x, tier)); return d
if __name__ == '__main__':
    kw = dict(a.split('=', 1) for a in sys.argv[2:]); t = kw.pop('tier', 'a'); R = {}
    for k, x in kw.items(): d = load(x, t); i, r, a = ratio(d); R[k] = table(d, i, r); print(f'{k:12s}', '  '.join(f'{g} {v[0]:+.0f}..{v[1]:+.0f}' if isinstance(v, list) else f'{g}: {v} %' for g, v in R[k].items()), flush=True)
    Path(sys.argv[1]).write_text(json.dumps(R, indent=1))
