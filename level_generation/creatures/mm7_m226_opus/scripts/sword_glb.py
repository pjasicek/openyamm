"""sword_glb.py: work/geo_Sword.npz + work/maps/m226_sword_*.png -> export/mm7_m226_sword_opus.glb: node Sword, three smaller LODs (qem.py: every corner a vertex of LOD0), the tier variants m226_a/b/c, single-sided.
Same attachment frame as the installed mm7_m226_sword.glb (blade along +y, edge towards +x, origin in the grip). Prints the drawn area of the flat side per LOD."""
import json, os, struct, subprocess, sys; from pathlib import Path; import numpy as np
P = Path(__file__).resolve().parents[1]; LW = Path(os.environ.get('LODW', P / 'work/lod')); LW.mkdir(parents=True, exist_ok=True); q = np.load(P / 'work/frozen/geo_Sword.npz'); idx = q['f'].ravel(); v = q['v'][idx]; n = q['n'].reshape(-1, 3); n = n / np.linalg.norm(n, axis=1)[:, None]; uv = q['uv'].reshape(-1, 2) * [1, -1] + [0, 1]; TR = ['m226_a', 'm226_b', 'm226_c']; T = [int(x) for x in (sys.argv[1] if len(sys.argv) > 1 else '280,120,48').split(',')]
v = np.c_[v[:, 0], v[:, 2], -v[:, 1]]; n = np.c_[n[:, 0], n[:, 2], -n[:, 1]]; key, inv = np.unique(np.c_[v.round(6), n.round(3), uv.round(6)], axis=0, return_inverse=True); V, N, U, F = key[:, :3], key[:, 3:6] / np.linalg.norm(key[:, 3:6], axis=1)[:, None], key[:, 6:], inv.reshape(-1, 3)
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
        ms.append(dict(name='Sword' + (f'_LOD{l}' if l else ''), primitives=[p]))
    if len(levels) > 1: ms[0]['extras'] = dict(openyamm_lods=list(range(1, len(levels))))
    d = dict(asset=dict(version='2.0', generator='OpenYAMM mm7_m226_opus'), scene=0, scenes=[dict(nodes=[0])], nodes=[dict(name='Sword', mesh=0)], meshes=ms, bufferViews=bv, accessors=ac)
    if dummy: d['animations'] = []
    if maps:
        im = [dict(bufferView=view((P / f'work/maps/m226_sword_{x}.png').read_bytes()), mimeType='image/png', name=f'm226_sword_opus_{x}') for x in ('basecolor', 'orm', 'normal')]
        d.update(images=im, samplers=[dict(magFilter=9729, minFilter=9987, wrapS=33071, wrapT=33071)], textures=[dict(source=i, sampler=0) for i in range(3)], materials=[dict(name=f'Falchion_{x}', doubleSided=False, normalTexture=dict(index=2), pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=1, baseColorTexture=dict(index=0), metallicRoughnessTexture=dict(index=1)), extras=dict(openyamm_specular=1.0, openyamm_specular_mask=True)) for x in 'ABC'], extensionsUsed=['KHR_materials_variants'], extensions=dict(KHR_materials_variants=dict(variants=[dict(name=x) for x in TR])))
    bn.extend(b'\0' * (-len(bn) % 4)); d['buffers'] = [dict(byteLength=len(bn))]; j = json.dumps(d, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); Path(path).write_bytes(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(bn)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(bn), 0x004E4942) + bn)
w = np.ones(len(F)); c = V[F].mean(1); w[c[:, 1] > .1] = 1.5; z = np.zeros(len(F), bool); lk = (c[:, 1] > float(os.environ.get('SWTIP', 9))) | (c[:, 1] < -float(os.environ.get('SWEND', 9))); print('locked', int(lk.sum())); np.savez(LW / 'sw.npz', w=w, lock=lk, drop=z, free=z); write(LW / 'sw.glb', [F], False, True)
subprocess.run([sys.executable, '-B', str(P / 'scripts/qem.py'), str(LW / 'sw.glb'), 'Sword', str(LW / 'sw_tris.npz'), ','.join(map(str, T)), '--weights', str(LW / 'sw.npz')], check=True); t = np.load(LW / 'sw_tris.npz')
L = [F] + [t[f'tris_{x}'][:, 1:4] for x in T]; out = Path(os.environ.get('LODOUT', P / 'export')) / 'mm7_m226_sword_opus.glb'; write(out, L)
side = lambda f, a: (lambda c: np.maximum(c[:, a], 0).sum() / 2)(np.cross(V[f][:, 1] - V[f][:, 0], V[f][:, 2] - V[f][:, 0])); b = lambda f: f[V[f][:, :, 1].mean(1) > .08]; vol = lambda f: np.einsum('ij,ij->i', V[f][:, 0], np.cross(V[f][:, 1], V[f][:, 2])).sum() / 6e-6
for l, f in enumerate(L): print(f'LOD{l}', len(f), 'triangles; blade flat side %.3f of LOD0, edge side %.3f; volume cm3 %.0f; normals against faces' % (side(b(f), 2) / side(b(F), 2), side(b(f), 0) / side(b(F), 0), vol(f)), int(((N[f].sum(1) * np.cross(V[f][:, 1] - V[f][:, 0], V[f][:, 2] - V[f][:, 0])).sum(1) <= 0).sum()), 'y', V[np.unique(f)][:, 1].min().round(3), V[np.unique(f)][:, 1].max().round(3))
print(out, out.stat().st_size)
