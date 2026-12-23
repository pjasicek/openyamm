"""Step 4: export.py [out.glb] [maps_dir]: the game mesh with its lining (reversed twins, turned normals), the 64-joint rig and the clips, plus
the sword as its own GLB. Plain glTF writing (no Blender), run with claude_shared/gltf_venv. Without maps: one flat material per part colour."""
import json, os, struct, sys
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
P = Path(__file__).resolve().parents[1]; out = Path(sys.argv[1]) if len(sys.argv) > 1 else P / 'work/lod0.glb'; g = np.load(P / 'work/rig.npz'); c = np.load(P / 'work/clips.npz'); L = np.load(P / 'work/lining.npz'); C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)
maps = Path(sys.argv[2]) if len(sys.argv) > 2 else None; KS = 92.8 / 110                                            # size: actors.yml keeps scale 110 of the installed model
names = [str(x) for x in g['names']]; par = g['parent'].astype(int); J = len(names); assert int(L['n']) == len(g['f']), 'lining.npz belongs to another mesh: run see.py line=40'
def unit(n):
    """The game refuses a file with a normal that is not finite and of length 1: stop here instead of hiding it."""
    l = np.linalg.norm(n, axis=1); assert np.isfinite(n).all() and (abs(l - 1) < .01).all(), ('broken normals', np.flatnonzero(~(abs(l - 1) < .01))[:10]); return n / l[:, None]
def loose_pairs(f):
    """A triangle and its reverse on the same three vertices that no other triangle uses (Boot.R 867 and 1023): nothing to see, normals cancel out."""
    k = {}; use = np.bincount(f.ravel()); [k.setdefault(tuple(sorted(t)), []).append(i) for i, t in enumerate(f.tolist())]; return [i for t, q in k.items() if len(q) == 2 and (use[list(t)] == 2).all() for i in q]
