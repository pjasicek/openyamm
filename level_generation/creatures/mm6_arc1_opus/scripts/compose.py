"""Step 5: compose.py: runtime maps from the projected paint, the bakes and the family of every texel. Writes work/maps/ (arc1_*.png body 2K, arc1_head_*.png 1K, ramps.json).
Settings in tune.json. Never works on an earlier result. Dye mask: red = sleeves and frills, green = trousers and choker."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P.parent / 'claude_shared'))
from gutter_fill import coverage, pad
from region_variants import luminance
OUT = P / 'work/maps'; OUT.mkdir(exist_ok=True); g = np.load(P / 'work/rig_split.npz'); PARTS = np.array([str(x) for x in g['parts']]); L = np.array([.2126, .7152, .0722]); T = json.loads((P / 'scripts/tune.json').read_text()); N = 2048; DYE = dict(Sleeve=0, Frill=0, Trousers=1, Choker=1)
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); gf = ndimage.gaussian_filter; mix = lambda x, y, t: x * (1 - t)[:, None] + np.asarray(y) * t[:, None]
def load(p, cov, mode='RGB'):
    a = np.asarray(Image.open(p).convert(mode)); k = a.shape[0]; c = cov if k == N else np.asarray(Image.fromarray(cov).resize((k, k), Image.NEAREST)); a = pad(a, c); return np.asarray(Image.fromarray(a).resize((N, N), Image.LANCZOS), 'f4') / 255
def save(a, n, cov, size): im = Image.fromarray(pad((np.clip(a, 0, 1) * 255 + .5).astype('u1'), cov)); (im if size == N else im.resize((size, size), Image.LANCZOS)).save(OUT / n)
def eyes(col, orm, detail, pn, pos):
    """Own paint on the eyeballs, centred on the modelled iris of each ball: ring, fibres, lid shadow, redder corners, a small light."""
    E = T['eye']; mats = np.array([str(x).split('.')[0] for x in g['mats']])[g['mat']]; tp = PARTS[g['part'][g['f'][:, 0]]]
    for s in 'LR':
        q, u = (g['v'][np.unique(g['f'][(tp == f'Eye.{s}') & (mats == k)])] for k in ('dark', 'iris')); cx, cz = (q[:, 0].min() + q[:, 0].max()) / 2, (q[:, 2].min() + q[:, 2].max()) / 2; R = np.ptp(u[:, 0]) / 2 * E['size']; m = pn == f'Eye.{s}'; X = pos[m]; dx, dz = X[:, 0] - cx, X[:, 2] - cz - E['dz']; r = np.hypot(dx, dz); a = np.arctan2(dz, dx); print('iris', s, round(cx, 4), round(cz, 4), 'radius mm', round(R * 1000, 2))
        c = np.tile(E['white'], (m.sum(), 1)); c = mix(c, [.62, .40, .34], ss(.0075, .0135, np.abs(dx)) * .7); fib = .5 + .5 * np.sin(a * 23 + 3 * np.sin(a * 5)); ir = np.outer(.82 + .32 * fib, E['rgb']) * (1 + .55 * ss(-.1 * R, -R, dz))[:, None]; ir = mix(ir, np.array(E['inner']) * (.85 + .3 * fib)[:, None], 1 - ss(.45 * R, .72 * R, r)); ir = mix(ir, [.05, .055, .045], ss(.76 * R, .98 * R, r)); c = mix(c, ir, 1 - ss(.94 * R, 1.08 * R, r)); c = mix(c, [.012, .010, .010], 1 - ss(.34 * R, .44 * R, r))
        c = c * (1 - E['lid'] * ss(.35 * R, 1.25 * R, dz))[:, None]; hl = np.hypot(dx + .34 * R, dz - .36 * R); c = mix(c, [.92, .92, .9], 1 - ss(.13 * R, .27 * R, hl)); col[m] = c; orm[m] = [.5, .25, 0]; detail[m] = 0
def lashes(col, pn, fam, pos, cov):
    """Make-up at the lid edge: a dark line on the upper lid that leaves the outer corner, a soft one below, brown shadow over it (tune.json 'lash')."""
    E = T['lash']
    tri = g['v'][g['f'][g['fam'].astype(str) == 'Face']]
    for s in (1, -1):
        e = pos[(fam == 'Eye') & cov & (pos[..., 0] * s > 0)]; e = e[::max(1, len(e) // 8000)]; t = tri[(np.abs(tri[..., 0].mean(1) * s - .03) < .035) & (np.abs(tri[..., 2].mean(1) - e[:, 2].mean()) < .035)]; seen = np.ones(len(e), bool)      # only the part of the ball that shows between the lids
        for A, B, D in t:
            q = np.stack([B - A, D - A])[:, [0, 2]]; det = np.linalg.det(q)
            if abs(det) < 1e-12: continue
            w = (e[:, [0, 2]] - A[[0, 2]]) @ np.linalg.inv(q); y = A[1] + w[:, 0] * (B - A)[1] + w[:, 1] * (D - A)[1]; seen &= ~((w[:, 0] >= 0) & (w[:, 1] >= 0) & (w.sum(1) <= 1) & (y < e[:, 1] - 1e-5))
        e = e[seen]; print('opening mm', np.round(np.ptp(e, 0) * 1000, 1), len(e)); k = np.nonzero((fam == 'Face') & (pos[..., 0] * s > 0) & (np.abs(pos[..., 2] - e[:, 2].mean()) < .03) & (pos[..., 1] < -.06)); X = pos[k]; d, _ = cKDTree(e).query(X); x = X[:, 0] * s; lo, hi = np.percentile(e[:, 0] * s, [2, 98]); f = (x - lo) / (hi - lo); mid = np.median(e[:, 2]); up = ss(-.0025, .0015, X[:, 2] - mid - .002 * f); out = ss(.3, 1, f); edge = d.min()
        a = up * (1 - ss(E['upper'] * (.45 + .75 * out), E['upper'] * (1.1 + .9 * out), d)) * E['dark'] + (1 - up) * (1 - ss(E['lower'] * .4, E['lower'] * 1.6, d)) * E['dark_low'] * (.45 + .55 * out); sh = (up + .45 * (1 - up)) * (1 - ss(E['shadow'] * .10, E['shadow'], d * (1 + .5 * (1 - up)))) * E['shade'] * (.30 + .70 * out); print('lid edge', s, 'nearest mm', round(edge * 1000, 2), 'dark texels', int((a > .4).sum()))
        c = col[k] * (1 - np.outer(sh, [.75, .95, 1.])); col[k] = mix(c, [.035, .022, .018], np.clip(a, 0, 1))
def brows(col, fam, pos):
    """The master's brows are darker than the paint: what is darker than its surroundings in the band over the eyes gets darker still."""
    lum = col @ L; m = fam == 'Face'; w = gf(m.astype('f4'), 14); loc = gf(np.where(m, lum, 0).astype('f4'), 14) / np.maximum(w, 1e-3); z = pos[..., 2]; band = ss(1.605, 1.609, z) * (1 - ss(1.628, 1.634, z)) * (1 - ss(.050, .058, np.abs(pos[..., 0]))) * m * (pos[..., 1] < -.07); q = np.clip(lum / np.maximum(loc, 1e-3), .3, 1); col *= (1 - band[..., None]) + band[..., None] * (q ** T['brow'])[..., None]; print('brow texels', int((band * (q < .8) > .5).sum()))
