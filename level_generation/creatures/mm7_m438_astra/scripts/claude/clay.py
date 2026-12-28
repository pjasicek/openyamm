"""Claude round, step 5: clay GLBs. Nodes, skin and all animation data are copied byte for byte from work/before_claude, only the meshes are new. Writes export/."""
import sys; sys.path.insert(0, str(__import__('pathlib').Path(__file__).parent))
from common import *
import struct, copy
def write(src, npz, path, actor):
    o = G('', src); g = np.load(npz); d = copy.deepcopy(o.j); used = set(); out = bytearray(); bv = []; ac = []
    for an in d.get('animations', []): [used.update((s['input'], s['output'])) for s in an['samplers']]
    if actor: used.add(d['skins'][0]['inverseBindMatrices'])
    mp = {}
    for i in sorted(used):
        a = dict(d['accessors'][i]); v = d['bufferViews'][a['bufferView']]; out.extend(bytes(-len(out) % 4)); s = v.get('byteOffset', 0); raw = o.b[s:s + v['byteLength']]; bv.append(dict(buffer=0, byteOffset=len(out), byteLength=len(raw))); out.extend(raw); a['bufferView'] = len(bv) - 1; mp[i] = len(ac); ac.append(a)
    for an in d.get('animations', []):
        for s in an['samplers']: s['input'] = mp[s['input']]; s['output'] = mp[s['output']]
    if actor: d['skins'][0]['inverseBindMatrices'] = mp[d['skins'][0]['inverseBindMatrices']]
    def acc(x, kind, t, ct):
        a = np.ascontiguousarray(x, t); out.extend(bytes(-len(out) % 4)); bv.append(dict(buffer=0, byteOffset=len(out), byteLength=a.nbytes)); out.extend(a.tobytes()); r = dict(componentType=ct, type=kind, count=len(a), bufferView=len(bv) - 1)
        if kind in ('VEC3', 'SCALAR'): b = a.reshape(len(a), -1); r.update(min=b.min(0).tolist(), max=b.max(0).tolist())
        ac.append(r); return len(ac) - 1
    at = dict(POSITION=acc(g['v'] @ C, 'VEC3', 'f4', 5126), NORMAL=acc(unit(g['n']) @ C, 'VEC3', 'f4', 5126), COLOR_0=acc(g['c'], 'VEC3', 'f4', 5126))
    if actor: at.update(JOINTS_0=acc(g['j'], 'VEC4', 'u1', 5121), WEIGHTS_0=acc(g['w'], 'VEC4', 'f4', 5126))
    nm = o.j['meshes'][0]['name']; d.update(meshes=[dict(name=nm, primitives=[dict(attributes=at, material=0, indices=acc(g['f'].ravel(), 'SCALAR', 'u2', 5123))])], materials=[dict(name='Clay', pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=.86))], accessors=ac, bufferViews=bv)
    [d.pop(k, None) for k in ('images', 'textures', 'samplers', 'extensions', 'extensionsUsed')]; out.extend(bytes(-len(out) % 4)); d['buffers'] = [dict(byteLength=len(out))]; js = json.dumps(d, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4); Path(path).write_bytes(struct.pack('<4sIII4s', b'glTF', 2, 28 + len(js) + len(out), len(js), b'JSON') + js + struct.pack('<I4s', len(out), b'BIN\0') + out)
    n = G('', path); same = all(np.array_equal(o.acc(a[k]), n.acc(b[k])) for x, y in zip(o.j.get('animations', []), n.j.get('animations', [])) for a, b in zip(x['samplers'], y['samplers']) for k in ('input', 'output')); print(path, len(g['f']), 'triangles; nodes equal', o.j['nodes'] == n.j['nodes'], '; animation data equal', same)
if __name__ == '__main__':
    B = W / 'before_claude'; write(W / 'cand/raised.glb', W / 'body.npz', P / 'export/mm7_m438.glb', True); write(B / 'mm7_m438_forearm_astra.glb', W / 'club.npz', P / 'export/mm7_m438_forearm_astra.glb', False)
