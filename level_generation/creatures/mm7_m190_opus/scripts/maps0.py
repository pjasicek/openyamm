"""Step 5d: bake + mail rings = the normal map the pictures are painted over and compose.py starts from: work/<set>_normal1.png; material colours as modelled:
work/<set>_id1.png (brows from the detailed face); prints how the UVs do."""
from tex import *
from PIL import Image
from scipy import ndimage
import ast, re, sys
def relief(h, texel):                                      # height (m) on the UVs -> normal offsets x, y (y up)
    return np.stack([-(np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * texel), (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / (2 * texel)], -1)
def texel(s): q = geo(s); a = np.linalg.norm(np.cross(q['v'][q['f'][:, 1]] - q['v'][q['f'][:, 0]], q['v'][q['f'][:, 2]] - q['v'][q['f'][:, 0]]), axis=1).sum(); u = q['uv']; b = np.abs((u[:, 1, 0] - u[:, 0, 0]) * (u[:, 2, 1] - u[:, 0, 1]) - (u[:, 2, 0] - u[:, 0, 0]) * (u[:, 1, 1] - u[:, 0, 1])).sum(); return np.sqrt(a / b) / SIZE[s]
COL = ast.literal_eval(re.search(r'COL = (\{.*?\})', (P / 'scripts/helpers.py').read_text(), re.S)[1])
def classes(s):
    """material name per texel; '' outside"""
    face = raster(s)[0]; own = face >= 0; fi = np.maximum(face, 0); c = np.where(own, mats(s)[fi], '').astype('U8'); pn = np.where(own, base(names(s))[fi], '')
    if s == 'Head':                                        # brows: hair on the detailed face
        i = np.asarray(Image.open(P / f'work/{s}_id.png').convert('RGB'), 'f4') / 255; k = [np.array(COL[x]) ** (1 / 2.2) for x in ('skin', 'hair')]; d = [np.abs(i - x).sum(2) for x in k]; b = (pn == 'Skin') & (d[1] < d[0]) & (raster(s)[1][..., 2] > 1.155); c[(pn == 'Skin')] = 'skin'; c[ndimage.binary_opening(b)] = 'brow'
    return c
if __name__ == '__main__':
    for s in sys.argv[1:] or SIZE:
        N = SIZE[s]; im = Image.open(P / f'work/{s}_normal.png').convert('RGB'); a = np.asarray(im.resize((N, N), Image.BOX), 'f4') / 255 * 2 - 1; t = texel(s); face = raster(s)[0]; c = classes(s); ids = np.zeros((N, N, 3), 'u1')
        for k in np.unique(c[face >= 0]): ids[c == k] = (np.array(COL['hair' if k == 'brow' else k]) ** (1 / 2.2) * 255).astype('u1')
        from tex import P as _; sys.path.insert(0, str(P.parent / 'claude_shared')); from gutter_fill import pad
        Image.fromarray(pad(ids, face >= 0)).save(P / f'work/{s}_id1.png'); print(s, {k: int((c == k).sum()) for k in np.unique(c[face >= 0])})
        if s == 'Body':
            r = relief(np.load(P / 'work/detail_Body.npz')['h'], t); m = face >= 0; edge = ~(m & np.roll(m, 1, 0) & np.roll(m, -1, 0) & np.roll(m, 1, 1) & np.roll(m, -1, 1)); r[edge] = 0; a[..., :2] += np.clip(r, -1.2, 1.2) * np.maximum(a[..., 2:], .3)
        a[..., 2] = np.maximum(a[..., 2], .05); a /= np.linalg.norm(a, axis=2)[..., None]; Image.fromarray(((a * .5 + .5) * 255 + .5).astype('u1')).save(P / f'work/{s}_normal1.png'); print(s, 'atlas', round(float((face >= 0).mean()), 3), 'texel mm', round(t * 1000, 2))