def soften(col, fam, pos, cov, inner):
    """lead, after STOP B: she looked angry. The brow hairs are lifted off the skin (what they darken, per channel), the skin under them is healed, and the same hairs are laid along a flatter, thinner line; frown shadow,
    outer eye corners and the wedge at the inner lid go back to the skin's tone; lips fuller and rosier, their corners lighter; warm cheeks. Heights in mm over 1.6 m, tune.json 'soften'."""
    E = T['soften']; m = (fam == 'Face') & cov & ~inner & (pos[..., 1] < -.05); X = pos[m].astype(float); x, z = np.abs(X[:, 0]) * 1000, X[:, 2] * 1000 - 1600; side = X[:, 0] > 0; c = np.clip(col[m], .004, None); fr = X[:, [0, 2]]; mm = 1000
    old = np.where(side, np.interp(x, *np.array(E['from_l']).T), np.interp(x, *np.array(E['from_r']).T)); new = np.interp(x, *np.array(E['to']).T); inx = ss(5, 8, x) * (1 - ss(53, 56, x)); near = (np.abs(z - old) < 6.5) & (x > 7) & (x < 55)
    # skin without brows: colour of the skin above and round them, evenly spread, with the pores of the forehead
    ok = ~near & (z > 3) & (z < 45) & (x < 58); W = lambda v, w, s: smooth3(X, v * w, s) / np.maximum(smooth3(X, w.astype(float), s), 1e-3); heal = np.stack([W(c[:, k], ok, .006) for k in range(3)], -1); low = np.stack([smooth3(X, c[:, k], .0022) for k in range(3)], -1); por = np.clip((c @ L) / (low @ L), .85, 1.12); t = cKDTree(fr); por = por[t.query(fr + [0, .016])[1]]; heal = heal * por[:, None]
    ratio = np.clip(c / heal, 0, 1); ratio = ratio ** E['ink']; edge = 1 - ss(4.6, 6.2, np.abs(z - old)); ratio = 1 - (1 - ratio) * (edge * inx)[:, None]
    zs = old + (z - new) * E['thin']; hit = (np.abs(zs - old) < 6.4) & (x > 5) & (x < 57); src = np.c_[X[:, 0], (zs + 1600) / 1000]; d, j = t.query(src, k=4); w = 1 / (d + 1e-5); r2 = np.where(hit[:, None], (ratio[j] * w[..., None]).sum(1) / w.sum(1)[:, None], 1)
    skin = np.where(z > old, 1 - ss(5.2, 6.6, z - old), 1 - ss(2.8, 7.5, old - z)) * inx; c = c * (1 - skin[:, None]) + heal * skin[:, None]
    # broad tone: frown, inner wedge, outer corners, old shadow of the fringe
    lum = np.clip(c @ L, .01, 1); lo = smooth3(X, lum, .003); ref = np.percentile(lo[(z > 10) & (z < 40) & (x < 45)], 70); g2 = lambda cx, cz, rx, rz: np.exp(-.5 * (((x - cx) / rx) ** 2 + ((z - cz) / rz) ** 2))
    k = np.maximum.reduce([E['frown'] * g2(0, 10, 9, 13), E['wedge'] * g2(11, 4, 4.5, 5), E['corner'] * g2(50, 2, 7, 7), E['fore'] * ss(18, 22, z) * (1 - ss(46, 54, x))]); f = np.clip(ref / lo, 1, 2.2) ** k; hue = np.median(c[(z > 12) & (z < 35) & (x < 40)], 0); hue = hue / (hue @ L); y = (c @ L) * f; w = np.clip((f - 1) * 2.2, 0, .7)[:, None]; c = c * f[:, None] * (1 - w) + y[:, None] * hue * w
    tick = np.clip(2 * g2(13.5, 5, 3.5, 3.5), 0, 1); c = c * (np.clip(.62 * ref / np.maximum(c @ L, .01), 1, 3) ** tick)[:, None]; c = c * r2      # the hairs, in their new place
    # mouth: the paint grows from the line between the lips, z and reach from tune.json
    ml, mr = E['mouth'], E['reach']; fall = (1 - ss(mr, mr + 5, x)) * (1 - ss(10, 16, np.abs(z - ml))); zs = ml + (z - ml) * (1 - fall * (1 - 1 / E['full'])); src = np.c_[X[:, 0], (zs + 1600) / 1000]; d, j = t.query(src, k=4); w = 1 / (d + 1e-5); lipc = (c[j] * w[..., None]).sum(1) / w.sum(1)[:, None]; c = np.where((fall > .001)[:, None], lipc, c)
    red = c[:, 0] / np.maximum(c[:, 1], .01); base = np.median(red[(np.abs(z - ml) < 25) & (x > 30) & (x < 40)]); lip = ss(base * 1.12, base * 1.45, smooth3(X, red, .0008)) * fall; c = c * (1 + lip[:, None] * (np.array(E['rose']) - 1)); lo = smooth3(X, c @ L, .0012); cor = g2(mr, ml - 2, 4.5, 4) * E['lipcorner']; f = np.clip(np.median(lo[(np.abs(z - ml) < 10) & (x > 30) & (x < 36)]) / lo, 1, 2.2) ** cor; c = c * f[:, None]
    bl = g2(38, -32, 12, 10) * E['blush']; c = c * (1 + bl[:, None] * np.array([.05, -.05, -.06])); col[m] = c; print('soften: brow texels', int(((1 - r2.mean(1)) > .4).sum()), 'lip texels', int((lip > .5).sum()), 'reference', ref.round(3))
