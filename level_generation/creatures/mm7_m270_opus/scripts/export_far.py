"""export_far.py [out dir, default export]: hangs the far levels (work/reduce) onto the files of export.py: openyamm_lods (LOD1 to LOD3, each one mesh with its own small textures and all three tiers) and, for the body, openyamm_shadow_lods (four light copies for
the shadow map). LOD0, skeleton, clips and LOD0's textures are not touched: everything is added behind them (checked at the end). alone: only work/reduce/glb/lod<n>.glb, every far level alone on the full rig, for the gates. Run with claude_shared/gltf_venv."""
import json, struct, sys
import numpy as np
from pathlib import Path
P = Path(__file__).resolve().parents[1]; O = P / 'work/reduce'; V = ('m270_a', 'm270_b', 'm270_c'); RAMP = json.loads((P / 'work/maps/ramps.json').read_text())['ramps']; GLOW = json.loads((P / 'scripts/tune.json').read_text())['crystal_glow']['colour']; C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)
class Glb:
    def __init__(s, f): b = Path(f).read_bytes(); n = struct.unpack('<I', b[12:16])[0]; s.d = json.loads(b[20:20 + n]); s.b = bytearray(b[28 + n:][:s.d['buffers'][0]['byteLength']]); s.seen = {}
    def view(s, x): s.b.extend(b'\0' * (-len(s.b) % 4)); s.d['bufferViews'].append(dict(buffer=0, byteOffset=len(s.b), byteLength=len(x))); s.b.extend(x); return len(s.d['bufferViews']) - 1
    def acc(s, a, typ, comp='f4', mm=False):
        a = np.ascontiguousarray(a, comp); assert np.isfinite(a).all(), 'invalid number in ' + typ; d = dict(bufferView=s.view(a.tobytes()), componentType={'f4': 5126, 'u2': 5123, 'u1': 5121}[comp], count=len(a), type=typ)
        if mm: d.update(min=a.min(0).tolist(), max=a.max(0).tolist())
        s.d['accessors'].append(d); return len(s.d['accessors']) - 1
    def tex(s, f):
        if f not in s.seen: s.d['images'].append(dict(name='m270_far_' + f[:-4], mimeType='image/png', bufferView=s.view((O / 'maps' / f).read_bytes()))); s.d['textures'].append(dict(source=len(s.d['images']) - 1, sampler=0)); s.seen[f] = len(s.d['textures']) - 1
        return dict(index=s.seen[f])
    def save(s, f): s.b.extend(b'\0' * (-len(s.b) % 4)); s.d['buffers'] = [dict(byteLength=len(s.b))]; j = json.dumps(s.d, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); t = Path(f).with_suffix('.new'); t.write_bytes(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(s.b)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(s.b), 0x004E4942) + s.b); t.replace(f)
def skins(G, name, l, body):
    """materials of one level: the body one per tier, the staff one"""
    first = len(G.d['materials'])
    for v in V if body else ('',):
        m = dict(name=f'{name}{"_" + v[-1].upper() if v else ""}_LOD{l[-1]}', pbrMetallicRoughness=dict(metallicFactor=1, roughnessFactor=1, baseColorTexture=G.tex(f'{l}_basecolor.png'), metallicRoughnessTexture=G.tex(f'{l}_orm.png')), emissiveTexture=G.tex(f'{l}_glow.png'), emissiveFactor=[1, 1, 1] if body else GLOW, extras=dict(openyamm_specular_mask=True, openyamm_specular=1.0))
        if body: m['extras'].update(openyamm_region_mask=G.tex(f'{l}_mask.png'), openyamm_region_ramps=RAMP[v]); m['doubleSided'] = True
        if (O / f'maps/{l}_normal.png').exists(): m['normalTexture'] = G.tex(f'{l}_normal.png')
        G.d['materials'].append(m)
    return first
