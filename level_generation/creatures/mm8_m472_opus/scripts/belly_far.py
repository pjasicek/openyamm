"""belly_far.py <old glb> <new glb>: the images inside the two files against each other: texels that differ, and for the far atlases how many of them lie on triangles away from the belly. Writes review/D_far.png."""
import io, json, struct, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from belly_same import load, acc
P = Path(__file__).resolve().parents[1]; A, B = load(sys.argv[1]), load(sys.argv[2]); tiles = []
def img(g, k): v = g[0]['bufferViews'][g[0]['images'][k]['bufferView']]; o = v.get('byteOffset', 0); return np.asarray(Image.open(io.BytesIO(g[1][o:o + v['byteLength']])).convert('RGBA'), int)
sys.path.insert(0, str(P / 'scripts')); import raster
for k, i in enumerate(A[0]['images']):
    a, b = img(A, k), img(B, k); d = np.abs(a - b).max(2); t = f"{i['name']:36s} {a.shape[1]:4d} differ {int((d > 0).sum()):6d}"
    l = next((n for n in (2, 3) if f'_lod{n}_' in i['name']), None)
    if l and (d > 0).any():
        m = next(m for m in B[0]['meshes'] if m['name'].endswith(f'LOD{l}')); p = m['primitives'][0]; F = acc(B, p['indices']).reshape(-1, 3); V = acc(B, p['attributes']['POSITION']); U = acc(B, p['attributes']['TEXCOORD_0']); S = len(d); own = np.zeros((S, S), bool); bel = own.copy()
        T = V[F]; w = ((T[..., 1] > 1.0) & (T[..., 1] < 1.30)).any(1) & (np.abs(T[..., 0]) < .2).all(1) & (T[..., 2] > -.05).any(1)
        for j, r, c, _ in raster.tri_raster(U[F] * S, S, S, 0): own[r, c] = True; bel[r, c] |= w[j]
        o = (d > 0) & own & ~nd.binary_dilation(bel, iterations=1); t += f'  on the figure away from the belly {int(o.sum())}, max {int(d[o].max()) if o.any() else 0}'
        if 'basecolor' in i['name']: q = np.stack([np.clip(d * 5, 0, 255), a[..., 1] // 2, a[..., 1] // 2], -1).astype('u1'); q[o] = [255, 255, 0]; tiles.append(Image.fromarray(q).resize((900, 900), 0))
    print(t)
if tiles: s = Image.new('RGB', (900 * len(tiles), 900)); [s.paste(x, (900 * j, 0)) for j, x in enumerate(tiles)]; s.save(P / 'review/D_far.png')