def undyed(col, fam, mask, cov):
    """Blue that the dye mask does not reach stays blue in the red and green tiers (a bluish line at the armhole, blue specks on the binding): such texels take the leather's colour at their own brightness.
    Under the mask only the linear luminance counts (all three tiers are ramps): grey of the same luminance there, so no filter or far LOD can carry blue over a border."""
    dye = pad((mask * 255).astype('u1'), cov)[::2, ::2].max(-1).repeat(2, 0).repeat(2, 1) > 127; blue = col[..., 2] > col[..., 0]; k = blue & ((fam == 'Trim') | np.isin(fam, ('Sleeve', 'Frill')) & ~dye)
    t = np.median(col[(fam == 'Trim') & ~blue & cov], 0); lum = np.minimum(col[k] @ L, 1.3 * (t @ L)); col[k] = lum[:, None] * t / (t @ L); y = np.clip(np.where(col[dye] <= .04045, col[dye] / 12.92, ((np.clip(col[dye], 0, 1) + .055) / 1.055) ** 2.4), 0, 1) @ L
    col[dye] = np.where(y <= .0031308, y * 12.92, 1.055 * y ** (1 / 2.4) - .055)[:, None]; print('undyed blue texels', int((k & cov).sum()))
def chest_skin(ao, inner, fam, pos):
    """The trim lies flush on the chest, so the bake gives the skin under its edge no light and it counts as a lining: a brown notch where it shows."""
    m = (fam == 'Skin') & (np.abs(pos[..., 0]) < .16) & (pos[..., 2] > 1.22) & (pos[..., 2] < 1.47); ao[m] = np.maximum(ao[m], .7); inner[m] = False
