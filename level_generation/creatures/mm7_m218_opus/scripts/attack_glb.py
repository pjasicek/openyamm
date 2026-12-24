"""The installed GLB with only its Attack clip replaced by the one in work/frozen/clips.npz: attack_glb.py [base.glb] [out.glb]. Everything else is carried over untouched and compared at the end:
the new keys are appended behind the old binary block, so every other byte keeps its place; the old attack's keys stay as unused bytes until `--compact` drops them and moves the rest up."""
import json, copy, sys
import numpy as np
from pathlib import Path
from glblib import Glb
import export as E
from film import spear_frame
P = E.P; a = [x for x in sys.argv[1:] if x != '--compact']; ROOT = P.parents[2]; BASE = Path(a[0]) if a else ROOT / 'assets_source/worlds/mm7/models/mm7_m218.glb'; OUT = Path(a[1]) if len(a) > 1 else P / 'work/attack_fix/mm7_m218.glb'
def clip(g):
    d = g.d; names = [d['nodes'][j]['name'] for j in d['skins'][0]['joints']]; z = np.load(P / 'work/frozen/rig.npz'); N = [str(x) for x in z['joints']]; assert names == N + ['Spear']; par = [int(x) for x in z['parent']] + [N.index('B_L_Hand')]
    c = dict(np.load(P / 'work/frozen/clips.npz')); n = len(c['attack|t']); sf = [spear_frame(c, 'attack', f) for f in range(n)]; R = np.concatenate([c['attack|R'], np.array([m for _, m in sf])[:, None]], 1); p = np.concatenate([c['attack|p'], np.array([o for o, _ in sf])[:, None]], 1)
    R = np.einsum('ab,...bc,dc->...ad', E.C, R, E.C); p = p @ E.C.T; r, t = R.copy(), p.copy()
    for j, k in enumerate(par):
        if k >= 0: r[:, j] = np.einsum('fba,fbc->fac', R[:, k], R[:, j]); t[:, j] = np.einsum('fba,fb->fa', R[:, k], p[:, j] - p[:, k])
    T = g.add(c['attack|t'][:, None], 'SCALAR', mm=True); A = dict(name='Attack', channels=[], samplers=[])
    for j, node in enumerate(d['skins'][0]['joints']):
        for path, v, typ in (('rotation', E.quat(r[:, j]), 'VEC4'), ('translation', t[:, j], 'VEC3')):
            if path == 'translation' and j and names[j] != 'Spear' and np.abs(v - np.array(d['nodes'][node]['translation'])).max() < 2e-5: continue
            A['samplers'].append(dict(input=T, output=g.add(v, typ), interpolation='LINEAR')); A['channels'].append(dict(sampler=len(A['samplers']) - 1, target=dict(node=node, path=path)))
    return A
def refs(d, view):
    """every place in the JSON that names an accessor (view=False) or a bufferView (view=True) as (holder, key)"""
    if view: return [(x, 'bufferView') for q in ('accessors', 'images') for x in d.get(q, []) if 'bufferView' in x]
    out = [(s, k) for x in d['animations'] for s in x['samplers'] for k in ('input', 'output')] + [(s, 'inverseBindMatrices') for s in d['skins']]
    for m in d['meshes']:
        for p in m['primitives']: out += [(p['attributes'], k) for k in p['attributes']] + ([(p, 'indices')] if 'indices' in p else []) + [(t, k) for t in p.get('targets', []) for k in t]
    return out
def compact(g):
    d = g.d; r = refs(d, False); used = sorted({h[k] for h, k in r}); m = {x: i for i, x in enumerate(used)}; d['accessors'] = [d['accessors'][x] for x in used]
    for h, k in r: h[k] = m[h[k]]
    r = refs(d, True); used = sorted({h[k] for h, k in r}); m = {x: i for i, x in enumerate(used)}; V = [d['bufferViews'][x] for x in used]; B = bytearray()
    for v in V: o = v.get('byteOffset', 0); B.extend(bytes(-len(B) % 4)); n = len(B); B.extend(g.B[o:o + v['byteLength']]); v['byteOffset'] = n
    d['bufferViews'] = V; g.B = B
    for h, k in r: h[k] = m[h[k]]
if __name__ == '__main__':
    g = Glb(BASE); i = next(i for i, x in enumerate(g.d['animations']) if x['name'] == 'Attack'); assert json.dumps(g.d).count('"accessor"') == 0; g.d['animations'][i] = clip(g)
    if '--compact' in sys.argv: compact(g)
    OUT.parent.mkdir(parents=True, exist_ok=True); g.write(OUT); a, b = Glb(BASE), Glb(OUT); raw = lambda g, i: (lambda x, v: (x['componentType'], x['type'], x['count'], x.get('min'), x.get('max'), x.get('normalized'), x.get('byteOffset', 0), v.get('byteStride'), bytes(g.B[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']])))(g.d['accessors'][i], g.d['bufferViews'][g.d['accessors'][i]['bufferView']])
    def flat(g):
        """the whole JSON with every accessor and image replaced by its bytes, without the Attack clip"""
        d = copy.deepcopy(g.d); d['animations'] = [x for x in d['animations'] if x['name'] != 'Attack']
        for h, k in refs(d, False): h[k] = raw(g, h[k])
        for x in d['images']: v = g.d['bufferViews'][x.pop('bufferView')]; x['bytes'] = bytes(g.B[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']])
        [d.pop(k) for k in ('accessors', 'bufferViews', 'buffers')]; return d
    x, y = flat(a), flat(b); print('keys', sorted(x)); [print(f'  {k:16s}', 'same bytes' if x[k] == y.get(k) else 'CHANGED') for k in x]; assert x == y and x.keys() == y.keys(); print('order of clips', [q['name'] for q in b.d['animations']] == [q['name'] for q in a.d['animations']]); print('SAME except Attack;', BASE.stat().st_size, '->', OUT.stat().st_size, 'bytes, Attack', round(b.end('Attack'), 4), 's, was', round(a.end('Attack'), 4))
