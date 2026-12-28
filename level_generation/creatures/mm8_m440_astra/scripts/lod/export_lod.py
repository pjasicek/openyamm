"""The whole model: near mesh, three far levels with their own maps, four shadow meshes, all tiers on every level; body and club -> export/t. Runs scripts/paint/export_tex.py with a mesh writer that knows the levels."""
import sys, runpy, json
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(P / 'scripts/claude'), str(P / 'scripts/paint')]; D = P / 'work/lod'
import export as E
src = (P / 'scripts/paint/export_tex.py').read_text(); head = src[:src.index('E.materials = lambda')]; G = dict(__file__=str(P / 'scripts/paint/export_tex.py'), __name__='export_tex'); exec(compile(head, 'export_tex.py', 'exec'), G); near, tex, material, TI, T = (G[k] for k in ('mesh', 'tex', 'material', 'TI', 'T'))
def four(w): j = np.argsort(-w, 1)[:, :4]; x = np.take_along_axis(w, j, 1); x[x < 1e-4] = 0; j[x == 0] = 0; return j, x / x.sum(1, keepdims=True)
def corner_split(v, f, n, uv=None):
    k = np.c_[f.ravel(), np.round(uv.reshape(-1, 2) * 65536)] if uv is not None else f.ravel()[:, None]; _, i, r = np.unique(k, axis=0, return_index=True, return_inverse=True); return f.ravel()[i], (uv.reshape(-1, 2)[i] if uv is not None else None), r.ravel()
def far(g, d, level, skin):
    z = np.load(D / f"{'body' if skin else 'club'}_lod{level}.npz"); label = 'M440' if skin else 'Club'; o, uv, f = corner_split(z['v'], z['f'], z['n'], z['uv'] * [1, -1] + [0, 1]); stem = f"far{'' if skin else 'club'}{level}"; at = dict(POSITION=g.add(z['v'][o], 'VEC3', mm=True), NORMAL=g.add(E.unit(z['n'][o]), 'VEC3'), TEXCOORD_0=g.add(uv, 'VEC2'))
    if skin: j, w = four(z['w'][o]); at.update(JOINTS_0=g.add(j, 'VEC4', 5123), WEIGHTS_0=g.add(w, 'VEC4'))
    pr = dict(attributes=at, indices=g.add(f, 'SCALAR', 5123))
    if skin:
        mk = tex(g, d, f'{stem}_mask'); a = [material(g, d, f'{stem}_{TI[0]}', stem, dict(openyamm_region_mask=dict(index=mk), openyamm_region_ramps=T['materials'][0]['ramps'][TI[0]]))]
        for v in TI[1:]: c = json.loads(json.dumps(d['materials'][a[0]])); c['name'] = f'{stem}_{v}'; c['extras']['openyamm_region_ramps'] = T['materials'][0]['ramps'][v]; d['materials'].append(c); a.append(len(d['materials']) - 1)
        pr['material'] = a[0]; pr['extensions'] = dict(KHR_materials_variants=dict(mappings=[dict(material=x, variants=[i]) for i, x in enumerate(a)]))
    else: pr['material'] = material(g, d, stem, stem)
    d['meshes'].append(dict(name=f'{label}_LOD{level}', primitives=[pr])); print(label, 'LOD', level, 'triangles', len(z['f']), 'vertices', len(o))
def shade(g, d, level, skin):
    z = np.load(D / f"{'body' if skin else 'club'}_shadow{level}.npz"); label = 'M440' if skin else 'Club'; at = dict(POSITION=g.add(z['v'], 'VEC3', mm=True))
    if skin: j, w = four(z['w']); at.update(JOINTS_0=g.add(j, 'VEC4', 5123), WEIGHTS_0=g.add(w, 'VEC4'))
    d['meshes'].append(dict(name=label + (f'_LOD{level}' if level else '') + '_Shadow', primitives=[dict(attributes=at, indices=g.add(z['f'].ravel(), 'SCALAR', 5123), material=0)])); print(label, 'shadow', level, 'triangles', len(z['f']))
def mesh(g, d, name, q, skin):
    m = near(g, d, name, q, skin)
    for i in (1, 2, 3): far(g, d, i, skin)
    for i in (0, 1, 2, 3): shade(g, d, i, skin)
    m['extras'] = {'openyamm_lods': [1, 2, 3], 'openyamm_shadow_lods': [4, 5, 6, 7]}; return m
build = E.build
def whole(src, out, prop=False): build(src, out, prop)
tail = src[src.index('E.materials = lambda'):].replace("E.mesh = mesh", "E.mesh = MESH"); G['MESH'] = mesh; exec(compile(tail, 'export_tex.py', 'exec'), G)