def chest_grain(col, fam, pos):
    """the paint's own pores and freckles on neck and chest, made stronger (the picture came out smoother there than the face)"""
    m = (fam == 'Skin') & (np.abs(pos[..., 0]) < .16) & (pos[..., 2] > 1.22) & (pos[..., 2] < 1.47); lum = np.clip(col @ L, .02, None); w = gf(m.astype('f4'), 2.5); q = np.clip(lum / np.maximum(gf(np.where(m, lum, 0).astype('f4'), 2.5) / np.maximum(w, 1e-3), .02), .75, 1.33); col[m] = col[m] * (q[m] ** T['chest_grain'])[:, None]
def grip_dark(col, pn, fam, pos):
    """The palm of the bow hand is darker where it closes round the grip (rest pose of the texel -> its distance to the bow in Standing)."""
    c = np.load(P / 'work/clips.npz'); b = np.load(P / 'work/bow.npz')['v']; NM = [str(x) for x in g['names']]; R, p = c['Standing|R'][0], c['Standing|p'][0]; i = np.nonzero((g['part'] == list(PARTS).index('Arm.L')))[0]; A = R @ g['R'].transpose(0, 2, 1); t = p - np.einsum('jab,jb->ja', A, g['pos']); w = g['w'][i]; v = np.einsum('vj,jab,vb->va', w, A, g['v'][i]) + w @ t; k = NM.index('Bow'); q = b @ R[k].T + p[k]
    d = cKDTree(q).query(v)[0]; m = (pn == 'Arm.L') & (fam == 'Skin'); dd, j = cKDTree(g['v'][i]).query(pos[m], k=4); u = 1 / (dd + 1e-4); dist = (d[j] * u).sum(1) / u.sum(1); s = 1 - ss(.006, .016, dist); s *= pos[m][:, 2] < 1.02; print('bow within mm of the hand', (d.min() * 1000).round(1), 'dark texels', int((s > .5).sum())); col[m] = col[m] * (1 - np.outer(s, np.array([.34, .42, .46]) * T['grip']))
