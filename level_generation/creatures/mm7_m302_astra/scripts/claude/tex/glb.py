"""glb.py [out]: near level with the painted atlases: rig, weights and clips are taken unchanged from export/mm7_m302_c.glb, only the surface primitives are new. Body and head materials, nine looks as
KHR_materials_variants over one mask each. Also the club as <out stem>_club.glb (skinless, one material)."""
import json, sys
from pathlib import Path
import numpy as np
D = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(D), str(D.parent)]
from glblib import Glb
P = Path(__file__).resolve().parents[3]; WD = P / 'work/tex'; M = WD / 'maps'; out = Path(sys.argv[1]) if len(sys.argv) > 1 else P / 'export/mm7_m302_p.glb'
C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); LOOKS = ['m302_' + l + str(k) for l in 'abc' for k in (1, 2, 3)]
def image(g, f): d = g.d; b = (M / f).read_bytes(); g.B.extend(bytes(-len(g.B) % 4)); d.setdefault('bufferViews', []).append(dict(buffer=0, byteOffset=len(g.B), byteLength=len(b))); g.B.extend(b); d.setdefault('images', []).append(dict(name=f[:-4], mimeType='image/png', bufferView=len(d['bufferViews']) - 1)); d.setdefault('textures', []).append(dict(source=len(d['images']) - 1, sampler=0)); return dict(index=len(d['textures']) - 1)
def surface(g, q, W=None):
    n = q['n'].reshape(-1, 3); uv = q['uv'].reshape(-1, 2) * [1, -1] + [0, 1]; key, first, inv = np.unique(np.c_[q['ri'].ravel(), np.round(n, 4), np.round(uv, 6)], axis=0, return_index=True, return_inverse=True); vi = q['ri'].ravel()[first]; n = n[first] / np.linalg.norm(n[first], axis=1)[:, None]
    a = dict(POSITION=g.add(q['v'][vi] @ C.T, 'VEC3', mm=True), NORMAL=g.add(n @ C.T, 'VEC3'), TEXCOORD_0=g.add(uv[first], 'VEC2'))
    if W is not None: j, w = W[0][vi], W[1][vi]; a.update(JOINTS_0=g.add(j, 'VEC4', 5123), WEIGHTS_0=g.add(w, 'VEC4'))
    return dict(attributes=a, indices=g.add(inv.reshape(-1), 'SCALAR', 5123)), vi
def one_mass(q):
    """the locks take most of their shading direction from the whole beard: lit one by one they looked like sticks"""
    names_ = [str(x) for x in np.load(WD / 'frozen/rig.npz')['parts']]; k = np.isin(q['part'], [i for i, n in enumerate(names_) if n == 'Locks']); X, n = q['v'][q['f'][k]], q['n'][k]; e = np.stack([X[..., 0] / .10 ** 2, (X[..., 1] + .10) / .09 ** 2, np.zeros(X.shape[:2]) + 1.5], -1); e /= np.linalg.norm(e, axis=-1, keepdims=True)
    w = .92 * np.clip((n * e).sum(-1, keepdims=True) * 2.5 + 1.1, 0, 1); m = n * (1 - w) + e * w; q['n'] = q['n'].copy(); q['n'][k] = m / np.linalg.norm(m, axis=-1, keepdims=True); return q
def one_seat(q):
    """trouser legs and seat are three pieces: at the join they take the shading direction of one round seat, so that no edge shows"""
    names_ = [str(x) for x in np.load(WD / 'frozen/rig.npz')['parts']]; pn = np.array(names_)[q['part']]; seat = pn == 'Seat'; k = seat | (pn == 'Leg.L') | (pn == 'Leg.R'); X, n = q['v'][q['f'][k]], q['n'][k]; sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
    e = np.stack([X[..., 0] / .185 ** 2, X[..., 1] / .125 ** 2, 0 * X[..., 0] - 1.2], -1); e /= np.linalg.norm(e, axis=-1, keepdims=True); w = sm(.485, .555, X[..., 2]) * (1 - sm(.075, .135, abs(X[..., 0]))); w = np.where(seat[k][:, None], sm(.47, .53, X[..., 2]), w)[..., None]; m = n * (1 - w) + e * w; q['n'] = q['n'].copy(); q['n'][k] = m / np.linalg.norm(m, axis=-1, keepdims=True); return q