class Doc:
    def __init__(s): s.b = bytearray(); s.d = dict(asset=dict(version='2.0', generator='OpenYAMM mm7_m246_opus'), scene=0, scenes=[], nodes=[], meshes=[], accessors=[], bufferViews=[], materials=[])
    def view(s, b): s.b.extend(b'\0' * (-len(s.b) % 4)); s.d['bufferViews'].append(dict(buffer=0, byteOffset=len(s.b), byteLength=len(b))); s.b.extend(b); return len(s.d['bufferViews']) - 1
    def acc(s, a, typ, comp='f4', mm=False):
        a = np.ascontiguousarray(a, comp); assert np.isfinite(a).all(), typ; d = dict(bufferView=s.view(a.tobytes()), componentType={'f4': 5126, 'u2': 5123, 'u1': 5121}[comp], count=len(a), type=typ)
        if mm: q = a.reshape(len(a), -1); d.update(min=q.min(0).tolist(), max=q.max(0).tolist())
        s.d['accessors'].append(d); return len(s.d['accessors']) - 1
    def image(s, p): s.d.setdefault('images', []).append(dict(name=Path(p).stem, mimeType='image/png', bufferView=s.view(Path(p).read_bytes()))); s.d.setdefault('samplers', [dict(magFilter=9729, minFilter=9987, wrapS=33071, wrapT=33071)]); s.d.setdefault('textures', []).append(dict(sampler=0, source=len(s.d['images']) - 1)); return len(s.d['textures']) - 1
    def painted(s, v, f, n, uv, mat, sets, w=None):
        """One primitive per texture set; corners with the same vertex, normal and UV share a vertex."""
        pr = []
        for k, (name, stem) in enumerate(sets or [(None, None)]):      # sets None: reuse material 0
            m = mat == k; vi = f[m].ravel(); nn = n[m].reshape(-1, 3); nn = unit(nn); uu = uv[m].reshape(-1, 2); key, inv = np.unique(np.c_[vi, np.round(nn, 4), np.round(uu, 6)], axis=0, return_inverse=True); vid = key[:, 0].astype(int); nk = unit(key[:, 1:4]); uk = key[:, 4:] * [1, -1] + [0, 1]
            at = dict(POSITION=s.acc(v[vid] @ C.T, 'VEC3', mm=True), NORMAL=s.acc(nk @ C.T, 'VEC3'), TEXCOORD_0=s.acc(uk, 'VEC2'))
            if w is not None: W = w[vid]; top = np.argsort(-W, axis=1)[:, :4]; q = np.take_along_axis(W, top, 1); q[q < .004] = 0; q /= q.sum(1)[:, None]; top[q == 0] = 0; at.update(JOINTS_0=s.acc(top, 'VEC4', 'u1'), WEIGHTS_0=s.acc(q, 'VEC4'))
            if name is None: pr.append(dict(attributes=at, indices=s.acc(inv.reshape(-1), 'SCALAR', 'u2'), material=0)); continue
            t = [s.image(maps / f'{stem}_{x}.png') for x in ('basecolor', 'normal', 'orm')]; i = len(s.d['materials'])
            s.d['materials'].append(dict(name=name, normalTexture=dict(index=t[1]), pbrMetallicRoughness=dict(baseColorTexture=dict(index=t[0]), metallicRoughnessTexture=dict(index=t[2]), metallicFactor=0, roughnessFactor=1), extras=dict(openyamm_specular=1.0, openyamm_specular_mask=True))); pr.append(dict(attributes=at, indices=s.acc(inv.reshape(-1), 'SCALAR', 'u2'), material=i))
        return pr
    def prims(s, v, f, n, col, w=None):
        """One primitive per colour; corners with the same vertex and normal share a vertex."""
        pr = []; cols, ci = np.unique(np.round(col, 4), axis=0, return_inverse=True); ci = ci.reshape(-1)
        for k, cc in enumerate(cols):
            m = ci == k; vi = f[m].ravel(); nn = n[m].reshape(-1, 3); nn = unit(nn); key, inv = np.unique(np.c_[vi, np.round(nn, 4)], axis=0, return_inverse=True); vid = key[:, 0].astype(int); nk = unit(key[:, 1:]); at = dict(POSITION=s.acc(v[vid] @ C.T, 'VEC3', mm=True), NORMAL=s.acc(nk @ C.T, 'VEC3'))
            if w is not None: W = w[vid]; top = np.argsort(-W, axis=1)[:, :4]; q = np.take_along_axis(W, top, 1); q[q < .004] = 0; q /= q.sum(1)[:, None]; top[q == 0] = 0; at.update(JOINTS_0=s.acc(top, 'VEC4', 'u1'), WEIGHTS_0=s.acc(q, 'VEC4'))
            s.d['materials'].append(dict(name=f'flat{k}', pbrMetallicRoughness=dict(baseColorFactor=[*map(float, cc), 1], metallicFactor=0, roughnessFactor=.7))); pr.append(dict(attributes=at, indices=s.acc(inv.reshape(-1), 'SCALAR', 'u2'), material=k))
        return pr
    def write(s, p):
        s.b.extend(b'\0' * (-len(s.b) % 4)); s.d['buffers'] = [dict(byteLength=len(s.b))]; js = json.dumps(s.d, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4)
        p.write_bytes(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(s.b)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(s.b), 0x004E4942) + s.b); print('WROTE', p, p.stat().st_size)
def quat(M):
    q = Rotation.from_matrix(M).as_quat()
    for i in range(1, len(q)):
        if q[i] @ q[i - 1] < 0: q[i] = -q[i]
    return q
D = Doc(); d = D.d; R0 = C @ g['R']; p0 = g['pos'] @ C.T * KS
def local(R, p):
    lr, lp = R.copy(), p.copy()
    for j in range(J):
        if par[j] >= 0: k = par[j]; lr[:, j] = np.einsum('fba,fbc->fac', R[:, k], R[:, j]); lp[:, j] = np.einsum('fba,fb->fa', R[:, k], p[:, j] - p[:, k])
    return lr, lp
lr, lp = local(R0[None], p0[None])
for j in range(J):
    n = dict(name=names[j], translation=lp[0, j].tolist(), rotation=quat(lr[:, j])[0].tolist()); ch = [k for k in range(J) if par[k] == j]; d['nodes'].append(n)
    if ch: n['children'] = ch
