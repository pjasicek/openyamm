"""swap_clips.py <in.glb> <out.glb>: puts work/clips.npz into a finished GLB. Meshes, LODs, skin, materials and textures stay byte for byte; only the animation data is replaced."""
import json, struct, sys
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
P = Path(__file__).resolve().parents[1]; b = Path(sys.argv[1]).read_bytes(); n = struct.unpack_from('<I', b, 12)[0]; d = json.loads(b[20:20 + n]); B = b[28 + n:]; g = np.load(P / 'work/frozen/rig.npz'); c = np.load(P / 'work/clips.npz')
names = [str(x) for x in g['names']]; par = g['parent'].astype(int); J = len(names); C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); node = {x['name']: i for i, x in enumerate(d['nodes'])}; old = [a['name'] for a in d['animations']]; assert sorted(old) == sorted({k.split('|')[0] for k in c.files})
gone = {i for a in d['animations'] for s in a['samplers'] for i in (s['input'], s['output'])}; keepA = [i for i in range(len(d['accessors'])) if i not in gone]; assert min(gone) > 0; usedV = {d['accessors'][i]['bufferView'] for i in keepA} | {x['bufferView'] for x in d.get('images', []) if 'bufferView' in x}
assert not any('sparse' in a for a in d['accessors']); blob = bytearray(); views = []; vm = {}; am = {}; accs = []
def view(x, extra=None): blob.extend(b'\0' * (-len(blob) % 4)); views.append(dict(extra or {}, buffer=0, byteOffset=len(blob), byteLength=len(x))); blob.extend(x); return len(views) - 1
for i, v in enumerate(d['bufferViews']):
    if i in usedV: o = v.get('byteOffset', 0); vm[i] = view(B[o:o + v['byteLength']], v)
for i in keepA: am[i] = len(accs); accs.append({**d['accessors'][i], 'bufferView': vm[d['accessors'][i]['bufferView']]})
for x in d.get('images', []):
    if 'bufferView' in x: x['bufferView'] = vm[x['bufferView']]
for m in d['meshes']:
    for p in m['primitives']:
        p['indices'] = am[p['indices']]; p['attributes'] = {k: am[v] for k, v in p['attributes'].items()}; assert not p.get('targets')
for s in d['skins']: s['inverseBindMatrices'] = am[s['inverseBindMatrices']]
def acc(a, typ, mm=False):
    a = np.ascontiguousarray(a, 'f4'); assert np.isfinite(a).all(); q = dict(bufferView=view(a.tobytes()), componentType=5126, count=len(a), type=typ)
    if mm: x = a.reshape(len(a), -1); q.update(min=x.min(0).tolist(), max=x.max(0).tolist())
    accs.append(q); return len(accs) - 1
def quat(M): q = Rotation.from_matrix(M).as_quat(); s = np.sign((q[1:] * q[:-1]).sum(1)); s[s == 0] = 1; q[1:] *= np.cumprod(s)[:, None]; return q
def local(R, p):
    lr, lp = R.copy(), p.copy()
    for j in range(J):
        if par[j] >= 0: k = par[j]; lr[:, j] = np.einsum('fba,fbc->fac', R[:, k], R[:, j]); lp[:, j] = np.einsum('fba,fb->fa', R[:, k], p[:, j] - p[:, k])
    return lr, lp
lp0 = local((C @ g['R'])[None], (g['pos'] @ C.T)[None])[1]; an = []
for clip in old:
    r, t = local(np.einsum('ab,fjbc->fjac', C, c[clip + '|R']), c[clip + '|p'] @ C.T); T = acc(np.arange(len(r)) / 30, 'SCALAR', True); a = dict(name=clip, channels=[], samplers=[])
    for j in range(J):
        for path, val, typ in (('rotation', quat(r[:, j]), 'VEC4'), ('translation', t[:, j], 'VEC3')):
            if path == 'translation' and j and np.abs(val - lp0[0, j]).max() < 2e-5 and names[j] != 'Dagger': continue
            a['samplers'].append(dict(input=T, output=acc(val, typ), interpolation='LINEAR')); a['channels'].append(dict(sampler=len(a['samplers']) - 1, target=dict(node=node[names[j]], path=path)))
    an.append(a)
d['animations'] = an; d['accessors'] = accs; d['bufferViews'] = views; blob.extend(b'\0' * (-len(blob) % 4)); d['buffers'] = [dict(byteLength=len(blob))]; js = json.dumps(d, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4)
out = Path(sys.argv[2]); tmp = out.with_name(out.name + '.tmp'); tmp.write_bytes(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(blob)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(blob), 0x004E4942) + blob); tmp.replace(out)
# proof: everything but the clips is the same
def read(p):
    b = Path(p).read_bytes(); n = struct.unpack_from('<I', b, 12)[0]; d = json.loads(b[20:20 + n]); return d, b[28 + n:]
def data(d, B, i): v = d['bufferViews'][i]; o = v.get('byteOffset', 0); return B[o:o + v['byteLength']]
(d0, B0), (d1, B1) = read(sys.argv[1]), read(out); same = [len(d0['nodes']) == len(d1['nodes']) and d0['nodes'] == d1['nodes'], d0['materials'] == d1['materials']]
same += [data(d0, B0, x['bufferView']) == data(d1, B1, y['bufferView']) for x, y in zip(d0.get('images', []), d1.get('images', []))]; A = lambda d, B, i: (data(d, B, d['accessors'][i]['bufferView']), d['accessors'][i].get('byteOffset', 0), d['accessors'][i]['count'])
same += [A(d0, B0, x['attributes'][k]) == A(d1, B1, y['attributes'][k]) for m, q in zip(d0['meshes'], d1['meshes']) for x, y in zip(m['primitives'], q['primitives']) for k in x['attributes']] + [A(d0, B0, x['indices']) == A(d1, B1, y['indices']) for m, q in zip(d0['meshes'], d1['meshes']) for x, y in zip(m['primitives'], q['primitives'])]
print('WROTE', out, out.stat().st_size, 'was', Path(sys.argv[1]).stat().st_size, '; unchanged outside the clips:', all(same), len(same), 'checks'); assert all(same)