def maps(g, stem): return dict(pbrMetallicRoughness=dict(baseColorTexture=image(g, f'{stem}_base.png'), metallicRoughnessTexture=image(g, f'{stem}_orm.png'), metallicFactor=0), normalTexture=image(g, f'{stem}_normal.png'))
EX = dict(openyamm_specular_mask=True, openyamm_specular=1.0)
g = Glb(Path(__import__('os').environ.get('GREY', P / 'export/mm7_m302_c.glb'))); d = g.d; old = d['meshes'][0]['primitives']
a = np.load(P / 'work/claude/shape.npz', allow_pickle=True); names = list(a['bones'].item()); assert names == [d['nodes'][j]['name'] for j in d['skins'][0]['joints']]; ix = {k: i for i, k in enumerate(names)}; J = np.zeros((len(a['v']), 4), 'u2'); Wt = np.zeros((len(a['v']), 4))
for i, x in enumerate(a['w']):
    for t, (k, y) in enumerate(x.items()): J[i, t] = ix[k]; Wt[i, t] = y
# drop the clay surface: animation, skin and node data move together to the front of a new buffer
keep = {}; B = bytearray(); acc, views = [], []
def move(i):
    if i not in keep:
        x = dict(d['accessors'][i]); v = d['bufferViews'][x['bufferView']]; B.extend(bytes(-len(B) % 4)); o = v.get('byteOffset', 0); views.append(dict(buffer=0, byteOffset=len(B), byteLength=v['byteLength'])); B.extend(g.B[o:o + v['byteLength']]); x['bufferView'] = len(views) - 1; acc.append(x); keep[i] = len(acc) - 1
    return keep[i]
for s in d['skins']: s['inverseBindMatrices'] = move(s['inverseBindMatrices'])
for an in d['animations']:
    for s in an['samplers']: s['input'], s['output'] = move(s['input']), move(s['output'])
g.B = B; d['accessors'], d['bufferViews'] = acc, views; d['samplers'] = [dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)]; d['materials'] = []; prims = []; R = json.loads((M / 'ramps.json').read_text()); tags = []
fz = np.load(WD / 'frozen/rig.npz'); assert np.abs(fz['v'][:len(a['v'])] @ C.T - a['v'] * .001).max() < 1e-6, 'frozen mesh and rig differ'
for which, stem in (('Body', 'm302_body'), ('Head', 'm302_head')):
    q = dict(np.load(WD / f'frozen/geo_{which}.npz')); q = one_mass(q) if which == 'Head' else one_seat(q); p, vi = surface(g, q, (J, Wt)); n = len(vi); tags.append(a['tags'].astype(str)[vi]); m0 = maps(g, stem); mk = image(g, f'{stem}_mask.png'); k = len(d['materials'])
    for l in LOOKS: d['materials'].append(dict(name=f'{stem[5:]}_{l}', **json.loads(json.dumps(m0)), extras=dict(openyamm_region_ramps=R[l], openyamm_region_mask=mk, **EX)))
    p['material'] = k; p['extensions'] = dict(KHR_materials_variants=dict(mappings=[dict(material=k + i, variants=[i]) for i in range(9)])); prims.append(p); print(which, len(q['f']), 'triangles', n, 'vertices')
d['meshes'] = [dict(name='Dwarf', primitives=prims)]; LD = P / 'work/claude/lod'; FAR = not __import__('os').environ.get('NEAR') and (LD / 'uv_3.npy').exists()
def far_geo(name, uvf=None):
    l = np.load(LD / f'{name}.npz'); f = l['f']; back = np.linalg.inv(C.T); q = dict(v=l['v'] * .001 @ back, ri=f, f=f, n=l['n'] @ back, uv=(np.load(LD / uvf) if uvf else np.zeros((len(f), 3, 2))) * [1, -1] + [0, 1]); w = l['w'] if 'w' in l.files else None
    if w is None: return q, None
    o = np.argsort(-w, 1)[:, :4]; x = np.take_along_axis(w, o, 1); return q, (np.where(x > 0, o, 0).astype('u2'), x / x.sum(1, keepdims=True))
