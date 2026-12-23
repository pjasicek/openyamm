"""Own paint on the head set: the open left eye (iris centred on the ball), called by compose.py."""
import json, math
import numpy as np
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def chest(col, orm, detail, pn, pos, T):
    """Chest hair (asked for on Discord, 2026-12-22): curved strands drawn in the front view, thick on the breastbone, thin to the collarbones."""
    from PIL import Image, ImageDraw
    from scipy import ndimage
    if not T.get('on', 1): return col, orm, detail
    k = 5000; x0, z1, w, h = -.115, 1.50, .23, .26; im = Image.new('L', (int(w * k), int(h * k))); d = ImageDraw.Draw(im); r = np.random.default_rng(412); n = 0
    dens = lambda x, z: np.exp(-(x / (.030 + .034 * ss(1.31, 1.42, z))) ** 2) * ss(1.255, 1.30, z) * (1 - ss(1.425, 1.492, z))
    while n < T.get('strands', 1500):
        x, z = r.uniform(-.1, .1), r.uniform(1.25, 1.5)
        if r.random() > dens(x, z): continue
        n += 1; a = -math.pi / 2 + np.clip(-x / .05, -1, 1) * .75 + r.normal(0, .38); bend = r.normal(0, 55) - np.sign(x) * 12; top = float(ss(1.40, 1.46, z)); L = r.uniform(.009, .020) * (1 - .45 * top); st = L / 9; p = [(x, z)]      # down and in to the middle, each with its own curl
        for i in range(9): a += bend * st; x += math.cos(a) * st; z += math.sin(a) * st; p.append((x, z))
        q = [((X - x0) * k, (z1 - Z) * k) for X, Z in p]; tone = int(r.uniform(150, 255) * (1 - .4 * top))
        for i in range(9): d.line(q[i:i + 2], fill=tone, width=max(2, round((1 - i / 11) * T.get('width', .0010) * k)))
    hair = ndimage.gaussian_filter(np.asarray(im, 'f4') / 255, 1.6); wide = ndimage.gaussian_filter(hair, 28); m = (pn == 'Skin') & (pos[..., 2] < 1.5) & (pos[..., 1] < -.06); u = [(z1 - pos[m][:, 2]) * k - .5, (pos[m][:, 0] - x0) * k - .5]; f = ndimage.map_coordinates(hair, u, order=1); s = ndimage.map_coordinates(wide, u, order=1)
    c = col[m] * (1 - T.get('shade', .38) * np.clip(s, 0, 1))[:, None]; t = np.clip(f * T.get('alpha', .85), 0, 1)[:, None]; col[m] = c * (1 - t) + np.array(T.get('rgb', [.17, .105, .065])) * t; o = orm[m]; o[:, 1] = o[:, 1] * (1 - t[:, 0]) + .75 * t[:, 0]; orm[m] = o; print('chest hair', n, 'strands, covered', round(float((t > .3).mean()), 3)); return col, orm, detail
def paint(col, orm, detail, pn, part, pos, q, PARTS, P):
    T = json.loads((P / 'scripts/tune.json').read_text()).get('eye', {}); m = pn == 'Eye'; E = np.load(P / 'work/eye.npy'); cx, cz = (E[0] + E[4]) / 2, E[6] + .0008; OP = E[4]
    cx += T.get('dx', 0); cz += T.get('dz', 0); dx, dz = pos[m][:, 0] - cx, pos[m][:, 2] - cz; r = np.hypot(dx, dz); a = np.arctan2(dz, dx); R = T.get('iris', .0057); mix = lambda x, y, t: x * (1 - t)[:, None] + np.asarray(y) * t[:, None]
    c = np.tile([.74, .68, .62], (m.sum(), 1)); c = mix(c, [.60, .42, .36], ss(.007, .012, np.abs(pos[m][:, 0] - OP)) * .7)                              # off-white, redder to the corners
    fib = .5 + .5 * np.sin(a * 23 + 3 * np.sin(a * 5)); ir = np.outer(.8 + .35 * fib, [.36, .20, .09]) * (1 + .5 * ss(-.2 * R, -R, dz))[:, None]; ir = mix(ir, [.08, .045, .03], ss(.78 * R, R, r)); c = mix(c, ir, 1 - ss(.94 * R, 1.06 * R, r)); c = mix(c, [.015, .012, .012], 1 - ss(.36 * R, .46 * R, r))
    c = c * (1 - .55 * ss(.15 * R, 1.25 * R, dz))[:, None]; hl = np.hypot(dx + .35 * R, dz - .38 * R); c = mix(c, [.92, .92, .9], 1 - ss(.12 * R, .24 * R, hl)); col[m] = c; orm[m] = [.6, .22, 0]; detail[m] = 0; return chest(col, orm, detail, pn, pos, json.loads((P / 'scripts/tune.json').read_text()).get('chest', {}))