def smooth3(X, val, sigma):
    """val averaged on the surface over about sigma metres (voxel means, so it crosses the borders of the atlas)"""
    key, i = np.unique(np.floor(X / (sigma * .4)).astype(int), axis=0, return_inverse=True); i = i.ravel(); n = np.bincount(i); c = np.stack([np.bincount(i, X[:, k]) for k in range(3)], -1) / n[:, None]; m = np.bincount(i, val) / n; d, j = cKDTree(c).query(c, k=min(60, len(c))); w = np.exp(-.5 * (d / sigma) ** 2) * np.minimum(n[j], 30); m = (m[j] * w).sum(1) / w.sum(1); d, j = cKDTree(c).query(X, k=6); w = np.exp(-.5 * (d / (sigma * .4)) ** 2) + 1e-9; return (m[j] * w).sum(1) / w.sum(1)
def open_face(col, fam, pos, cov, inner):
    """lead, STOP B: the painted contours read as a mask at play distance. Broad shade under the cheekbones, at the sides and round the eyes goes back to a part of itself; lash line, brows and pores stay."""
    E = T['open']; m = (fam == 'Face') & cov & ~inner & (pos[..., 1] < -.02); X = pos[m].astype(float); lum = np.clip(col[m] @ L, .01, 1); fine = smooth3(X, lum, .0022); spot = np.maximum(ss(1.6225, 1.626, X[:, 2]), (1 - ss(.008, .0105, np.abs(X[:, 0]))) * ss(1.606, 1.610, X[:, 2])) * E['spots']; c = col[m] * np.clip(fine / lum, 1, 1.6)[:, None] ** spot[:, None]; col[m] = c; lum = np.clip(c @ L, .01, 1); ref = np.median(lum[(np.abs(np.abs(X[:, 0]) - .030) < .008) & (np.abs(X[:, 2] - 1.572) < .008)]); x, z = np.abs(X[:, 0]), X[:, 2]; low = smooth3(X, np.maximum(lum, E['floor'] * ref), .006)
    lips = 1 - ss(.024, .032, x) * 1; cheek = ss(.026, .036, x) * (1 - ss(1.592, 1.600, z)); jaw = (1 - ss(1.512, 1.520, z)) * .6; r = np.hypot((x - .031) / .030, (z - 1.6015) / .0175); eye = 1 - ss(.75, 1.25, r); top = ss(1.612, 1.622, z)
    k = np.maximum.reduce([E['cheek'] * cheek, E['cheek'] * jaw, E['eye'] * eye, E['cheek'] * top * ss(.03, .05, x)]); f = np.clip(ref / low, 1, 3) ** k; f = smooth3(X, f, .005); c = col[m] * f[:, None]; print('open face: reference', ref.round(3), 'lifted by up to', f.max().round(2), 'mean', f.mean().round(3)); y = c @ L; w = ss(1.05, 1.5, f)[:, None]; c = c * (1 - w) + (y[:, None] + (c - y[:, None]) * np.array([1.04, 1., 1.])) * w; col[m] = c
def hair_light(col, fam, nor, h):
    """the locks are lighter where they look up, with the strands standing out"""
    E = T['hairlight']; m = fam == 'Hair'; n = nor[m] / np.maximum(np.linalg.norm(nor[m], axis=1), 1e-6)[:, None]; up = ss(.0, .75, n[:, 2]); f = 1 + up * E['up'] + np.clip(h[m], -.2, .4) * E['strand'] * (.4 + up); c = col[m] * f[:, None]; col[m] = c * (1 + up[:, None] * np.array(E['warm']))