if FAR:
    varm = lambda k: dict(KHR_materials_variants=dict(mappings=[dict(material=k + i, variants=[i]) for i in range(9)]))
    for i in (1, 2, 3):
        q, jw = far_geo(f'lod{i}', f'uv_{i}.npy'); ln = LD / f'line_{i}.npy'
        if not __import__('os').environ.get('NOLINE') and ln.exists(): k = np.load(ln); q.update(ri=np.vstack([q['ri'], q['ri'][k][:, ::-1]]), f=np.vstack([q['f'], q['f'][k][:, ::-1]]), n=np.concatenate([q['n'], -q['n'][k][:, ::-1]]), uv=np.concatenate([q['uv'], q['uv'][k][:, ::-1]]))      # lining where a rim shows the inside (far_line.py)
        p, vi = surface(g, q, jw); m0 = maps(g, f'm302_far{i}'); mk = image(g, f'm302_far{i}_mask.png'); k = len(d['materials']); [d['materials'].append(dict(name=f'far{i}_{l}', **json.loads(json.dumps(m0)), extras=dict(openyamm_region_ramps=R[l], openyamm_region_mask=mk, **EX))) for l in LOOKS]; p['material'] = k; p['extensions'] = varm(k); d['meshes'].append(dict(name=f'Dwarf_LOD{i}', primitives=[p])); print('far', i, len(q['f']), 'triangles', len(vi), 'vertices')
    for i in range(4): q, jw = far_geo(f'shadow{i}'); q['n'] = np.zeros_like(q['n']) + [0, 0, 1]; p, vi = surface(g, q, jw); p['attributes'] = {k: x for k, x in p['attributes'].items() if k not in ('NORMAL', 'TEXCOORD_0')}; p['material'] = 0; d['meshes'].append(dict(name=['Dwarf_Shadow', 'Dwarf_LOD1_Shadow', 'Dwarf_LOD2_Shadow', 'Dwarf_LOD3_Shadow'][i], primitives=[p])); print('shadow', i, len(q['f']), 'triangles', len(vi), 'vertices')
    d['meshes'][0]['extras'] = dict(openyamm_lods=[1, 2, 3], openyamm_shadow_lods=[4, 5, 6, 7])
d['extensionsUsed'] = ['KHR_materials_variants']; d['extensions'] = dict(KHR_materials_variants=dict(variants=[dict(name=l) for l in LOOKS])); g.write(out); np.save(str(out) + '.tags.npy', np.concatenate(tags)); print('WROTE', out, out.stat().st_size)
b = Glb.__new__(Glb); b.B = bytearray(); b.d = dict(asset=d['asset'], scene=0, scenes=[dict(nodes=[0])], nodes=[dict(name='Sword', mesh=0)], buffers=[{}], accessors=[], bufferViews=[], samplers=d['samplers'], materials=[]); q = dict(np.load(WD / 'frozen/geo_Club.npz')); p, n = surface(b, q); b.d['materials'] = [dict(name='Club_A', **maps(b, 'm302_club'), extras=EX)]; p['material'] = 0; p['extensions'] = dict(KHR_materials_variants=dict(mappings=[dict(material=0, variants=list(range(9)))])); b.d['extensionsUsed'] = d['extensionsUsed']; b.d['extensions'] = d['extensions']; b.d['meshes'] = [dict(name='Sword', primitives=[p])]
if FAR:
    b.d['materials'].append(dict(name='Club_Far', **maps(b, 'm302_clubfar'), extras=EX)); u_ = np.load(LD / 'uv_club.npy'); at = 0
    for i in (1, 2, 3): x, _ = far_geo(f'club{i}'); m = len(x['f']); x['uv'] = u_[at:at + m] * [1, -1] + [0, 1]; at += m; p_, _ = surface(b, x); p_['material'] = 1; p_['extensions'] = dict(KHR_materials_variants=dict(mappings=[dict(material=1, variants=list(range(9)))])); b.d['meshes'].append(dict(name=f'Sword_LOD{i}', primitives=[p_])); print('club', i, m)
    b.d['meshes'][0]['extras'] = dict(openyamm_lods=[1, 2, 3])
o = out.with_name(out.stem + '_club.glb') if out.stem.endswith('_p') is False else out.with_name('mm7_m302_club_p.glb'); b.write(o); print('WROTE', o, len(q['f']), 'triangles', o.stat().st_size)
