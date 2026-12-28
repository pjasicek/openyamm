"""rock.py shape: work/reduce/rs<1..3>.npz (300 / 150 / 72 triangles) and the four shadow meshes; then `T=r uv.sh 1 2 3`, `T=r bk.sh 1 2 3`; rock.py glb: export of the rock with its far levels -> work/reduce/rock.glb. LOD0 stays as it is."""
import sys, json, copy; from pathlib import Path; import numpy as np
H = Path(__file__).resolve().parent; P = H.parents[1]; sys.path.insert(0, str(H)); import qem3; from glblib import Glb
q = np.load(P / 'work/panel/geo_Rock.npz'); K = float((P / 'work/scale.txt').read_text()); un = lambda x: x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-12); LV = {1: 300, 2: 150, 3: 72}; SH = {0: 200, 1: 150, 2: 72, 3: 48}; C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)
def shape(n):
    _, i, inv = np.unique(np.round(q['v'][q['f']].reshape(-1, 3) * 2e4).astype(int), axis=0, return_index=True, return_inverse=True); x = q['v'][q['f']].reshape(-1, 3)[i].astype(float); f = inv.reshape(-1, 3); I = np.concatenate([np.eye(3), np.zeros((3, 1))], 1)[None, None]; M = qem3.Mesh(x, f, np.zeros(len(f), int), np.ones((len(x), 1)), np.repeat(I, 3, 0), np.ones(1), np.array([4])); M.run(n); x, f, _, _ = M.result(); return x, f
def corner(x, f, ang=48):
    fn = np.cross(x[f[:, 1]] - x[f[:, 0]], x[f[:, 2]] - x[f[:, 0]]); u = un(fn); n = np.zeros((len(f), 3, 3)); at = [np.flatnonzero((f == v).any(1)) for v in range(len(x))]
    for i, t in enumerate(f):
        for j, v in enumerate(t): k = at[v]; n[i, j] = un(fn[k[u[k] @ u[i] > np.cos(np.radians(ang))]].sum(0))
    return n
if sys.argv[1] == 'shape':
    for l, n in LV.items():
        x, f = shape(n); w = np.zeros((len(x), 90)); w[:, 0] = 1; m = len(f); np.savez(P / f'work/reduce/rs{l}.npz', v=x, f=f, lab=np.full(m, 'Boulder', 'U20'), reg=np.full(m, 'Boulder', 'U20'), w=w, n=corner(x, f), twin=np.zeros(m, bool), tex=np.full(m, 3)); e = np.sort(np.r_[f[:, :2], f[:, 1:], f[:, [2, 0]]], 1); vol = lambda a, t: (a[t[:, 0]] * np.cross(a[t[:, 1]], a[t[:, 2]])).sum() / 6; print('rock LOD', l, m, 'open edges', int((np.unique(e, axis=0, return_counts=True)[1] != 2).sum()), 'volume against LOD0', round(vol(x, f) / vol(q['v'].astype(float), q['f']), 3))
else:
    g = Glb(P / 'export/mm8_m520_boulder.glb'); d = g.d; m0 = d['meshes'][0]; assert 'extras' not in m0, 'far levels already in'; D = P / 'work/reduce/rmaps'; lods, sh = [], []
    def tex(f): b = f.read_bytes(); g.B.extend(bytes(-len(g.B) % 4)); d['bufferViews'].append(dict(buffer=0, byteOffset=len(g.B), byteLength=len(b))); g.B.extend(b); d['images'].append(dict(name=f.stem, mimeType='image/png', bufferView=len(d['bufferViews']) - 1)); d['textures'].append(dict(source=len(d['images']) - 1, sampler=0)); return len(d['textures']) - 1
    def prim(p, n, uv, f, mat): return dict(attributes=dict(POSITION=g.add(p, 'VEC3', mm=True), NORMAL=g.add(n, 'VEC3'), TEXCOORD_0=g.add(uv, 'VEC2')), indices=g.add(f.reshape(-1), 'SCALAR', 5123), material=mat)
    for l in LV: z = np.load(D / f'L{l}_Rock.npz'); m = copy.deepcopy(d['materials'][0]); m['name'] += f'_LOD{l}'; m['pbrMetallicRoughness']['baseColorTexture']['index'] = tex(D / f'L{l}_cyc_rock_basecolor.png'); m['pbrMetallicRoughness']['metallicRoughnessTexture']['index'] = tex(D / f'L{l}_cyc_rock_orm.png'); m['normalTexture']['index'] = tex(D / f'L{l}_cyc_rock_normal.png'); d['materials'].append(m); d['meshes'].append(dict(name=f'Boulder_LOD{l}', primitives=[prim(z['p'] @ C, z['n'] @ C, z['uv'], z['f'], len(d['materials']) - 1)])); lods.append(len(d['meshes']) - 1)
    for l, n in SH.items():
        x, f = shape(n); fn = np.cross(x[f[:, 1]] - x[f[:, 0]], x[f[:, 2]] - x[f[:, 0]]); vn = np.zeros_like(x); [np.add.at(vn, f[:, i], fn) for i in range(3)]; vn = un(vn); d['meshes'].append(dict(name='Boulder' + (f'_LOD{l}' if l else '') + '_Shadow', primitives=[prim(x * K - vn * (.004 + .002 * l), vn, np.zeros((len(x), 2)), f, 0)])); sh.append(len(d['meshes']) - 1)
    m0['extras'] = dict(openyamm_lods=lods, openyamm_shadow_lods=sh); g.write(P / 'work/reduce/rock.glb')
    for m in d['meshes']: print(f"{m['name']:22s} {sum(d['accessors'][p['indices']]['count'] // 3 for p in m['primitives'])} triangles")
