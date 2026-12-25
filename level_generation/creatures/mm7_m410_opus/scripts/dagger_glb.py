"""dagger_glb.py: export/mm7_m410_dagger_opus.glb: the dagger in the frame of its joint (blade along +y) with three smaller levels (qem.py) and the tiers as variants of one look, single-sided. The model hangs it on two joints."""
import json, os, struct, subprocess, sys; from pathlib import Path; import numpy as np
P = Path(__file__).resolve().parents[1]; TR = ['m410_a', 'm410_b', 'm410_c']; targets = [int(x) for x in os.environ.get('DAG_SET', '150,76,40').split(',')]
q = np.load(P / 'work/frozen/geo_Dagger.npz'); back = lambda a: np.c_[a[:, 0], a[:, 2], -a[:, 1]]; v = back(q['v'][q['f'].ravel()]); n = back(q['n'].reshape(-1, 3)); n = n / np.linalg.norm(n, axis=1)[:, None]; uv = q['uv'].reshape(-1, 2) * [1, -1] + [0, 1]; key, inv = np.unique(np.c_[v.round(6), n.round(3), uv.round(6)], axis=0, return_inverse=True); V, N, U, F = key[:, :3], key[:, 3:6] / np.linalg.norm(key[:, 3:6], axis=1)[:, None], key[:, 6:], inv.reshape(-1, 3)
d0 = np.load(P / 'work/frozen/dagger.npz'); assert np.abs(np.sort(d0['v'], 0) - np.sort(back(q['v']), 0)).max() < 1e-6, 'frame'
def write(path, levels, maps=True, dummy=False):
    bn = bytearray(); bv, ac, ms = [], [], []
    def view(b): bn.extend(b'\0' * (-len(bn) % 4)); bv.append(dict(buffer=0, byteOffset=len(bn), byteLength=len(b))); bn.extend(b); return len(bv) - 1
    def acc(a, t, c='f4', mm=False):
        a = np.ascontiguousarray(a, c); d = dict(bufferView=view(a.tobytes()), componentType={'f4': 5126, 'u2': 5123, 'u1': 5121}[c], count=len(a), type=t)
        if mm: d.update(min=a.min(0).tolist(), max=a.max(0).tolist())
        ac.append(d); return len(ac) - 1
    for l, f in enumerate(levels):
        u, i = np.unique(f, return_inverse=True); at = dict(POSITION=acc(V[u], 'VEC3', mm=True), NORMAL=acc(N[u], 'VEC3'), TEXCOORD_0=acc(U[u], 'VEC2'))
        if dummy: at.update(JOINTS_0=acc(np.zeros((len(u), 4)), 'VEC4', 'u1'), WEIGHTS_0=acc(np.tile([1, 0, 0, 0], (len(u), 1)), 'VEC4'))
        p = dict(attributes=at, indices=acc(i.reshape(-1), 'SCALAR', 'u2'))
        if maps: p.update(material=0, extensions=dict(KHR_materials_variants=dict(mappings=[dict(material=k, variants=[k]) for k in range(3)])))
        ms.append(dict(name='Dagger' + (f'_LOD{l}' if l else ''), primitives=[p]))
    if len(levels) > 1: ms[0]['extras'] = dict(openyamm_lods=list(range(1, len(levels))))
    d = dict(asset=dict(version='2.0', generator='OpenYAMM mm7_m410_opus'), scene=0, scenes=[dict(nodes=[0])], nodes=[dict(name='Dagger', mesh=0)], meshes=ms, bufferViews=bv, accessors=ac)
    if dummy: d['animations'] = []
    if maps:
        im = [dict(bufferView=view((P / f'work/maps/m410_dagger_{x}.png').read_bytes()), mimeType='image/png', name=f'm410_dagger_{x}') for x in ('basecolor', 'orm', 'normal')]
        d.update(images=im, samplers=[dict(magFilter=9729, minFilter=9987, wrapS=33071, wrapT=33071)], textures=[dict(source=i, sampler=0) for i in range(3)], materials=[dict(name=f'M410Dagger_{x}', doubleSided=False, normalTexture=dict(index=2), pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=1, baseColorTexture=dict(index=0), metallicRoughnessTexture=dict(index=1)), extras=dict(openyamm_specular=1.0, openyamm_specular_mask=True)) for x in 'ABC'], extensionsUsed=['KHR_materials_variants'], extensions=dict(KHR_materials_variants=dict(variants=[dict(name=x) for x in TR])))
    bn.extend(b'\0' * (-len(bn) % 4)); d['buffers'] = [dict(byteLength=len(bn))]; j = json.dumps(d, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); Path(path).write_bytes(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(bn)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(bn), 0x004E4942) + bn)
W = Path(os.environ.get('LOD_DIR', P / 'work/lod')); W.mkdir(exist_ok=True); t_ = W / 'dagger'; c = V[F].mean(1); w = np.where(c[:, 1] > .08, 2., 1.); z = np.zeros(len(F), bool); np.savez(f'{t_}.npz', w=w, lock=z, drop=z, free=z); write(f'{t_}.glb', [F], False, True)
subprocess.run([sys.executable, '-W', 'ignore', '-B', str(P / 'scripts/qem.py'), f'{t_}.glb', 'Dagger', f'{t_}_tris.npz', ','.join(map(str, targets)), '--weights', f'{t_}.npz', '--flip', '.1', '--wuv', '.1'], check=True); t = np.load(f'{t_}_tris.npz'); L = [F] + [t[f'tris_{x}'][:, 1:4] for x in targets]; out = Path(os.environ.get('DAG_OUT', P / 'export/mm7_m410_dagger_opus.glb')); write(out, L)
side = lambda f, a: (lambda c: np.maximum(c[:, a], 0).sum() / 2)(np.cross(V[f][:, 1] - V[f][:, 0], V[f][:, 2] - V[f][:, 0]))
for l, f in enumerate(L): print('Dagger', f'LOD{l}', len(f), 'flat side %.3f, edge side %.3f' % (side(f, 2) / side(F, 2), side(f, 0) / side(F, 0)), 'y', V[np.unique(f)][:, 1].min().round(3), V[np.unique(f)][:, 1].max().round(3))
print(out, out.stat().st_size)
