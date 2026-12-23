"""head_src.py: the Meshy head (work/head_src.npz, made from the head masters) in her rest space: scale from eyes and chin, softer jaw, shorter chin, brows up. Used by new_head.py, head_paint.py.
load() -> v, f, uv, tex, hair, skin (masks over the triangles)."""
import numpy as np
from pathlib import Path
from PIL import Image
P = Path(__file__).resolve().parents[1]; K, DY, EZ = .244, -.040, 1.5979; ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); g1 = lambda x, c, s: np.exp(-((x - c) / s) ** 2)
def place(v): return v * K + [0, DY, EZ - .4056 * K]
def soften(v):
    """the lead's wishes on the placed head: lower face 5 % shorter, jaw corners and chin in, cheeks and the hollow under the eyes fuller, nose tip narrower and shorter, brows up (inner ends most)"""
    x, y, z = v.T; v = v.copy(); d = np.where(z < 1.552, (1.552 - z) * .055, 0); d = np.where(z < 1.496, .0031 * ss(1.462, 1.496, z), d); fr = 1 - ss(-.03, .01, y); v[:, 0] = x * (1 - .155 * g1(z, 1.518, .027) * ss(.016, .046, np.abs(x)) * fr) * (1 - .07 * g1(z, 1.500, .013) * (1 - ss(.022, .040, np.abs(x))) * (y < -.05))
    ax = np.abs(x); tip = ss(-.112, -.128, y) * (1 - ss(.016, .025, ax)); v[:, 0] *= 1 - .13 * g1(z, 1.561, .013) * tip; v[:, 1] += .0016 * g1(z, 1.563, .009) * tip; u = np.stack([x, y + .03], -1); u /= np.maximum(np.linalg.norm(u, axis=1), 1e-6)[:, None]; full = (.0034 * g1(ax, .041, .015) * g1(z, 1.551, .017) + .0013 * g1(ax, .026, .010) * g1(z, 1.5765, .007) + .0014 * g1(ax, .025, .007) * g1(z, 1.549, .012)) * (y < -.045); v[:, :2] += u * full[:, None]; d = d + .0017 * g1(z, 1.560, .010) * tip
    up = (.0024 + .0016 * (1 - ss(.012, .026, np.abs(x)))) * np.where(z < 1.611, g1(z, 1.611, .0062), g1(z, 1.611, .02)) * (y < -.06); v[:, 2] = z + d * fr + up; return v
def load():
    s = np.load(P / 'work/head_src.npz'); tex = np.asarray(Image.open(P / 'meshy/arc1_head_multi_v1/texture_urls_0_base_color.png').convert('RGB'), 'f4') / 255; v, f, uv = place(s['v'].astype(float)), s['f'], s['uv']; c = uv[f].mean(1); N = tex.shape[0]; col = tex[(c[:, 1] * (N - 1)).astype(int).clip(0, N - 1), (c[:, 0] * (N - 1)).astype(int).clip(0, N - 1)]; m = v[f].mean(1); x, y, z = m.T; r = col[:, 0] / np.maximum(col[:, 1], .02)
    lips = (np.abs(x) < .028) & (z > 1.518) & (z < 1.548) & (y < -.115); eye = (np.abs(x) < .050) & (np.abs(x) > .009) & (np.abs(z - 1.599) < .0115) & (y < -.09); nose = (np.abs(x) < .02) & (np.abs(z - 1.562) < .012) & (y < -.10); blue = col[:, 2] > col[:, 0]; hair = (r > 2.05) & ~lips & ~eye & ~nose & ~blue & (z > 1.44); skin = ~hair & ~blue & (z > 1.44) & (r < 2.6) | lips | eye | nose; return dict(v=v, f=f, uv=uv, tex=tex, hair=hair, skin=skin, col=col)
if __name__ == '__main__': s = load(); np.savez(P / 'work/head_al.npz', **{k: s[k] for k in ('v', 'f', 'uv', 'hair', 'skin', 'col')}); print('hair', int(s['hair'].sum()), 'skin', int(s['skin'].sum()))      # Blender has no PIL
