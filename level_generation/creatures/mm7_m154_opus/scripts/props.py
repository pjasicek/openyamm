"""Bow and arrow as GLBs with their own textures: work/bow.npz, work/arrow.npz -> export/mm7_m154_{bow,arrow}_opus.glb. Run with lod_repair_claude/venv/bin/python.
Four levels, all in one atlas (far levels smaller). The paint is computed in the prop's own space (wood grain along the limb, leather windings, feather barbs), so no cut of the layout shows. Bow and arrow stay in the frame of their joints."""
import json, struct, sys
from io import BytesIO
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt
import xatlas, posed, raster
P = Path(__file__).resolve().parents[1]; L = np.array([.2126, .7152, .0722]); (P / 'export').mkdir(exist_ok=True)
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def noise(q, seed, o=3):
    r = np.random.default_rng(seed); s = 0
    for k in range(o): d = r.normal(size=(3, 3)); s = s + np.sin(q @ d[0] * 2 ** k + 1.7 * np.sin(q @ d[1] * 2 ** k) + r.uniform(0, 6)) * np.cos(q @ d[2] * 2 ** k) / 2 ** k
    return s / 1.6
def corners(v, f, lim):                                     # corner normals, hard beyond lim degrees
    t = v[f]; fn = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); u = fn / np.maximum(np.linalg.norm(fn, axis=1), 1e-14)[:, None]; at = [[] for _ in v]; n = np.zeros((len(f), 3, 3)); c = np.cos(np.radians(lim))
    for i, q in enumerate(f): [at[x].append(i) for x in q]
    for i, q in enumerate(f):
        for k, x in enumerate(q): s = sum(fn[j] for j in at[x] if u[j] @ u[i] > c); n[i, k] = s / max(np.linalg.norm(s), 1e-14)
    return n
BOW = dict(wrap=([54, 37, 26], .66, .2), riser=([90, 41, 27], .5, .3), wood=([98, 56, 32], .52, .28), horn=([50, 42, 38], .4, .35), bronze=([70, 49, 33], .6, .22)); ARROW = dict(shaft=([150, 112, 56], .7, .12), nock=([112, 122, 44], .6, .15), copper=([112, 106, 100], .4, .5), fletch=([206, 208, 216], .85, .06))
def field(name, mat, p):
    """height (metres) and shade (1 = plain) of material mat at points p of the prop"""
    a = np.arctan2(p[:, 1], p[:, 0]); z = p[:, 2]
    if name == 'bow':
        s = np.abs(z); line = np.interp(s, [0, .1, .24, .36, .48, .57, .60, .64], [0, .004, .031, .073, .127, .168, .176, .160]); p = np.c_[p[:, 0], p[:, 1] - line, z]; a = np.arctan2(p[:, 1], p[:, 0])
        if mat in ('wrap', 'bronze'): w = np.sin((z + (.010 if mat == 'wrap' else .006) * a * np.sign(z + 1e-9)) * 2 * np.pi / .0085); return .00045 * np.sqrt(np.clip(w * .5 + .5, 0, 1)) + .00010 * noise(p * 260, 4), .55 + .55 * np.sqrt(np.clip(w * .5 + .5, 0, 1)) + .10 * noise(p * 140, 5)
        g = noise(p * [420, 420, 26], 1) + .6 * noise(p * [900, 900, 40], 2); sc = noise(p * [60, 60, 22], 7); return .00010 * g, 1 + .16 * g + .13 * sc
    if mat == 'fletch': r = np.hypot(p[:, 0], p[:, 1]); b = np.sin((z + r * .9) * 2 * np.pi / .0032); return .00010 * b, .92 + .10 * b - .35 * ss(.0065, .003, r) + .05 * noise(p * 200, 3)
    if mat == 'copper': g = noise(p * 300, 5); return .00012 * g, 1 + .18 * g
    g = noise(p * [500, 500, 24], 2); return .00005 * g, 1 + .14 * g
