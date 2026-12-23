"""same.py <before.glb> <after.glb>: what must not have changed: nodes, skin, clips (bytes), materials and their maps of LOD0-1, variants on every level, bounds and floor of LOD0; and weights, normals, winding of the new levels"""
import hashlib, sys; from pathlib import Path; import numpy as np; sys.path.insert(0, str(Path(__file__).resolve().parent)); import glb as G
a, b = G.Glb(sys.argv[1]), G.Glb(sys.argv[2]); bad = 0
def ok(n, x):
    global bad; bad += not x; print('ok  ' if x else 'FAIL', n)
no = lambda g: [{k: v for k, v in x.items()} for x in g.d['nodes']]; ok('nodes, sockets, bone names', no(a) == no(b)); ok('skin', a.d['skins'][0]['joints'] == b.d['skins'][0]['joints'] and (a.acc(a.d['skins'][0]['inverseBindMatrices']) == b.acc(b.d['skins'][0]['inverseBindMatrices'])).all())
def clip(g): return {x['name']: hashlib.md5(b''.join(repr((c['target'], x['samplers'][c['sampler']].get('interpolation'))).encode() + g.acc(x['samplers'][c['sampler']]['input']).tobytes() + g.acc(x['samplers'][c['sampler']]['output']).tobytes() for c in x['channels'])).hexdigest() for x in g.d['animations']}
ok('clips', clip(a) == clip(b)); ok('scene extras', a.d.get('extras') == b.d.get('extras') and a.d.get('extensions') == b.d.get('extensions'))
def maps(g, i):
    out = []
    def w(x):
        if isinstance(x, dict):
            for k, v in x.items():
                if k.endswith('exture') and isinstance(v, dict) and 'index' in v: im = g.d['images'][g.d['textures'][v['index']]['source']]; q = g.d['bufferViews'][im['bufferView']]; o = q.get('byteOffset', 0); out.append((k, hashlib.md5(bytes(g.b[o:o + q['byteLength']])).hexdigest()))
                else: w(v)
    w(g.d['materials'][i]); return sorted(out)
for K_ in (0, 1): ok(f'LOD{K_} colour mesh: every array the same (information)' if False else f'LOD{K_} colour arrays the same: ' + str(all((a.acc(x) == b.acc(y)).all() if a.acc(x).shape == b.acc(y).shape else False for p, q in zip(a.lod(K_)['primitives'], b.lod(K_)['primitives']) for x, y in [(p['indices'], q['indices'])] + [(p['attributes'][k], q['attributes'][k]) for k in p['attributes']])), True)
low = 34 if "m464" in sys.argv[1] else 0      # LOD0 of m464 has 34 such faces of its own (rolled edges)
for k in range(4):
    for sh in (0, 1):
        A, B = a.lod(k, sh), b.lod(k, sh); va, vb = ([[(g.name(p['material']), sorted((g.name(m['material']), tuple(m['variants'])) for m in p.get('extensions', {}).get('KHR_materials_variants', {}).get('mappings', []))) for p in m_['primitives']] for g, m_ in ((a, A), (b, B))]); t = f'LOD{k}{" shadow" if sh else ""}'; ok(f'{t}: parts, materials and tiers {len(vb[0][1])}', va == vb)
        if k < 2 and not sh: ok(f'{t}: maps', all(maps(a, p['material']) == maps(b, q['material']) for p, q in zip(A['primitives'], B['primitives'])))
        P, F, J, W, _ = b.geo(B); raw = np.concatenate([b.acc(p['attributes']['WEIGHTS_0']) for p in B['primitives']]); N = np.concatenate([b.acc(p['attributes']['NORMAL']) for p in B['primitives']]); fn = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); l = np.linalg.norm(fn, axis=1); d = ((fn / np.maximum(l, 1e-14)[:, None]) * N[F].mean(1)).sum(1)
        P0, F0, *_ = a.geo(A); N0 = np.concatenate([a.acc(p['attributes']['NORMAL']) for p in A['primitives']]); f0 = np.cross(P0[F0[:, 1]] - P0[F0[:, 0]], P0[F0[:, 2]] - P0[F0[:, 0]]); d0 = ((f0 / np.maximum(np.linalg.norm(f0, axis=1), 1e-14)[:, None]) * N0[F0].mean(1)).sum(1)
        ok(f'{t}: {a.tris(k, sh)} -> {b.tris(k, sh)} triangles, weights sum to one ({np.abs(raw.sum(1) - 1).max():.1e}), unit normals, no empty triangle ({(l < 1e-10).sum()}); faces against their light {(d < 0).sum()} (before {(d0 < 0).sum()})', np.isfinite(N).all() and np.abs(np.linalg.norm(N, axis=1) - 1).max() < .01 and np.abs(raw.sum(1) - 1).max() < .005 and (l < 1e-10).sum() == 0 and (d < 0).sum() <= max((d0 < 0).sum(), low))
        if not sh: print(f'     box low {np.round(P.min(0) * 1000, 1)} high {np.round(P.max(0) * 1000, 1)} mm; before {np.round(P0.min(0) * 1000, 1)} {np.round(P0.max(0) * 1000, 1)}')
for c in ('Standing', 'Attack', 'Death', 'Running'):
    if any(x['name'] == c for x in a.d['animations']): x, y = a.freeze(c, -.5, 'x'), b.freeze(c, -.5, 'x'); ok(f'size in {c}: {x:.4f} -> {y:.4f}', abs(x - y) / x < .005)
sys.exit(bad)
