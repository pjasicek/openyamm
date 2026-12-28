"""The final mesh (flat shaded, own colours, no Blender) beside the native frame, with the sprite's outline drawn over the model: overlay.py <out.png> <Clip:frame=sprite frame> [views] -> rows: sprite, model with outline"""
import sys
from model_table import *
from native_sheets import load as nat
from PIL import Image, ImageDraw
import re
src = (P / 'scripts/glb_grey.py').read_text(); COL = eval(re.search(r'COL = (dict\(.*?\)\)); prims', src).group(1)); MN = [str(x) for x in g['mats']]; rgb = np.array([COL.get(m, (.5, .5, .5))[:3] for m in MN])
def draw(q, vw, z, box, bg=(105, 105, 105), ss=2, outline=None):
    x0, y0, x1, y1 = box; k = z * ss; im = Image.new('RGB', (int((x1 - x0) * k), int((y1 - y0) * k)), bg); d = ImageDraw.Draw(im); v = view(q, vw); dv = np.array([-U[vw][1], U[vw][0]]); dep = q[:, :2] @ dv; n = np.cross(q[F[:, 1]] - q[F[:, 0]], q[F[:, 2]] - q[F[:, 0]]); n = n / (np.linalg.norm(n, axis=1)[:, None] + 1e-9) * [1, 1, 1]
    lit = np.clip(np.abs(n @ np.array([.35 * U[vw][0] + .6 * dv[0], .35 * U[vw][1] + .6 * dv[1], .65])), 0, 1) * .75 + .3; px = np.stack([(v[:, 0] + 128 - x0) * k, (256 - v[:, 1] - y0) * k], 1); o = np.argsort(dep[F].mean(1))
    for i in o: c = np.clip((rgb[g['m'][i]] * lit[i]) ** (1 / 2.2) * 255, 0, 255).astype(int); d.polygon([tuple(a) for a in px[F[i]]], fill=tuple(int(a) for a in c))
    return im.resize((im.width // ss, im.height // ss), 1)
def edges(im, a, box, z):
    d = ImageDraw.Draw(im); m = np.pad(a[..., 3] > 0, 1); x0, y0 = box[:2]
    for y, x in zip(*np.nonzero(m)):
        X, Y = (x - 1 - x0) * z, (y - 1 - y0) * z
        for dx, dy, l in ((-1, 0, (0, 0, 0, z)), (1, 0, (z, 0, z, z)), (0, -1, (0, 0, z, 0)), (0, 1, (0, z, z, z))):
            if not m[y + dy, x + dx]: d.line((X + l[0], Y + l[1], X + l[2], Y + l[3]), fill=(255, 255, 0), width=1)
    return im
if __name__ == '__main__':
    out, what = sys.argv[1:3]; vs = [int(x) for x in (sys.argv[3] if len(sys.argv) > 3 else '01234')]; a_, sp = what.split('='); clip, fr = a_.split(':'); q = pose(clip, int(fr))[0]; z = int(sys.argv[4]) if len(sys.argv) > 4 else 5; cols = []
    # sideways shift per view: the sprite's own camera shift found by the joint solve
    for v in vs:
        a = nat(f'm628{sp}{v}'); y, x = np.nonzero(a[..., 3]); sh = np.round(T['shift'].get(sp, [0] * 5)[v]) if isinstance(T['shift'], dict) else 0; b = (int(x.min()) - 6, int(y.min()) - 6, int(x.max()) + 8, 256); q2 = q.copy(); q2[:, 0] += sh * U[v][0]; q2[:, 1] += sh * U[v][1]
        s = Image.new('RGB', (256, 256), (105, 105, 105)); s.paste(Image.fromarray(a), (0, 0), Image.fromarray(a)); s = s.crop(b).resize(((b[2] - b[0]) * z, (b[3] - b[1]) * z), 0); m = edges(draw(q2, v, z, b), a, b, z); c = Image.new('RGB', (s.width, s.height + m.height + 6)); c.paste(s, (0, 0)); c.paste(m, (0, s.height + 6)); cols.append(c)
    H_ = max(c.height for c in cols); S = Image.new('RGB', (sum(c.width + 6 for c in cols), H_)); x = 0
    for c in cols: S.paste(c, (x, 0)); x += c.width + 6
    S.save(out); print(S.size)
