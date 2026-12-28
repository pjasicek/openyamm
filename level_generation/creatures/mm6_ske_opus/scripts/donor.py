"""Samples motion donors at 30 fps as world matrices (Blender axes, z up) -> work/donor/<key>.npz. Which files: work/donors.json (never tracked).
GLB: donor.py <key ...>  with claude_shared/gltf_venv (monotone cubic curves through the keys).
FBX: blender -b --factory-startup -P donor.py -- <key ...>   (Blender's own import)."""
import json, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; R = P.parents[2]; D = json.loads((P / 'work/donors.json').read_text()); O = P / 'work/donor'; O.mkdir(exist_ok=True)
def rot(q):
    x, y, z, w = np.moveaxis(np.asarray(q, float), -1, 0)
    return np.stack([np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], -1), np.stack([2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], -1), np.stack([2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], -1)], -2)
def save(key, names, bR, bp, clips):
    out = dict(names=np.array(names), bind_R=bR, bind_p=bp)
    for n, (r, p) in clips.items(): out[n + '|R'] = r; out[n + '|p'] = p
    np.savez_compressed(O / f'{key}.npz', **out); print('DONOR', key, len(names), 'joints', {n: round((len(r) - 1) / 30, 2) for n, (r, p) in clips.items()})
def glb(key):
    from pygltflib import GLTF2
    from scipy.interpolate import PchipInterpolator
    g = GLTF2().load(str(R / D[key]['file'])); N = g.nodes; par = {c: i for i, n in enumerate(N) for c in n.children or []}; C = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0.]]); b = g.binary_blob()
    def read(i):
        a = g.accessors[i]; v = g.bufferViews[a.bufferView]; k = dict(SCALAR=1, VEC3=3, VEC4=4, MAT4=16)[a.type]; t = np.dtype({5126: '<f4', 5123: '<u2', 5122: '<i2', 5121: 'u1', 5120: 'i1'}[a.componentType])
        x = np.ndarray((a.count, k), t, b, (v.byteOffset or 0) + (a.byteOffset or 0), (v.byteStride or t.itemsize * k, t.itemsize)).astype(float); return x / {5122: 32767, 5123: 65535, 5121: 255, 5120: 127}[a.componentType] if a.normalized else x
    def order(i, o):
        if par.get(i) is not None: order(par[i], o)
        if i not in o: o.append(i)
        return o
    allj = []
    for s in g.skins:
        for j in s.joints: order(j, allj)
    for i, n in enumerate(N):
        if n.name in ('LHand1', 'RHand1', 'Sword'): order(i, allj)
    ib = {}
    for s in g.skins:
        for j, m in zip(s.joints, read(s.inverseBindMatrices).reshape(-1, 4, 4).transpose(0, 2, 1)): ib.setdefault(j, np.linalg.inv(m))
    def fk(ch, tq):
        Rw, pw = {}, {}
        for j in allj:
            nd = N[j]; t = np.repeat(np.array(nd.translation or [0, 0, 0.])[None], len(tq), 0); q = np.repeat(np.array(nd.rotation or [0, 0, 0, 1.])[None], len(tq), 0)
            for path in ('translation', 'rotation'):
                if (j, path) not in ch: continue
                k, v = ch[(j, path)]; v = v.copy()
                if path == 'rotation':
                    for i in range(1, len(v)): v[i] *= -1 if v[i] @ v[i - 1] < 0 else 1
                v = np.repeat(v[:1], len(tq), 0) if len(k) < 2 else PchipInterpolator(k, v, axis=0)(np.clip(tq, k[0], k[-1]))
                if path == 'rotation': q = v / np.linalg.norm(v, axis=1)[:, None]
                else: t = v
            r = rot(q); p = par.get(j)
            if p in Rw: Rw[j] = Rw[p] @ r; pw[j] = pw[p] + np.einsum('nij,nj->ni', Rw[p], t)
            else: Rw[j] = r; pw[j] = t
        return np.stack([C @ Rw[j] for j in allj], 1), np.stack([pw[j] @ C.T for j in allj], 1)
    r0, p0 = fk({}, np.zeros(1)); bR, bp = r0[0], p0[0]
    for i, j in enumerate(allj):
        if j in ib: m = ib[j][:3, :3]; bR[i] = C @ (m / np.linalg.norm(m, axis=0)); bp[i] = C @ ib[j][:3, 3]
    clips = {}
    for a in g.animations:
        ch = {(c.target.node, c.target.path): (read(a.samplers[c.sampler].input)[:, 0], read(a.samplers[c.sampler].output)) for c in a.channels if c.target.path in ('translation', 'rotation')}
        dur = max(t[-1] for t, _ in ch.values()); clips[a.name] = fk(ch, np.arange(round(dur * 30) + 1) / 30)
    save(key, [N[j].name for j in allj], bR, bp, clips)
def fbx(key):
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; bpy.ops.import_scene.fbx(filepath=str(R / D[key]['file']), automatic_bone_orientation=False)
    arm = max((o for o in S.objects if o.type == 'ARMATURE'), key=lambda o: len(o.data.bones)); act = arm.animation_data.action; fps = S.render.fps / S.render.fps_base; f0, f1 = act.frame_range; names = [b.name for b in arm.data.bones]
    def mats(ms):
        m = np.array([np.array(arm.matrix_world @ x) for x in ms]); r = m[:, :3, :3]; return r / np.linalg.norm(r, axis=1)[:, None, :], m[:, :3, 3]
    bR, bp = mats([b.matrix_local for b in arm.data.bones]); rr, pp = [], []
    for i in range(round((f1 - f0) / fps * 30) + 1):
        f = min(f1, f0 + i * fps / 30); S.frame_set(int(f), subframe=float(f % 1)); r, p = mats([arm.pose.bones[n].matrix for n in names]); rr.append(r); pp.append(p)
    save(key, names, bR, bp, {'clip': (np.array(rr), np.array(pp))})
try: import bpy; keys = sys.argv[sys.argv.index('--') + 1:]
except ImportError: keys = sys.argv[1:]; bpy = None
for k in keys: (fbx if bpy else glb)(k)