def mesh(G, l, mat, skin, name, paint=True):
    z = np.load(O / f'geo_{l}.npz'); f, n = z['f'], z['n'].reshape(-1, 3); uv = np.load(O / f'uv_{l}.npz')['uv'].reshape(-1, 2) * [1, -1] + [0, 1] if paint else np.zeros((len(n), 2)); key, inv = np.unique(np.c_[f.ravel(), n.round(4), uv.round(6)] * ([1] * 6 if paint else [1, 0, 0, 0, 0, 0]), axis=0, return_inverse=True); i = key[:, 0].astype(int); nn = key[:, 1:4] / np.linalg.norm(key[:, 1:4], axis=1)[:, None] if paint else None          # a shadow copy: one vertex per place, no normal, no UV (the shadow pass reads neither)
    at = dict(POSITION=G.acc(z['v'][i] @ C.T, 'VEC3', mm=True)); at.update(dict(NORMAL=G.acc(nn @ C.T, 'VEC3'), TEXCOORD_0=G.acc(key[:, 4:], 'VEC2')) if paint else {})
    if skin: W = z['w'][i]; q = np.argsort(-W, 1)[:, :4]; y = np.take_along_axis(W, q, 1); y[y < .004] = 0; q = np.where(y > 0, q, 0); y /= y.sum(1, keepdims=True); at.update(JOINTS_0=G.acc(q, 'VEC4', 'u1'), WEIGHTS_0=G.acc(y, 'VEC4'))
    p = dict(attributes=at, indices=G.acc(inv.reshape(-1), 'SCALAR', 'u2'), material=mat)
    if paint and skin: p['extensions'] = dict(KHR_materials_variants=dict(mappings=[dict(material=mat + k, variants=[k]) for k in range(3)]))
    G.d['meshes'].append(dict(name=name, primitives=[p])); print(name, len(f), 'triangles', len(i), 'vertices'); return len(G.d['meshes']) - 1
def body(G):
    lods = [mesh(G, str(l), skins(G, 'Lich', str(l), True), True, f'Lich_LOD{l}') for l in (1, 2, 3)]; mat = len(G.d['materials']); G.d['materials'].append(dict(name='Lich_Shadow', doubleSided=True, pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=1)))
    G.d['meshes'][0]['extras'] = dict(openyamm_lods=lods, openyamm_shadow_lods=[mesh(G, f's{l}', mat, True, f'Lich{"" if not l else f"_LOD{l}"}_Shadow', False) for l in range(4)])
def staff(G): G.d['meshes'][0]['extras'] = dict(openyamm_lods=[mesh(G, f'w{l}', skins(G, 'LichStaff', f'w{l}', False), False, f'LichStaff_LOD{l}') for l in (1, 2, 3)])
def same(a, b, name):
    """everything the old file holds is still there, byte for byte"""
    assert bytes(b.b[:len(a.b) // 4 * 4]) == bytes(a.b[:len(a.b) // 4 * 4]), name
    for k in ('nodes', 'skins', 'animations', 'scenes', 'accessors', 'bufferViews', 'images', 'textures', 'materials'): x = a.d.get(k, []); assert b.d.get(k, [])[:len(x)] == x, (name, k)
    x = json.loads(json.dumps(b.d['meshes'][0])); x.pop('extras'); assert x == a.d['meshes'][0], name; print(name, 'LOD0, skeleton, clips and textures as before')
if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if x != 'alone']; E = P / (a[0] if a else 'export')
    if 'alone' in sys.argv:
        (O / 'glb').mkdir(exist_ok=True)
        for l in ('1', '2', '3', 's0', 's1', 's2', 's3'):
            G = Glb(E / 'mm7_m270.glb'); G.d['meshes'] = G.d['meshes'][:1]; s = l[0] == 's'; mat = len(G.d['materials']); (G.d['materials'].append(dict(name='Shadow', doubleSided=True)) if s else skins(G, 'Lich', l, True)); k = mesh(G, l, mat, True, 'Lich', not s); G.d['meshes'][0] = G.d['meshes'].pop(k); G.save(O / f'glb/lod{l}.glb')
    else:
        for f, g in ((E / 'mm7_m270.glb', body), (E / 'mm7_m270_staff_opus.glb', staff)): A = Glb(f); G = Glb(f); assert 'extras' not in G.d['meshes'][0], f'{f} already has far levels: run export.py first'; g(G); G.save(f); same(A, Glb(f), f.name); print(f, f.stat().st_size)