ib = np.zeros((J, 4, 4)); ib[:, 3, 3] = 1; ib[:, :3, :3] = R0.transpose(0, 2, 1); ib[:, :3, 3] = -np.einsum('jba,jb->ja', R0, p0)
roots = [j for j in range(J) if par[j] < 0]; d['skins'] = [dict(name='GoblinRig', joints=list(range(J)), skeleton=roots[0], inverseBindMatrices=D.acc(ib.transpose(0, 2, 1).reshape(J, 16), 'MAT4'))]
def sets(names_, nf, bake, gf):
    uv = np.zeros((nf, 3, 2)); mat = np.full(nf, -1)
    for k, s in enumerate(names_): q = np.load(P / f'work/geo_{s}.npz'); i = q['fid']; assert np.abs(q['v'][q['f']] - bake[gf[i]]).max() < 1e-4, s; uv[i] = q['uv']; mat[i] = k
    assert (mat >= 0).all(); return uv, mat
def body(f, n):
    if maps is None: return D.prims(g['v'] * KS, f, n, np.concatenate([g['col'], g['col'][t]])[keep], g['w'])
    uv, mat = sets(('Body', 'Head'), len(g['f']), np.load(P / 'work/v_bake.npy'), g['f']); return D.painted(g['v'] * KS, f, n, np.concatenate([uv, uv[t][:, ::-1]])[keep], np.concatenate([mat, mat[t]])[keep], (('M246', 'm246'), ('M246Head', 'm246_head')), g['w'])
t = L['tri'] if not os.environ.get('NOLINE') else L['tri'][:0]; f = np.concatenate([g['f'], g['f'][t][:, ::-1]]); n = np.concatenate([g['cn'], -g['cn'][t][:, ::-1]]); gone = loose_pairs(g['f']); keep = ~np.isin(np.r_[np.arange(len(g['f'])), t], gone); print('loose pairs left out', gone); f, n = f[keep], n[keep]; d['meshes'].append(dict(name='M246', primitives=body(f, n)))
d['nodes'] += [dict(name='M246', mesh=0, skin=0), dict(name='GoblinRoot', children=[*roots, J])]; d['scenes'].append(dict(name='Scene', nodes=[J + 1])); d['animations'] = []
for clip in dict.fromkeys(k.split('|')[0] for k in c.files):
    R = np.einsum('ab,fjbc->fjac', C, c[clip + '|R']); p = c[clip + '|p'] @ C.T * KS; r, q = local(R, p); T = D.acc(np.arange(len(R)) / 30, 'SCALAR', mm=True); a = dict(name=clip, channels=[], samplers=[])
    for j in range(J):
        for path, val, typ in (('rotation', quat(r[:, j]), 'VEC4'), ('translation', q[:, j], 'VEC3')):
            if path == 'translation' and par[j] >= 0 and np.abs(val - lp[0, j]).max() < 2e-5: continue
            a['samplers'].append(dict(input=T, output=D.acc(val, typ), interpolation='LINEAR')); a['channels'].append(dict(sampler=len(a['samplers']) - 1, target=dict(node=j, path=path)))
    d['animations'].append(a)
D.write(out); print('triangles', len(f) - len(t), '+ lining', len(t), '=', len(f), 'clips', len(d['animations']))
C = np.eye(3)      # an attachment is drawn in the axes of its node, and ours are the project's: no turn to y-up here (the body's root carries it)
S = Doc(); S.d['meshes'].append(dict(name='Sword', primitives=S.prims(g['sv'] * KS, g['sf'], g['sw_n'], g['scol']) if maps is None else S.painted(g['sv'] * KS, g['sf'], g['sw_n'], *sets(('Sword',), len(g['sf']), g['sv'], g['sf']), (('M246Sword', 'm246_sword'),))));
if maps is not None and (P / 'work/sword_lods.npz').exists():
    z = np.load(P / 'work/sword_lods.npz')
    for k in (1, 2, 3): pr = S.painted(z[f'v{k}'] * KS, z[f'f{k}'], z[f'n{k}'], z[f'u{k}'], np.zeros(len(z[f'f{k}']), int), None); S.d['meshes'].append(dict(name=f'Sword_LOD{k}', primitives=pr))
    S.d['meshes'][0]['extras'] = dict(openyamm_lods=[1, 2, 3])
S.d['nodes'].append(dict(name='Sword', mesh=0)); S.d['scenes'].append(dict(name='Scene', nodes=[0])); S.write(out.with_name(out.stem + '_sword.glb')); print('sword', len(g['sf']))
