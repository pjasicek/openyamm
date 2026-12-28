"""Pose any skinned npz (v neutral mm, f, j, w) with the clip code and lay it beside the sprite. posed.py <npz> <out.png>"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from quick import draw, normals
from PIL import Image, ImageDraw
import fit
from fit import rest, J, dur
A = np.array; P = Path(__file__).resolve().parents[2]; REST = A(list(rest.values())) * 1000; _c = {}
def clip(role, cloth=True):
    if role not in _c:
        if role == 'Dead': p, r = clip('Death'); _c[role] = (p[-1:], r[-1:])
        else:
            p, r = fit.frames(role, np.linspace(0, dur[role], round(dur[role] * 60) + 1), dur[role])
            if role == 'Death': fit.ground(p, r)
            f = P / 'work/c/cloth.npz'
            if f.exists() and cloth:
                z = np.load(f)
                for sh in 'BF' if f'{role}|B|p' in z else '':
                    k = [i for i, n in enumerate(J) if n.startswith('Skirt_' + sh)]; q, T = z[f'{role}|{sh}|p'] / 1000, z[f'{role}|{sh}|r']
                    if len(q) == len(p): p[:, k] = np.einsum('nab,nkb->nka', r[:, 0], q - REST[0] / 1000) + p[:, None, 0]; r[:, k] = r[:, None, 0] @ T
            _c[role] = p, r
    return _c[role]
def pose(d, role, i): p, r = clip(role); return fit.skinned(d['vb'] / 1000, d['j'], d['w'], p[i], r[i]) * 1000
def club(role, i):
    c = np.load(P / 'work/c/Club.npz'); p, r = clip(role); k = J.index('Club'); return c['v'] * 1000 @ r[i][k].T + p[i][k] * 1000, c['f']
def sprite(name, h):
    im = Image.open(P.parent / f'mm8_m440/native_variants/{name}_441.png').convert('RGBA'); im = im.crop(im.getbbox()); return im.resize((round(im.width * h / im.height), h), Image.NEAREST)
if __name__ == '__main__':
    d = dict(np.load(sys.argv[1])); v = pose(d, 'Standing', 0); cv, cf = club('Standing', 0); f = d['f']; f = np.vstack([f[:, :3], f[:, [2, 3, 0]]]) if f.shape[1] == 4 else f
    H = float(sys.argv[3]) if len(sys.argv) > 3 else 1465.; hpx = 620; W = 520; print('height', v[:, 1].max())
    av = np.vstack([v, cv]); af = np.vstack([f, cf + len(v)]); frgb = None
    if 'mat' in d: from tint import colours; frgb = np.vstack([colours(d['mat'], .45), np.tile([.5, .46, .42], (len(cf), 1))])
    n_ = fit.turned(d['n'], d['j'], d['w'], clip('Standing')[1][0]) if 'n' in d else normals(v, f)[0]; nr = np.vstack([n_, normals(cv, cf)[0]])
    sheet = Image.new('RGB', (W * 5, (hpx + 30) * 3), (30, 36, 45))
    for k in range(5):
        sp = sprite(f'm440sa{k}', hpx); a = np.radians(k * 45); hx = A([np.cos(a), 0, np.sin(a)]); bg = Image.new('RGB', (W, hpx + 26), (171, 184, 197)); bg.paste(sp, ((W - sp.width) // 2, 10), sp); sheet.paste(bg, (W * k, 0))
        q = av @ hx; c = hx * (q.max() + q.min()) / 2; c[1] = (hpx + 26) / 2 * H / hpx - 16 * H / hpx; im = draw(av, af, k * 45, c, W * H / hpx, (W, hpx + 26), frgb=frgb, nrm=nr); sheet.paste(im, (W * k, hpx + 30))
        # overlay: sprite outline in red over the model; both are aligned at the feet
        al = np.zeros((hpx + 26, W), bool); al[10:10 + hpx, (W - sp.width) // 2:(W - sp.width) // 2 + sp.width] = np.asarray(sp)[:, :, 3] > 128; e = al & ~(np.roll(al, 2, 0) & np.roll(al, -2, 0) & np.roll(al, 2, 1) & np.roll(al, -2, 1))
        b = np.asarray(im).copy(); foot = np.where(al[-60:-16].any(0))[0]; mb = v[v[:, 1] < 60] @ hx; mf = ((mb.max() + mb.min()) / 2 - (q.max() + q.min()) / 2) * hpx / H + W / 2; sh = int(round(mf - (foot.min() + foot.max()) / 2)); e = np.roll(e, sh, 1); b[e] = (255, 40, 40)
        sheet.paste(Image.fromarray(b), (W * k, (hpx + 30) * 2))
    sheet.save(sys.argv[2])
