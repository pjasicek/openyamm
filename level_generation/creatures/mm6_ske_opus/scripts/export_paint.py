"""Paint, step 8: export_paint.py [out dir, default export]: the painted body (2 materials, 3 skins, every clip) -> mm6_ske.glb, the painted cutlass -> mm6_ske_sword_opus.glb, on the frozen UVs, plain glTF. Also work/tools/export/ske.glb and sword.glb
(joint names of the shared gates) and work/film/body_All.glb (body and cutlass in one file, for films)."""
import json, sys
import glbw, clips, rig, sets, cutlass
from rig import *
from export import full
M = P / 'work/maps'; V = ('ske_a', 'ske_b', 'ske_c'); RAMP = json.loads((M / 'ramps.json').read_text())
def tex(G, f):
    d = G.d; d.setdefault('images', []); d.setdefault('textures', []); d.setdefault('samplers', [dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)]); k = G.__dict__.setdefault('seen', {})
    if f not in k:
        b = (M / f).read_bytes(); G.b.extend(b'\0' * (-len(G.b) % 4)); d['bufferViews'].append(dict(buffer=0, byteOffset=len(G.b), byteLength=len(b))); G.b.extend(b); d['images'].append(dict(name=f[:-4], mimeType='image/png', bufferView=len(d['bufferViews']) - 1)); d['textures'].append(dict(source=len(d['images']) - 1, sampler=0)); k[f] = len(d['textures']) - 1
    return dict(index=k[f])
def skins(G, name, stem, ramps, glow=False):
    """three materials that differ in their ramps (and the strength of the eyes); returns the first"""
    first = len(G.d['materials'])
    for v in V:
        m = dict(name=f'{name}_{v[-1].upper()}', pbrMetallicRoughness=dict(metallicFactor=1, roughnessFactor=1, baseColorTexture=tex(G, f'{stem}_basecolor.png'), metallicRoughnessTexture=tex(G, f'{stem}_orm.png')), normalTexture=tex(G, f'{stem}_normal.png'), extras=dict(openyamm_specular_mask=True, openyamm_specular=1.0, openyamm_region_mask=tex(G, f'{stem}_mask.png'), openyamm_region_ramps=ramps[v]))
        if glow: m['emissiveTexture'] = tex(G, 'ske_head_glow.png'); m['emissiveFactor'] = RAMP['eyes'][v]
        G.d['materials'].append(m)
    G.d['extensionsUsed'] = ['KHR_materials_variants']; G.d['extensions'] = dict(KHR_materials_variants=dict(variants=[dict(name=v) for v in V])); return first
def prim(G, which, mat, axes, w=None, joints=None, T_=None, at0=None):
    q = np.load(P / f'work/frozen/geo_{which}.npz'); v, f, uv, n = q['v'], q['f'], q['uv'].reshape(-1, 2) * [1, -1] + [0, 1], q['n'].reshape(-1, 3); key, inv = np.unique(np.c_[f.ravel(), n.round(4), uv.round(6)], axis=0, return_inverse=True); i = key[:, 0].astype(int); n = key[:, 1:4] / np.linalg.norm(key[:, 1:4], axis=1)[:, None]; x = v[i]
    if T_ is not None: x, n = x @ T_.T + at0, n @ T_.T
    at = dict(POSITION=G.acc(x @ axes.T, 'VEC3', mm=True), NORMAL=G.acc(n @ axes.T, 'VEC3'), TEXCOORD_0=G.acc(key[:, 4:], 'VEC2'))
    if w is not None: W = w[i]; z = np.argsort(-W, 1)[:, :4]; y = np.take_along_axis(W, z, 1); z = np.where(y > 0, z, 0); y /= y.sum(1, keepdims=True); at.update(JOINTS_0=G.acc(z, 'VEC4', '|u1'), WEIGHTS_0=G.acc(y, 'VEC4'))
    print(which, len(f), 'triangles', len(i), 'vertices'); return dict(attributes=at, indices=G.acc(inv.reshape(-1), 'SCALAR', '<u4'), material=mat, extensions=dict(KHR_materials_variants=dict(mappings=[dict(material=mat + k, variants=[k]) for k in range(3)])))
def write(c, f, gate=False, sword=False):
    fz = np.load(P / 'work/frozen/body.npz'); assert list(fz['names'].astype(str)) == list(J) and np.allclose(fz['jx'], JX), 'the joints are not the frozen ones'
    m = dict(Hips='B_Pelvis', Spine2='B_Chest', Neck='B_Neck', Head='B_Head', Jaw='B_Jaw')
    for S in ('Left', 'Right'): m.update({S + a: f'B_{S[0]}_{b}' for a, b in dict(Shoulder='Clavicle', Arm='UpperArm', ForeArm='Forearm', Hand='Hand', UpLeg='Thigh', Leg='Calf', Foot='Foot', ToeBase='Toe').items()})
    N = [n if n == 'Sword' else m.get(n, 'B_' + n) if gate else 'mixamorig:' + n for n in J]; G = glbw.Glb('OpenYAMM mm6_ske_opus'); G.rig(N, JP, bindR(), JX, c)
    a, b = skins(G, 'Ske', 'ske', RAMP['bone']), skins(G, 'SkeHead', 'ske_head', RAMP['bone'], True); pr = [prim(G, 'Body', a, glbw.C, fz['w']), prim(G, 'Head', b, glbw.C, fz['w'])]
    if sword: s = skins(G, 'SkeSword', 'ske_sword', RAMP['copper']); w = np.zeros((9999, len(J))); w[:, JI['Sword']] = 1; pr.append(prim(G, 'Sword', s, glbw.C, w, None, T.SW0, JX[JI['Sword']]))
    G.d['meshes'].append(dict(name='Skeleton', primitives=pr)); G.d['nodes'].append(dict(name='Skeleton', mesh=0, skin=0)); G.d['scenes'][0]['nodes'].append(len(G.d['nodes']) - 1); f.parent.mkdir(parents=True, exist_ok=True); G.save(f)
if __name__ == '__main__':
    O = P / sys.argv[1] if len(sys.argv) > 1 else P / 'export'; c = {k: full(k, q) for k, q in clips.clips().items()}; write(c, O / 'mm6_ske.glb'); write(c, P / 'work/tools/export/ske.glb', True); write(c, P / 'work/film/body_All.glb', True, True)
    for f in (O / 'mm6_ske_sword_opus.glb', P / 'work/tools/export/sword.glb'):
        G = glbw.Glb('OpenYAMM mm6_ske_opus cutlass'); s = skins(G, 'SkeSword', 'ske_sword', RAMP['copper']); G.d['meshes'].append(dict(name='Sword', primitives=[prim(G, 'Sword', s, np.eye(3))])); G.d['nodes'].append(dict(name='Sword', mesh=0)); G.d['scenes'][0]['nodes'].append(0); G.save(f)