def make(name, mats, budget, scale, size, lim, H):
    d = np.load(P / f'work/{name}.npz'); v0, f0, m0 = d['v'], d['f'], d['m']; names = [str(x) for x in d['mats']]; lv = []; cen = v0[f0].mean(1)
    for l, b in enumerate(budget):
        if not l: f = f0
        else:
            # the material borders keep their rings as far as the count allows; parts count by their own size
            f = posed.collapse(v0[None], f0, b, 1.)
        c = v0[f].mean(1); n = np.cross(v0[f[:, 1]] - v0[f[:, 0]], v0[f[:, 2]] - v0[f[:, 0]]); keep = np.linalg.norm(n, axis=1) > 1e-12; f, c = f[keep], c[keep]
        if not l: m = m0[keep]
        else: m = np.array([np.bincount(np.concatenate([m0[(f0 == x).any(1)] for x in t])).argmax() for t in f])
        lv.append((f, m, corners(v0, f, lim)))
    a = xatlas.Atlas()
    for (f, m, n), s in zip(lv, scale): u, i = np.unique(f, return_inverse=True); a.add_mesh((v0[u] * s).astype('f4'), i.reshape(-1, 3).astype('u4'))
    o = xatlas.PackOptions(); o.resolution = max(size); o.padding = 3; o.bilinear = True; o.create_image = False; co = xatlas.ChartOptions(); co.max_iterations = 4; a.generate(co, o); print(name, 'atlas', a.width, a.height, 'use', round(float(a.utilization), 3), 'triangles', [len(x[0]) for x in lv]); assert a.atlas_count == 1
    W, N = size; col, orm, nm = (np.zeros((N, W, 3)) for _ in range(3)); full = np.zeros((N, W), bool); UV = []
    for k, (f, m, n) in enumerate(lv):
        vm, ix, uv = a[k]; uv = uv[ix].reshape(-1, 3, 2); UV.append(uv)
        for i, r, c, b in raster.tri_raster(uv * [W, N], N, W):
            r, c = np.minimum(r, N - 1), np.minimum(c, W - 1); p = b @ v0[f[i]]; J = np.linalg.solve(np.c_[uv[i][1] - uv[i][0], uv[i][2] - uv[i][0]].T, np.stack([v0[f[i][1]] - v0[f[i][0]], v0[f[i][2]] - v0[f[i][0]]])) / [[W], [N]]; mt = names[m[i]] if name == 'bow' else names[m[i]]; rgb, rough, spec = mats[mt]
            mm = np.full(len(p), m[i])
            if name == 'bow': s = np.abs(p[:, 2]); mm = np.array([names.index(q) for q in ('wrap', 'bronze', 'riser', 'wood', 'horn')])[np.searchsorted([.0565, .0745, .232, .5565], s)]      # the borders are painted by height, so far levels show the same bands
            for q in np.unique(mm):
                w = mm == q; mt = names[q]; rgb, rough, spec = mats[mt]; hg, sh = field(name, mt, p[w]); dx = field(name, mt, p[w] + J[0] * .5)[0] - field(name, mt, p[w] - J[0] * .5)[0]; dy = field(name, mt, p[w] + J[1] * .5)[0] - field(name, mt, p[w] - J[1] * .5)[0]; lx, ly = np.linalg.norm(J, axis=1)
                e = 1.
                if name == 'bow': e = 1 - .5 * np.exp(-(np.min(np.abs(np.abs(p[w][:, 2])[:, None] - [.0565, .0745, .232, .5565]), 1) / .0022) ** 2)      # a dark joint between two materials
                col[r[w], c[w]] = np.clip(np.array(rgb) / 255 * (sh * e)[:, None], 0, 1); orm[r[w], c[w]] = np.c_[np.full(w.sum(), spec), np.clip(rough + .12 * (1 - sh), .2, 1), np.zeros(w.sum())]; t = np.c_[-dx / lx, dy / ly, np.ones(w.sum())]; t[:, :2] = np.clip(t[:, :2] * H, -.8, .8); nm[r[w], c[w]] = t / np.linalg.norm(t, axis=1)[:, None]
            full[r, c] = True
    y, x = distance_transform_edt(~full, return_distances=False, return_indices=True); T = {k: Image.fromarray((np.clip(z[y, x], 0, 1) * 255 + .5).astype('u1')) for k, z in dict(basecolor=col, normal=nm * .5 + .5, orm=orm).items()}; [i.save(P / f'work/maps/m154_{name}_{k}.png') for k, i in T.items()]
    blob = bytearray(); nn = name.capitalize(); doc = dict(asset=dict(version='2.0', generator='OpenYAMM mm7_m154_opus'), scene=0, scenes=[dict(name='Scene', nodes=[0])], nodes=[dict(name=nn, mesh=0)], meshes=[], accessors=[], bufferViews=[], materials=[], textures=[], images=[], samplers=[dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)])
    def view(b): blob.extend(b'\0' * (-len(blob) % 4)); doc['bufferViews'].append(dict(buffer=0, byteOffset=len(blob), byteLength=len(b))); blob.extend(b); return len(doc['bufferViews']) - 1
    def acc(a, typ, comp='f4', mm=False):
        a = np.ascontiguousarray(a, comp); assert np.isfinite(a).all(); d = dict(bufferView=view(a.tobytes()), componentType={'f4': 5126, 'u2': 5123}[comp], count=len(a), type=typ)
        if mm: d.update(min=a.min(0).tolist(), max=a.max(0).tolist())
        doc['accessors'].append(d); return len(doc['accessors']) - 1
    for k, i in T.items(): b = BytesIO(); i.save(b, 'PNG'); doc['images'].append(dict(name=f'm154_{name}_opus_{k}', mimeType='image/png', bufferView=view(b.getvalue()))); doc['textures'].append(dict(source=len(doc['images']) - 1, sampler=0))
    doc['materials'].append(dict(name=f'M154{nn}', normalTexture=dict(index=1), pbrMetallicRoughness=dict(baseColorTexture=dict(index=0), metallicRoughnessTexture=dict(index=2), metallicFactor=0, roughnessFactor=1), extras=dict(openyamm_specular=1.0, openyamm_specular_mask=True)))
    for k, ((f, m, n), uv) in enumerate(zip(lv, UV)):
        key, inv = np.unique(np.c_[f.ravel(), np.round(n.reshape(-1, 3), 4), np.round(uv.reshape(-1, 2), 6)], axis=0, return_inverse=True); q = key[:, 1:4] / np.linalg.norm(key[:, 1:4], axis=1)[:, None]
        doc['meshes'].append(dict(name=nn + (f'_LOD{k}' if k else ''), primitives=[dict(attributes=dict(POSITION=acc(v0[key[:, 0].astype(int)], 'VEC3', mm=True), NORMAL=acc(q, 'VEC3'), TEXCOORD_0=acc(key[:, 4:], 'VEC2')), indices=acc(inv.reshape(-1), 'SCALAR', 'u2'), material=0)]))
    doc['meshes'][0]['extras'] = dict(openyamm_lods=[1, 2, 3]); blob.extend(b'\0' * (-len(blob) % 4)); doc['buffers'] = [dict(byteLength=len(blob))]; js = json.dumps(doc, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4); out = P / f'export/mm7_m154_{name}_opus.glb'
    out.write_bytes(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(blob)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(blob), 0x004E4942) + blob); print('WROTE', out, out.stat().st_size)
make('bow', BOW, (524, 260, 120, 60), (1, .5, .35, .25), (1024, 1024), 50, 1.); make('arrow', ARROW, (110, 74, 40, 20), (1, .5, .35, .25), (256, 512), 40, 1.)
