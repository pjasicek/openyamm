"""limbs.py grid <out>            : native bitmap (front sa0, his right side sa2 as in overlay.py) and the model at equal scale, enlarged, with a grid every 10 cm (x from the middle of the feet, z from the sole)
limbs.py table <sections.json>   : widths across the limb in cm. A section is [name, view, x, z, angle of the cut] for the sprite and [x, z, angle] for the model; the cut runs from the
given middle outwards in both directions until the limb ends (sprite: change of material or background, sub-pixel by half a pixel; model: silhouette of that limb alone)"""
import sys, json; MODE, ARG = sys.argv[1], sys.argv[2]; from pathlib import Path; W = str(Path(__file__).resolve().parents[2] / 'work/claude') + '/'; sys.argv = ['x', W + 'rig.npz', W + 'bill.npz', W + 'clips.npz', 'x']
import overlay as O; from kit import *; from PIL import Image, ImageDraw
VW = {'front': ('7m452sa0', 0), 'side': ('7m452sa2', -90), 'back': ('7m452sa4', 180)}; ZT = 1.85; XW = .75
def spr(n):
    x, m = O.sprite(n); g = (x[..., 1].astype(int) > x[..., 0] + 8) & (x[..., 1].astype(int) > x[..., 2] + 25) & m; top = np.nonzero(g.sum(1) > 4)[0][0]; k = O.crown / (len(x) - top); ft = np.nonzero(m[int(len(x) * .97):].any(0))[0]; return x, m, k, (ft.min() + ft.max() + 1) / 2
def model(az, tags=None, H=1850, joints=None):
    s = np.ones(len(O.f), bool) if tags is None else np.isin(O.body.tag, tags); f = O.f if tags is None else O.body.f[s]; c = O.col if tags is None else O.col[:len(O.body.f)][s]
    if joints: k = O.body.w[:, [i for i, n in enumerate(O.body.names) if n in joints]].sum(1); q = k[f].mean(1) > .5; f, c = f[q], c[q]
    fv = O.body.f[np.isin(O.body.tag, ['SoleL', 'SoleR'])].ravel(); rr = fast.view_axes(az, 0)[0]; fx = O.v[fv] @ rr; cx = (fx.min() + fx.max()) / 2; return fast.draw(O.V, f, c, az, 0, list(rr * cx + np.array([0, 0, ZT / 2])), ZT, H, 1), H / ZT
if MODE == 'grid':
    out = []
    for vn in ('front', 'side'):
        n, az = VW[vn]; x, m, k, cx = spr(n); S = 700; H = int(ZT * S); Wd = int(2 * XW * S); im = np.zeros((H, Wd, 3), 'u1') + 70; zz, xx = np.mgrid[0:H, 0:Wd]; px = np.floor(((xx / S - XW) / k) + cx).astype(int); py = np.floor(len(x) - (ZT - zz / S) / k).astype(int); ok = (px >= 0) & (px < x.shape[1]) & (py >= 0) & (py < len(x)); ok[ok] &= m[py[ok], px[ok]]; im[ok] = np.clip(x[py[ok], px[ok]].astype(int)[:, :3] * 1.5 + 12, 0, 255)
        q, s = model(az); q = np.asarray(Image.fromarray((q * 255).astype('u1')).resize((H, H), Image.LANCZOS)); a = (H - Wd) // 2; q = q[:, max(a, 0):max(a, 0) + Wd]
        for z in (im, q):
            z = Image.fromarray(np.array(z)); d = ImageDraw.Draw(z)
            for i in range(-7, 8): d.line([((i * .1 + XW) * S, 0), ((i * .1 + XW) * S, H)], fill=(120, 120, 0) if i else (200, 60, 60)); d.text(((i * .1 + XW) * S + 2, 2), str(i * 10), fill=(255, 255, 0))
            for i in range(0, 18): d.line([(0, (ZT - i * .1) * S), (Wd, (ZT - i * .1) * S)], fill=(120, 120, 0)); d.text((2, (ZT - i * .1) * S - 11), str(i * 10), fill=(255, 255, 0))
            out.append(np.array(z))
    w = min(o.shape[1] for o in out); Image.fromarray(np.concatenate([o[:, :w] for o in out], 1)).save(ARG); print('PICTURE', ARG)