def face_grade(col, fam, pos, cov, inner):
    """Paint of the new head (head_paint.py): dark auburn brows, softer smoke round the eyes, rosy lips, a little colour on the cheeks (tune.json 'make')."""
    E = T['make']; m = (fam == 'Face') & cov & ~inner & (pos[..., 1] < -.05); X = pos[m].astype(float); x, z = np.abs(X[:, 0]) * 1000, X[:, 2] * 1000 - 1600; c = col[m].astype(float); lum = np.clip(c @ L, .01, 1); skin = np.median(c[(x > 24) & (x < 44) & (z < -18) & (z > -34)], 0); sl = skin @ L
    # young skin: one even tone with a light blush; of the source only pores and freckles stay, not its shadows (folds beside nose and mouth, cheekbones, jowls, under the eyes)
    red = c[:, 0] / np.maximum(c[:, 1], .02); g2_ = lambda cx, cz, rx, rz: np.exp(-.5 * (((x - cx) / rx) ** 2 + ((z - cz) / rz) ** 2)); near = (x < 27) & (np.abs(z + 66.5) < 14); wl_ = smooth3(X, ss(1.58, 1.78, red) * near, .0011) * near; wn = np.clip(1.3 * smooth3(X, ((lum < .72 * sl) & (x < 14) & (z > -50) & (z < -34)).astype(float), .0008), 0, 1); wn = np.maximum(wn, 0)
    lo = np.stack([smooth3(X, c[:, k_], .0017) for k_ in range(3)], -1); por = np.clip((c @ L) / np.maximum(lo @ L, .02), .80, 1.20); por = 1 + (por - 1) * (1 - .85 * (1 - ss(.85, 1.15, np.hypot((x - 31) / 21, (z + 3) / 17)))); old = np.stack([smooth3(X, c[:, k_], .005) for k_ in range(3)], -1); old = old / np.maximum(old @ L, .02)[:, None] * np.clip(old @ L, .75 * sl, 1.1 * sl)[:, None]; bl = E['blush'] * (g2_(38, -30, 13, 11) + .45 * g2_(0, -38, 9, 8) + .25 * g2_(0, -98, 11, 9)); base = skin * (1 + bl[:, None] * np.array([.035, -.075, -.060])) * (E['light'] - .07 * ss(44, 60, x) - .05 * ss(-96, -112, z))[:, None]
    keep = E['keep'] + .30 * g2_(13, -40, 5, 9) + .15 * g2_(0, -30, 12, 22); y_n = base * (1 - keep[:, None]) + old * keep[:, None]; y_n = y_n * (1 + E['pores'] * (por - 1))[:, None]; wk = np.maximum(wl_, wn)[:, None]; c = y_n * (1 - wk) + c * wk
    # brows: own hairs along one line for both sides; [x, middle, half height] in mm over 1.6 m
    B = np.array(E['line']); mid, hh_ = np.interp(x, B[:, 0], B[:, 1]), np.interp(x, B[:, 0], B[:, 2]); dark = np.zeros(len(x)); rng = np.random.default_rng(4); nr = np.nonzero((x > 4) & (x < 58) & (z > 2) & (z < 24))[0]; xn, zn, sg = x[nr], z[nr], X[nr, 0] > 0; ink = np.zeros(len(nr))
    for n_ in range(E['hairs']):      # single short hairs from the lower line up and outwards, both sides their own
        x0 = B[0, 0] + (B[-1, 0] - B[0, 0]) * rng.random() ** 1.05; m0, h0, an = (np.interp(x0, B[:, 0], B[:, q_]) for q_ in (1, 2, 3)); z0 = m0 + h0 * rng.uniform(-1, .55); an = np.radians(an + rng.uniform(-10, 10)); ln = rng.uniform(3.6, 6.2) * min(1, .35 + h0 / 2.4); ax_, az_ = np.cos(an), np.sin(an); dx, dz = xn - x0, zn - z0; al = dx * ax_ + dz * az_; ac = -dx * az_ + dz * ax_ + .035 * al ** 2; w_ = E['width'] * (1 - np.clip(al / ln, 0, 1) ** 1.6); k = (al > -.2) & (al < ln) & (sg == (n_ % 2 == 0)); ink = np.where(k, 1 - (1 - ink) * (1 - .62 * (1 - ss(w_ * .6, w_ + .22, np.abs(ac)))), ink)
    body_ = (1 - ss(.45, 1.35, np.abs(z - mid) / np.maximum(hh_, .3))) * ss(B[0, 0] - 1, B[0, 0] + 8, x) * (1 - ss(B[-1, 0] - 9, B[-1, 0], x)); dark = body_ * E['ground']; dark[nr] = 1 - (1 - dark[nr]) * (1 - ink); dark *= E['ink']; y_ = np.clip((c @ L)[:, None] / sl, .6, 1.1); c = mix(c, np.array(E['brow']) * y_, np.clip(dark, 0, 1))
    red = c[:, 0] / np.maximum(c[:, 1], .02); lip = ss(1.58, 1.85, red) * (x < 27) * (np.abs(z + 66.5) < 13); c = c * (1 + lip[:, None] * (np.array(E['lip']) - 1)); ml = -64.8 - .3 * np.exp(-(x / 4.) ** 2) + 1.1 * ss(12, 21, x); slit = (1 - ss(.30, .85, np.abs(z - ml))) * (1 - ss(18.5, 21.5, x)); mouth = (x < 21) & (np.abs(z - ml) < 2.4) & (X[:, 1] > np.interp(x, [0, 8, 14, 21], E['lipdepth'])); slit = np.maximum(slit * .8, mouth); c = mix(c, np.array([.40, .150, .140]) + ss(13, 19, x)[:, None] * np.array([.22, .13, .11]), np.clip(slit, 0, 1))      # the corners of the mouth never go black
    col[m] = c.clip(0, 1); print('face grade: skin', skin.round(3), 'brow texels', int((dark > .5).sum()), 'lip texels', int((lip > .5).sum()))
