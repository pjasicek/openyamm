"""Step 5d: bake + fine relief = the normal map the pictures are painted over and compose.py starts from: work/<set>_normal1.png; prints how the UVs do."""
import sys
from tex import *
from PIL import Image
def relief(h, texel):                                      # height (m) on the UVs -> normal offsets x, y (y up)
    return np.stack([-(np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * texel), (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / (2 * texel)], -1)
def texel(s): q = geo(s); a = np.linalg.norm(np.cross(q['v'][q['f'][:, 1]] - q['v'][q['f'][:, 0]], q['v'][q['f'][:, 2]] - q['v'][q['f'][:, 0]]), axis=1).sum(); u = q['uv']; b = np.abs((u[:, 1, 0] - u[:, 0, 0]) * (u[:, 2, 1] - u[:, 0, 1]) - (u[:, 2, 0] - u[:, 0, 0]) * (u[:, 1, 1] - u[:, 0, 1])).sum(); return np.sqrt(a / b) / SIZE[s]
if __name__ == '__main__':
    for s in SIZE:
        N = SIZE[s]; im = Image.open(P / f'work/{s}_normal.png').convert('RGB'); a = np.asarray(im.resize((N, N), Image.BOX), 'f4') / 255 * 2 - 1; t = texel(s); face = raster(s)[0]
        ids = np.asarray(Image.open(P / f'work/{s}_id.png').convert('RGB')).copy(); nm_ = np.where(face >= 0, names(s)[face], '')      # neighbours' bake margins out: parts of one material get one colour
        for x in [x for x in np.unique(nm_) if x and x.split('.')[0] not in ('Trousers', 'Belt', 'Bracer', 'Scabbard', 'Eye', 'Sword', 'Frog')]: m_ = nm_ == x; ids[m_] = np.median(ids[m_], 0)
        Image.fromarray(ids).save(P / f'work/{s}_id1.png')
        if s == 'Body':
            r = relief(np.load(P / 'work/detail_Body.npz')['h'], t); m = face >= 0; edge = ~(m & np.roll(m, 1, 0) & np.roll(m, -1, 0) & np.roll(m, 1, 1) & np.roll(m, -1, 1)); r[edge] = 0; a[..., :2] += np.clip(r, -1.2, 1.2) * np.maximum(a[..., 2:], .3)
        a[..., 2] = np.maximum(a[..., 2], .05); a /= np.linalg.norm(a, axis=2)[..., None]; Image.fromarray(((a * .5 + .5) * 255 + .5).astype('u1')).save(P / f'work/{s}_normal1.png'); print(s, 'atlas', round(float((face >= 0).mean()), 3), 'texel mm', round(t * 1000, 2))
