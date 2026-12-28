"""dark_measure.py <maps dir> [ramps.json] [levels bake dir]: brightest channel (sRGB) of the paint as the game shows it, per piece and tier: 5 / 50 / 95 % and share below 16 and 32, weighed by surface. LOD0 from <maps dir>; with a third argument LOD1 to LOD3 from that folder and work/reduce/u?.npz."""
import sys, json; from pathlib import Path; H = Path(__file__).resolve().parent; sys.path[:0] = [str(H / 'reduce'), str(H), str(H.parents[1] / 'claude_shared')]
from geo import *; import src as S0; from PIL import Image; import tier_textures as TT
D = Path(sys.argv[1]); ramps = json.load(open(sys.argv[2] if len(sys.argv) > 2 else D / 'ramps.json'))['materials'][0]['ramps']; pic = lambda f, m='RGB': np.asarray(Image.open(f).convert(m), 'f8') / 255; rng = np.random.default_rng(1); b = rng.dirichlet([1, 1, 1], 24)
def tiers(base, mask):
    n = base.shape[0]; m = np.stack([np.asarray(Image.fromarray((mask[..., c] * 255).astype('u1')).resize((n, n), Image.BILINEAR), 'f8') / 255 for c in range(4)], -1); return {t[-1]: TT.apply(base, m, r) for t, r in ramps.items()}
def show(title, tex, X, uv, lab, only=None):
    ar = np.linalg.norm(np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]), axis=1); q = np.einsum('sk,fkc->fsc', b, uv); print(title); q[..., 1] = 1 - q[..., 1]
    for n in ['ALL'] + sorted(set(lab)):
        if only and n != 'ALL' and not any(n.startswith(o) for o in only): continue
        f = np.arange(len(lab)) if n == 'ALL' else np.flatnonzero(lab == n); r = []
        for t, a in tex.items(): S = a.shape[0]; v = a.max(-1)[(q[f, :, 1] * S).astype(int) % S, (q[f, :, 0] * S).astype(int) % S].ravel() * 255; w = np.repeat(ar[f], 24); o = np.argsort(v); c = np.cumsum(w[o]) / w.sum(); r.append(f"{t} {'/'.join('%3.0f' % v[o][np.searchsorted(c, x)] for x in (.05, .5, .95))} <16 {100 * (w * (v < 16)).sum() / w.sum():4.1f} <32 {100 * (w * (v < 32)).sum() / w.sum():4.1f}")
        print(f'  {n:14s}', ' | '.join(r))
if __name__ == '__main__':
    x = S0.V[S0.FC]; lab = S0.FN.astype('U20').copy(); i0 = int((S0.SHEET == 'Body').sum()); IN = np.array(json.load(open(P / 'work/mouth_faces.json'))); lab[i0 + IN if S0.SHEET[-1] == 'Head' else IN] = 'InnerLips'; k = S0.SHEET == 'Body'
    show('LOD0 body, tiers', tiers(pic(D / 'm468_basecolor.png'), pic(D / 'm468_region_mask.png', 'RGBA')), x[k], S0.UV[k], lab[k], ['Trousers', 'Vest', 'Cap', 'Belt', 'Web', 'Tufts', 'Torso']); show('LOD0 head', {'': pic(D / 'm468_head_basecolor.png')}, x[~k], S0.UV[~k], lab[~k])
    if len(sys.argv) > 3:
        for l in (1, 2, 3):
            g = np.load(P / f'work/reduce/u{l}.npz'); Q = Path(sys.argv[3])
            for w in ('Body', 'Head'): i = g['fid_' + w]; s = 'm468' if w == 'Body' else 'm468_head'; a = pic(Q / f'L{l}_{s}_basecolor.png'); show(f'LOD{l} {w}', tiers(a, pic(Q / f'L{l}_{s}_region_mask.png', 'RGBA')) if w == 'Body' else {'': a}, g['v'][g['f'][i]], g['uv_' + w], g['lab'][i].astype('U20'), ['Trousers', 'Vest', 'Cap', 'Belt', 'Mouth', 'Gum'])