RAW = [[], []]
HEAD = 'head' in sys.argv      # only the head's maps, for a quick look: body maps and ramps stay as they are
for which, stem, size in (('Body', 'arc1', 2048), ('Head', 'arc1_head', 1024))[HEAD:]:
    q = np.load(P / f'work/geo_{which}.npz'); z = np.load(P / f'work/repaint/paint_{which}.npz'); col = z['col'].astype('f4'); h = z['h']; own = z['own']; cov = coverage(q['uv'] * [1, -1] + [0, 1], N, N); i = tuple(ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True)); part, pos, inner = z['part'][i], z['pos'][i], z['inner'][i] > 0; pn = PARTS[part]; fam = z['fams'].astype(str)[z['fam'][i]]
    alpha = z['alpha'][i] if 'alpha' in z.files and (fam == 'Strand').any() else None; ao = gf(load(P / f'work/{which}_ao.png', cov, 'L'), 1.5); ao[fam == 'Strand'] = 1; a = load(P / f'work/{which}_normal.png', cov) * 2 - 1; bad = (1 - ss(.35, .6, a[..., 2]))[..., None]; bad = np.maximum(bad, gf(z['flat'][i], 3)[..., None].clip(0, 1)) if 'flat' in z.files else bad; a = a * (1 - bad) + np.array([0, 0, 1]) * bad      # where the bake met its own back side the surface keeps its shape
    a[fam == 'Strand'] = [0, 0, 1]
    if which == 'Head': a[fam == 'Hair'] = [0, 0, 1]; k_ = (fam == 'Hair') & inner; ao[k_] = np.maximum(ao[k_], .5); ax_, z_ = np.abs(pos[..., 0]), pos[..., 2]; k_ = (fam == 'Face') & (np.hypot((ax_ - .0285) / .023, (z_ - 1.600) / .017) < 1); ao[k_] = np.maximum(ao[k_], .85)
    if which == 'Head': ke = np.maximum.reduce([(ax_ < .025) * (np.abs(z_ - 1.5335) < .011) * 1., (ax_ < .017) * (np.abs(z_ - 1.562) < .011) * 1.]); a[..., :2] *= np.where(fam == 'Face', gf(np.where(ke > 0, 1, T['make']['folds']).astype('f4'), 6), 1)[..., None]; a[..., 2] = np.sqrt(np.clip(1 - (a[..., :2] ** 2).sum(-1), .05, 1)); k_ = (fam == 'Face') & (pos[..., 1] < -.05) & (z_ > 1.505); ao[k_] = 1 - .6 * (1 - ao[k_]); k_ = (fam == 'Face') & (np.hypot((ax_ - .020) / .007, (z_ - 1.5345) / .006) < 1); ao[k_] = np.maximum(ao[k_], .85); k_ = (fam == 'Face') & (np.hypot((ax_ - .031) / .022, (z_ - 1.594) / .015) < 1); a[k_, :2] *= .3; a[..., 2] = np.sqrt(np.clip(1 - (a[..., :2] ** 2).sum(-1), .05, 1))      # folds of the source stay out of the relief too
    if which == 'Body': chest_skin(ao, inner, fam, pos)
    def curve(s): nx, ny = gf(a[..., 0], s), gf(a[..., 1], s); return (np.gradient(nx, axis=1) - np.gradient(ny, axis=0)) * s      # ridge +, valley -
    cav = sum(np.clip(curve(s) / T['cavity_scale'], -1, 1) for s in (1.5, 4, 10)) / 3; orm = np.zeros((N, N, 3), 'f4'); mask = np.zeros((N, N, 4), 'f4'); detail = np.zeros((N, N), 'f4')
    for n in np.unique(fam):
        t = {**T['default'], **T['fam'].get(n, {})}; m = fam == n; c = col[m]; lum = c @ L; mid = np.median(lum); s = np.clip(mid + t['contrast'] * (lum - mid), .004, 1); c = c * (s / np.maximum(lum, 1e-4))[:, None]; lum = c @ L; c = lum[:, None] + t['sat'] * (c - lum[:, None]); c = c * np.array(t['gain']); c = c * (t['luma'] / max(np.median(c @ L), .02)) if 'luma' in t else c
        shade = (1 - t['ao'] * (1 - ao[m])) * (1 + t['cavity'] * cav[m]); shade = np.where(inner[m], (1 - .15 * (1 - ao[m])) * t['lining'], shade); tint = np.array(t.get('valley', [1, 1, 1])) ** np.clip(1 - shade, 0, 1)[:, None]; col[m] = c * shade[:, None] * tint      # skin valleys turn redder, not greyer
        orm[m] = np.c_[np.full(m.sum(), t['spec']), np.clip(t['rough'] - .35 * h[m] - .10 * cav[m], .25, 1), np.zeros(m.sum())]; detail[m] = t['relief']
        if n in DYE: mask[m, DYE[n]] = 1
    m = fam == 'String'; col[m] = T['string']; orm[m] = [.1, .8, 0]; detail[m] = 0
    if which == 'Head': face_grade(col, fam, pos, cov, inner); eyes(col, orm, detail, pn, pos); lashes(col, pn, fam, pos, cov)
    else: grip_dark(col, pn, fam, pos); chest_grain(col, fam, pos); undyed(col, fam, mask, cov)
    hh = gf(h, .7); hp = np.stack([-ndimage.sobel(hh, 1), ndimage.sobel(hh, 0)], -1) / 8; a[..., :2] += hp * detail[..., None]; a /= np.linalg.norm(a, axis=2)[..., None]; save(a * .5 + .5, f'{stem}_normal.png', cov, 2048 if which == 'Body' else 1024); save(col if alpha is None else np.dstack([col, alpha]), f'{stem}_basecolor.png', cov, size); save(orm, f'{stem}_orm.png', cov, 1024)
    np.savez_compressed(OUT / f'{stem}_part.npz', fam=z['fam'][i].astype('i1'), fams=z['fams'], part=part.astype('i2'), pos=pos, cov=cov, inner=inner)
    if which == 'Body': Image.fromarray(pad((mask * 255).astype('u1'), cov)[::2, ::2], 'RGBA').save(OUT / f'{stem}_region_mask.png'); RAW = [luminance(np.clip(col, 0, 1)[(mask[..., k] > .5) & cov & ~inner]) for k in (0, 1)]
    for n in np.unique(fam): m = (fam == n) & cov; c = np.clip(col[m], 0, 1); mx = c.max(1); print(f'{which} {n:10s} luma {(c @ L).mean():.3f} sd {255 * (c @ L).std():.1f} sat {np.mean((mx - c.min(1)) / np.maximum(mx, .01)):.3f} rough {orm[m][:, 1].mean():.2f}')
if HEAD: sys.exit()
ramps = {}
for v in 'abc':                                            # the native cloth colours of 475, 476, 477 (native_tiers.py) with the paint's own light and dark
    ramps['arc1_' + v] = []
    for k, reg in enumerate(('sleeve', 'trousers')):
        D = T['dye'][reg]; lo, hi = np.percentile(RAW[k], [.5, 99.5]); x = np.linspace(lo, hi, 16) / np.median(RAW[k]); c = (np.array(D[v]) / 255.); c = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); q = np.clip(x ** D['gamma'], D['low'], D['high'])[:, None]; c = c * q; y = (c @ L)[:, None]; w = np.clip(q - 1, 0, 1) * D['pale']; c = c * (1 - w) + (y * 1.15 + .04) * w; ramps['arc1_' + v].append(dict(range=[round(float(lo), 6), round(float(hi), 6)], colors=np.round(np.clip(c, 0, 1), 6).tolist())); print(v, reg, 'range', round(float(lo), 4), round(float(hi), 4))
json.dump(dict(variants=list(ramps), materials=[dict(base='Archer', prefix='Archer', mask='arc1_region_mask.png', ramps=ramps)]), open(OUT / 'ramps.json', 'w'))