def cls(x):
    r, g, b = x[:3].astype(int)
    if g > r + 3 and g > b + 6: return 'g'      # before the black: skin in shadow is dark green
    if r + g + b < 60: return 'k'
    if b > r + 5: return 'b'
    if r > g + 34 and abs(g - b) < 25: return 'r'
    if r > b + 18: return 'o'
    return 'f'
def cut(im, sc, x, z, an, okf, step=.0005):
    """runs outwards from (x, z) in metres; okf(px, py) says whether the limb goes on"""
    d = np.array([math.cos(math.radians(an)), math.sin(math.radians(an))]); e = []
    for s in (-1, 1):
        t = 0.
        while t < .25 and okf(x + d[0] * s * t, z + d[1] * s * t): t += step
        e.append(t)
    return sum(e) * 100, e
if MODE == 'table':
    CUTS = []; import math; S = json.loads(Path(ARG).read_text()); print('| Section | View | Native bitmap | Model | Difference |\n|---|---|---|---|---|')
    for n, vn, (x0, z0, a0, keep), (x1, z1, a1, parts, js) in S:
        nm, az = VW[vn]; x, m, k, cx = spr(nm)
        def ok(u, w): i, j = int(np.floor(u / k + cx)), int(np.floor(len(x) - w / k)); return 0 <= i < x.shape[1] and 0 <= j < len(x) and m[j, i] and cls(x[j, i]) in keep
        q_ = k / .00917; s, es = cut(x, k, x0 * q_, z0 * q_, a0, ok)
        if not isinstance(keep, str): (u0, w0, u1, w1) = keep; s = math.hypot(u1 - u0, w1 - w0) * k * 100; es = [s / 200, s / 200]; x0, z0, a0 = ((u0 + u1) / 2 - cx) * k / q_, (len(x) - (w0 + w1) / 2) * k / q_, math.degrees(math.atan2(w0 - w1, u1 - u0))      # both ends read by eye from the enlarged bitmap, in its pixels: shading and neighbours of the same colour fool the colour test on neck, arms and calf
        im, sc = model(az, parts, joints=js); bg = im[2, 2]; H = im.shape[0]; M = np.abs(im - bg).sum(-1) > .02
        def okm(u, w): i, j = int(u * sc + H / 2), int((ZT - w) * sc); return 0 <= i < H and 0 <= j < H and M[j, i]
        CUTS.append((n, vn, x0 * q_, z0 * q_, a0, es, x1, z1, a1))
        t, et = cut(im, sc, x1, z1, a1, okm); print(f'| {n} | {vn} | {s:.1f} | {t:.1f} | {(t / s - 1) * 100 if s else 0:+.0f} % |' + (f'   {np.round(es, 3)} {np.round(et, 3)}' if '-v' in sys.argv or True else ''))
    out = []                                                                  # picture of every cut on the enlarged bitmap (table_cuts.png beside the sections): look at it before believing the numbers
    for vn in ('front', 'side'):
        n, az = VW[vn]; x, m, k, cx = spr(n); S = 8; g = np.where(m[..., None], np.clip(x[..., :3].astype(int) * 1.5 + 12, 0, 255), 70).astype('u1'); im = Image.fromarray(g).resize((g.shape[1] * S, g.shape[0] * S), Image.NEAREST); d = ImageDraw.Draw(im); pt = lambda u, w: ((u / k + cx) * S, (len(x) - w / k) * S)
        for c in CUTS:
            if c[1] != vn: continue
            q = np.array([math.cos(math.radians(c[4])), math.sin(math.radians(c[4]))]); d.line([pt(c[2] - q[0] * c[5][0], c[3] - q[1] * c[5][0]), pt(c[2] + q[0] * c[5][1], c[3] + q[1] * c[5][1])], fill=(255, 0, 255), width=3); a, b = pt(c[2], c[3]); d.ellipse([a - 4, b - 4, a + 4, b + 4], fill=(255, 255, 0))
        out.append(im)
    o = Image.new('RGB', (sum(i.size[0] for i in out), max(i.size[1] for i in out))); w = 0
    for i in out: o.paste(i, (w, o.size[1] - i.size[1])); w += i.size[0]
    o.save(W + '../tmp/table_cuts.png')
