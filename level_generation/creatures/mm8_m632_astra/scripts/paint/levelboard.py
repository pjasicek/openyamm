"""Levels beside each other on their own textures, seen from outside only (cyan shows through a hole): levelboard.py <out.png> <dir of glbs> [clip:t:az ...]; every level at the largest size the game shows it, enlarged to one height; under it shares of pixels: outline differs, see-through"""
import sys, os
os.environ['LEVELS_DIR'] = sys.argv[2]; import numpy as np
from PIL import Image, ImageDraw
import levels as Lv
from levels import *
out = sys.argv[1]; fr = [x.split(':') for x in sys.argv[3:]] or [('Standing', '0', '0'), ('Standing', '0', '180'), ('Standing', '0', '90'), ('Running', '.28', '40'), ('Attack', '1.05', '0'), ('Attack', '1.2', '-60'), ('Dead', '0', '30')]; SZ = (900, 500, 200, 80); g = G('', R / 'mm8_m632.glb'); b = G('', R / 'mm8_m632_crossbow_astra.glb'); sk = g.j['skins'][0]; ib = g.acc(sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1); bones = [g.n[i]['name'] for i in sk['joints']]
pic = {}
def tex(gl, m):
    i = gl.j['textures'][gl.j['materials'][m]['pbrMetallicRoughness']['baseColorTexture']['index']]['source']
    if (id(gl), i) not in pic: import io; bv = gl.j['bufferViews'][gl.j['images'][i]['bufferView']]; o = bv.get('byteOffset', 0); pic[id(gl), i] = np.asarray(Image.open(io.BytesIO(gl.b[o:o + bv['byteLength']])).convert('RGB')).astype(float) / 255
    return pic[id(gl), i]
W_ = {}
def draw(l, clip, t, az, res, ss=2, shadow=False):
    if clip not in W_: W_[clip] = g.world(clip)
    ts, w = W_[clip]; i = int(np.argmin(abs(ts - float(t)))); z = np.stack([w[k][i] for k in bones]) @ ib; vs, fs, uv, tx, o = [], [], [], [], 0
    for gl, me in ((g, 4 + l if shadow else l), *(() if shadow else ((b, l),))):
        for p in gl.j['meshes'][me]['primitives']:
            a = p['attributes']; v = gl.acc(a['POSITION']).astype(float); h = np.c_[v, np.ones(len(v))]; v = np.einsum('vk,vkab,vb->va', gl.acc(a['WEIGHTS_0']).astype(float), z[gl.acc(a['JOINTS_0']).astype(int)][:, :, :3], h) if gl is g else h @ w['Crossbow'][i][:3].T
            f = gl.acc(p['indices']).reshape(-1, 3).astype(int); vs.append(np.c_[v[:, 0], -v[:, 2], v[:, 1]]); fs.append(f + o); uv.append(gl.acc(a['TEXCOORD_0'])); tx += [tex(gl, p['material'])] * len(f); o += len(v)
    v, f, uv = np.vstack(vs), np.vstack(fs), np.vstack(uv); r = np.radians(float(az)); d = np.array([np.sin(r) * np.cos(.1), -np.cos(r) * np.cos(.1), np.sin(.1)]); k = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]) @ d > 0; f = f[k]; ids = np.flatnonzero(k); ce = CE.setdefault((clip, t), (v.min(0) + v.max(0)) / 2)
    im, idx, bc, _ = view(v, f, (1, 1, 1), az=float(az), el=5.7, at=ce, size=1.75, res=res, ss=ss, buffers=True, bg=(0, 1, 1)); q = idx >= 0; c = np.zeros((*idx.shape, 3)); c[:] = (0, 1, 1); u = (uv[f[idx[q]]] * bc[q][:, :, None]).sum(1); fi = ids[idx[q]]; col = np.zeros((q.sum(), 3)); names = {}
    for n, x in enumerate(tx): names.setdefault(id(x), [x, []])[1].append(n)
    for x, n in names.values(): m = np.isin(fi, n); N = len(x); col[m] = x[np.clip((u[m, 1] * N).astype(int), 0, N - 1), np.clip((u[m, 0] * N).astype(int), 0, N - 1)]
    sh = im.repeat(ss, 0).repeat(ss, 1); c[q] = np.clip(col * 1.5, 0, 1) ** .85 * np.clip(sh[q], 0, 1); return c.reshape(res, ss, res, ss, 3).mean((1, 3)), q
CE = {}; rows = []
if __name__ == '__main__':
    for clip, t, az in fr:
        row = []; q0 = None
        for l in range(4):
            im, q = draw(l, clip, t, az, SZ[l]); full = draw(l, clip, t, az, 500, 1)[1]; q0 = full if q0 is None else q0; s = draw(l, clip, t, az, 500, 1, True)[1]
            I = Image.fromarray((np.clip(im, 0, 1) * 255).astype('u1')).resize((460, 460), Image.LANCZOS if l < 2 else Image.BICUBIC); ImageDraw.Draw(I).text((4, 4), f'LOD{l} {clip} {t} from {az}: outline {100 * (full ^ q0).sum() / q0.sum():.1f} %, holes {100 * (q0 & ~full).sum() / q0.sum():.1f} %, shadow out {100 * (s & ~full).sum() / q0.sum():.1f} %', fill=(0, 0, 0)); row.append(np.asarray(I))
        rows.append(np.hstack(row))
    Image.fromarray(np.vstack(rows)).save(out)
